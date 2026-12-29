"""Single CPU slot and per-attempt ownership, including the commit after file publish."""

from __future__ import annotations

import os
import sqlite3
from dataclasses import dataclass

from synapse.core.jobs.domain import (
    PRESETS,
    Fault,
    digest,
    result_bytes,
    segment,
    stamp,
    uid,
)
from synapse.core.resources import Refused, Request

from .book import SLOT_BYTES
from .commands import Commands, transition
from .files import gate, inspect_file, output_path, publish
from .views import one


@dataclass(frozen=True)
class Claim:
    job: str
    attempt: str
    generation: int
    artifact: str
    completed: int
    total: int
    error_mm: int


def current(db: sqlite3.Connection) -> Claim | None:
    row = db.execute(
        """SELECT a.job,a.id,a.generation,i.id,j.completed,j.total,j.error_mm
           FROM slot s JOIN attempts a ON s.attempt=a.id JOIN jobs j ON j.id=a.job
           JOIN intents i ON i.attempt=a.id
           WHERE a.generation=j.generation AND a.ended IS NULL"""
    ).fetchone()
    if row is None and db.execute("SELECT 1 FROM slot").fetchone():
        raise Fault("ownership_uncertain", 503)
    return Claim(*row) if row else None


def owned(db: sqlite3.Connection, claim: Claim) -> sqlite3.Row:
    holder = current(db)
    if (
        holder is None
        or holder.job != claim.job
        or holder.attempt != claim.attempt
        or holder.generation != claim.generation
        or holder.artifact != claim.artifact
    ):
        raise Fault("stale_attempt")
    return one(db, claim.job)


