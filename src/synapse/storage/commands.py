"""Compare-and-swap controls and idempotent owner receipts."""

from __future__ import annotations

import json
import re
import sqlite3

from synapse.core.jobs.domain import (
    ACTIONS,
    PRESETS,
    TRANSITIONS,
    Fault,
    Object,
    digest,
    encoded,
    settings,
    stamp,
    uid,
)

from .views import Views, one


def expect(row: sqlite3.Row, revision: int | None) -> None:
    if revision is None:
        raise Fault("revision_required", 428)
    if revision != row["revision"]:
        raise Fault("stale_revision", 412, row["revision"])


def transition(
    db: sqlite3.Connection,
    row: sqlite3.Row,
    state: str,
    code: str | None = None,
) -> sqlite3.Row:
    if state not in TRANSITIONS[row["state"]]:
        raise Fault("invalid_transition")
    changed = db.execute(
        "UPDATE jobs SET state=?,revision=revision+1,updated=?,fault=? WHERE id=? AND revision=?",
        (state, stamp(), code, row["id"], row["revision"]),
    )
    if changed.rowcount != 1:
        raise Fault("stale_attempt")
    updated = one(db, row["id"])
    Views.event(db, "job.state_changed", updated, code=code)
    return updated


class Commands(Views):
    def command(
        self,
        key: str,
        action: str,
        *,
        job: str | None = None,
        revision: int | None = None,
        preset: str | None = None,
        changes: Object | None = None,
    ) -> Object:
        if not re.fullmatch(r"[A-Za-z0-9_-]{16,96}", key):
            raise Fault("invalid_key", 422)
        key_hash = digest(key.encode())
        fingerprint = digest(encoded([action, job, revision, preset, changes]))
        with self.write() as db:
            existing = db.execute(
                "SELECT * FROM receipts WHERE actor='owner' AND key_hash=?", (key_hash,)
            ).fetchone()
            if existing:
                if existing["fingerprint"] != fingerprint:
                    raise Fault("key_conflict")
                result: Object = json.loads(existing["response"])
                return result
            if action == "settings" and job is None and changes:
                self.allow_growth(db)
                info = db.execute("SELECT * FROM info").fetchone()
                expect(info, revision)
                values = settings({**json.loads(info["preferences"]), **changes})
                accepted = int(info["revision"]) + 1
                db.execute(
                    "UPDATE info SET revision=?,preferences=?", (accepted, encoded(values).decode())
                )
                self.event(db, "settings.changed", revision=accepted)
            elif action == "create" and job is None and preset in PRESETS:
                if revision is not None:
                    raise Fault("invalid_revision", 422)
                assert preset is not None
                job = self._enqueue(db, preset)
                accepted = 1
            elif job:
                row = one(db, job)
                expect(row, revision)
                state = row["state"]
                if action not in ACTIONS.get(state, []):
                    raise Fault("action_unavailable")
                if action == "retry":
                    job = self._enqueue(db, row["preset"], job)
                    accepted = 1
                else:
                    if action == "stop":
                        target = (
                            "STOPPED"
                            if state in ("QUEUED", "PAUSED", "INTERRUPTED")
                            else "STOPPING"
                        )
                    elif action == "pause":
                        target = "PAUSING"
                    else:
                        self.allow_growth(db)
                        self._queue_capacity(db)
                        if row["total"] != PRESETS[row["preset"]]:
                            raise Fault("incompatible_cursor")
                        target = "QUEUED"
                    accepted = transition(db, row, target)["revision"]
            else:
                raise Fault("unsupported_command", 422)
            result = {"schema": 1, "job_id": job, "action": action, "accepted_revision": accepted}
            db.execute(
                "INSERT INTO receipts VALUES('owner',?,?,?,?)",
                (key_hash, fingerprint, encoded(result).decode(), stamp()),
            )
            return result

    @staticmethod
    def _queue_capacity(db: sqlite3.Connection) -> None:
        if db.execute("SELECT count(*) FROM jobs WHERE state='QUEUED'").fetchone()[0] >= 16:
            raise Fault("queue_full", 429)

    def _enqueue(self, db: sqlite3.Connection, preset: str, parent: str | None = None) -> str:
        self.allow_growth(db)
        self._queue_capacity(db)
        job = uid()
        now = stamp()
        db.execute(
            """INSERT INTO jobs(id,parent,preset,state,revision,created,updated,total)
               VALUES(?,?,?,'QUEUED',1,?,?,?)""",
            (job, parent, preset, now, now, PRESETS[preset]),
        )
        self.event(db, "job.state_changed", one(db, job))
        return job