class Catalog(Commands):
    def claim(self, *, hold: str | None = None) -> Claim | None:
        with self.write() as db:
            if current(db) is not None or db.execute("SELECT 1 FROM intake_slot").fetchone():
                return None
            first = db.execute(
                "SELECT id FROM jobs WHERE state='QUEUED' ORDER BY created,id LIMIT 1"
            ).fetchone()
            if not first:
                return None
            job = first[0]
            row = one(db, job)
            if row["total"] != PRESETS[row["preset"]]:
                transition(db, row, "FAILED", "incompatible_cursor")
                return None
            if hold:
                if row["fault"] != hold:
                    db.execute("UPDATE jobs SET fault=?,updated=? WHERE id=?", (hold, stamp(), job))
                    self.event(db, "job.blocked", row, code=hold)
                return None
            try:
                token, _ = self.budget.reserve_in(
                    db, Request("temporary", SLOT_BYTES), exclusive=True
                )
            except Refused as exc:
                code = "reservation_busy" if "already reserved" in str(exc) else "storage_pressure"
                if row["fault"] != code:
                    db.execute("UPDATE jobs SET fault=?,updated=? WHERE id=?", (code, stamp(), job))
                    self.event(db, "job.blocked", row, code=code)
                return None
            attempt = uid()
            generation = row["generation"] + 1
            now = stamp()
            db.execute("UPDATE jobs SET generation=? WHERE id=?", (generation, job))
            db.execute(
                "INSERT INTO attempts VALUES(?,?,?,?,?,NULL)", (attempt, job, generation, now, now)
            )
            db.execute("INSERT INTO slot VALUES(1,?,?)", (attempt, token))
            db.execute(
                "INSERT INTO intents(id,attempt,status) VALUES(?,?,'staging')", (uid(), attempt)
            )
            transition(db, row, "PREPARING")
            return current(db)

    def started(self, claim: Claim, *, hold: str | None = None) -> str:
        with self.write() as db:
            row = owned(db, claim)
            if row["state"] == "STOPPING":
                return "STOPPING"
            running = transition(db, row, "RUNNING")
            if hold:
                transition(db, running, "PAUSING", hold)
                return "PAUSING"
            return "RUNNING"

    def progress(
        self, claim: Claim, completed: int, block_error: int, *, hold: str | None = None
    ) -> str:
        if (
            type(completed) is not int
            or not 1 <= completed <= claim.total
            or (type(block_error) is not int or segment(completed - 1) != block_error)
        ):
            raise Fault("invalid_progress")
        with self.write() as db:
            row = owned(db, claim)
            if completed != row["completed"] + 1 or row["state"] not in (
                "RUNNING",
                "STOPPING",
                "PAUSING",
            ):
                raise Fault("invalid_boundary")
            now = stamp()
            db.execute("UPDATE attempts SET heartbeat=? WHERE id=?", (now, claim.attempt))
            db.execute(
                "UPDATE jobs SET completed=?,error_mm=error_mm+?,updated=? WHERE id=?",
                (completed, block_error, now, claim.job),
            )
            updated = one(db, claim.job)
            self.event(db, "job.progress", updated)
            if row["state"] == "RUNNING" and hold:
                transition(db, updated, "PAUSING", hold)
                return "PAUSING"
            return str(row["state"])

    def finish(self, claim: Claim, *, outcome: str) -> None:
        """Call after join. A second OS lock prevents releasing any still-held CPU slot."""
        with gate(self.root, "worker"):
            self._finish(claim, outcome)

    def _finish(self, claim: Claim, outcome: str) -> None:
        with self.write() as db:
            row = owned(db, claim)
            state = row["state"]
            code = None
            if outcome == "interrupted":
                target, code = "INTERRUPTED", "worker_lost"
            elif outcome == "storage":
                target, code = "INTERRUPTED", "storage_pressure"
            elif state == "STOPPING":
                target = "STOPPED"
            elif outcome == "failed":
                target, code = "FAILED", "worker_failed"
            elif state == "PAUSING" and outcome in ("boundary", "complete"):
                target = "PAUSED"
                code = row["fault"]
            elif state == "RUNNING" and outcome == "complete" and row["completed"] == row["total"]:
                target = "COMPLETED"
                expected = result_bytes(claim.job, row["total"], row["error_mm"])
                publish(self.root, claim.artifact, expected)
                db.execute(
                    "UPDATE intents SET status='ready',digest=?,size=?,verified=? WHERE id=?",
                    (digest(expected), len(expected), stamp(), claim.artifact),
                )
            else:
                raise Fault("invalid_boundary")
            if target != "COMPLETED":
                db.execute("UPDATE intents SET status='quarantined' WHERE id=?", (claim.artifact,))
            transition(db, row, target, code)
            db.execute("UPDATE attempts SET ended=? WHERE id=?", (stamp(), claim.attempt))
            token = db.execute(
                "SELECT token FROM slot WHERE attempt=?", (claim.attempt,)
            ).fetchone()
            db.execute("DELETE FROM slot WHERE attempt=?", (claim.attempt,))
            if db.execute("DELETE FROM holds WHERE token=?", (token[0],)).rowcount != 1:
                raise Fault("missing_reservation")

    def recover(self) -> None:
        """The caller holds the coordinator gate. A live worker keeps its slot fenced."""
        with gate(self.root, "worker"):
            with self.read() as db:
                claim = current(db)
            if claim:
                self._finish(claim, "interrupted")
            self.audit_outputs()

    def audit_outputs(self) -> int:
        with self.read() as db:
            rows = db.execute(
                """SELECT i.id,i.digest,i.size,a.job FROM intents i JOIN attempts a
                   ON a.id=i.attempt WHERE i.status='ready'"""
            ).fetchall()
        damaged = 0
        for item in rows:
            try:
                path = output_path(self.root, item["id"])
                size = inspect_file(path, limit=4096)
                if size == item["size"] and digest(path.read_bytes()) == item["digest"]:
                    continue
                reason = "corrupt"
            except FileNotFoundError:
                reason = "missing"
            except (Fault, Refused, OSError):
                reason = "corrupt"
            with self.write() as db:
                db.execute("UPDATE intents SET status=? WHERE id=?", (reason, item["id"]))
                self.event(db, "artifact.unavailable", one(db, item["job"]), code=reason)
            damaged += 1
        return damaged

    def orphan_count(self) -> int:
        directory = output_path(self.root, "0" * 32).parent
        with self.read() as db:
            known = {
                r[0] + ".json"
                for r in db.execute(
                    "SELECT id FROM intents WHERE status IN ('ready','missing','corrupt')"
                )
            }
            holder = current(db)
            if holder:
                known.add(holder.artifact + ".part")
        return sum(1 for name in os.listdir(directory) if name not in known)
