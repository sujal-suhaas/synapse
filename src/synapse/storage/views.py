"""Bounded read projections. A snapshot and its event watermark share one transaction."""

from __future__ import annotations

import sqlite3
from datetime import UTC, datetime

from synapse.core.jobs.domain import (
    ACTIONS,
    TERMINAL,
    WINDOWS,
    Fault,
    Object,
    digest,
    encoded,
    identifier,
)

from .book import Book

REPLAY_LIMIT = 2048
SELECT = """SELECT j.*,a.id AS attempt_id,a.heartbeat,
            i.id AS artifact_id,i.size,i.status,i.digest
            FROM jobs j LEFT JOIN attempts a ON a.job=j.id AND a.generation=j.generation
            LEFT JOIN intents i ON i.attempt=a.id"""


def one(db: sqlite3.Connection, job: str) -> sqlite3.Row:
    row: sqlite3.Row | None = db.execute(SELECT + " WHERE j.id=?", (identifier(job),)).fetchone()
    if row is None:
        raise Fault("job_not_found", 404)
    return row


def project(db: sqlite3.Connection, row: sqlite3.Row) -> Object:
    state = row["state"]
    active = state in ("PREPARING", "RUNNING", "PAUSING", "STOPPING")
    stamp = row["heartbeat"]
    stale = (
        active
        and bool(stamp)
        and (datetime.now(UTC) - datetime.fromisoformat(stamp)).total_seconds() > 15
    )
    queue = None
    blocked = None
    if state == "QUEUED":
        queue = db.execute(
            "SELECT count(*) FROM jobs WHERE state='QUEUED' AND (created,id)<=(?,?)",
            (row["created"], row["id"]),
        ).fetchone()[0]
        if (
            queue > 1
            or db.execute("SELECT 1 FROM slot").fetchone()
            or (
                db.execute("PRAGMA user_version").fetchone()[0] >= 3
                and db.execute("SELECT 1 FROM intake_slot").fetchone()
            )
        ):
            blocked = "cpu_busy"
        elif row["fault"]:
            blocked = row["fault"]
    artifact = None
    if state == "COMPLETED":
        verified = row["status"] == "ready"
        artifact = {
            "id": row["artifact_id"],
            "status": row["status"],
            "bytes": row["size"],
            "digest": row["digest"],
            "windows": row["total"] * WINDOWS,
            "mean_error_mm": row["error_mm"] / (WINDOWS * row["total"]) if verified else None,
        }
    return {
        "id": row["id"],
        "kind": "synthetic_motion",
        "parent_id": row["parent"],
        "preset": row["preset"],
        "state": state,
        "revision": row["revision"],
        "attempt_id": row["attempt_id"],
        "generation": row["generation"],
        "created_at": row["created"],
        "updated_at": row["updated"],
        "heartbeat": stamp,
        "allowed_actions": ACTIONS.get(state, []),
        "progress": {"completed": row["completed"], "total": row["total"], "unit": "blocks"},
        "queue_position": queue,
        "blocked": blocked,
        "fault": row["fault"] if not queue else None,
        "warnings": ["heartbeat_stale"] if stale else [],
        "artifact": artifact,
    }


def watermark(db: sqlite3.Connection) -> tuple[str, int]:
    row = db.execute("SELECT epoch,(SELECT coalesce(max(seq),0) FROM events) FROM info").fetchone()
    return str(row[0]), int(row[1])


def cursor(epoch: str, seq: int) -> str:
    return f"{epoch}.{seq}"


def page_offset(token: str | None, query: object) -> tuple[str, int]:
    prefix = digest(encoded(query))[:32]
    if token is None:
        return prefix, 0
    tag, _, value = token.partition(".")
    if tag != prefix or not value.isascii() or not value.isdigit() or len(value) > 8:
        raise Fault("cursor_expired", 410)
    return prefix, int(value)


def entry(row: sqlite3.Row, epoch: str) -> Object:
    seq = row["seq"]
    return {
        "schema": 1,
        "cursor": cursor(epoch, seq),
        "previous_cursor": cursor(epoch, seq - 1),
        "kind": row["kind"],
        "job_id": row["job"],
        "revision": row["revision"],
        "state": row["state"],
        "completed": row["completed"],
        "code": row["code"],
        "created_at": row["created"],
    }


class Views(Book):
    def job(self, job: str) -> Object:
        with self.read() as db:
            return project(db, one(db, job))

    def snapshot(self) -> Object:
        with self.read() as db:
            epoch, seq = watermark(db)
            rows = db.execute(
                SELECT
                + """ ORDER BY
                CASE WHEN j.state IN ('COMPLETED','FAILED','STOPPED') THEN 2
                     WHEN j.state='QUEUED' THEN 1 ELSE 0 END,
                j.updated DESC,j.id DESC LIMIT 50"""
            ).fetchall()
            counts = dict(db.execute("SELECT state,count(*) FROM jobs GROUP BY state"))
            # Older recovery copies predate the intake tables.
            active_imports = registered_demos = 0
            if db.execute("PRAGMA user_version").fetchone()[0] >= 3:
                active_imports, registered_demos = db.execute(
                    """SELECT (SELECT count(*) FROM import_items
                              WHERE state IN ('queued','copying','cancelling')),
                              (SELECT count(*) FROM demos)"""
                ).fetchone()
            events = db.execute("SELECT * FROM events ORDER BY seq DESC LIMIT 12")
            return {
                "schema": 1,
                "event_cursor": cursor(epoch, seq),
                "jobs": [project(db, row) for row in rows],
                "counts": counts,
                "total": sum(counts.values()),
                "active": sum(n for k, n in counts.items() if k not in TERMINAL),
                "active_imports": active_imports,
                "registered_demos": registered_demos,
                "logs": [entry(r, epoch) for r in events],
                "settings": self.preferences(db),
            }

    def page(
        self,
        *,
        logs: bool,
        limit: int = 50,
        after: str | None = None,
        job: str | None = None,
        state: str | None = None,
    ) -> Object:
        if not 1 <= limit <= 200:
            raise Fault("invalid_limit", 422)
        with self.read() as db:
            epoch, seq = watermark(db)
            tag, offset = page_offset(after, (epoch, seq, logs, job, state, limit))
            if logs:
                sql = "SELECT * FROM events WHERE (? IS NULL OR job=?) ORDER BY seq DESC"
                value = job
            else:
                sql = SELECT + " WHERE (? IS NULL OR j.state=?) ORDER BY j.created DESC,j.id DESC"
                value = state
            rows = db.execute(
                sql + " LIMIT ? OFFSET ?", (value, value, limit + 1, offset)
            ).fetchall()
            return {
                "items": [entry(r, epoch) if logs else project(db, r) for r in rows[:limit]],
                "next_cursor": cursor(tag, offset + limit) if len(rows) > limit else None,
            }

    def events(self, after: str, limit: int = 100) -> Object:
        if not 1 <= limit <= 200:
            raise Fault("invalid_limit", 422)
        with self.read() as db:
            epoch, seq = watermark(db)
            tag, _, position = after.partition(".")
            if (
                tag != epoch
                or not position.isascii()
                or not position.isdigit()
                or len(position) > 18
                or not seq - REPLAY_LIMIT <= int(position) <= seq
            ):
                raise Fault("cursor_expired", 410)
            rows = db.execute(
                "SELECT * FROM events WHERE seq>? ORDER BY seq LIMIT ?", (int(position), limit)
            ).fetchall()
            return {
                "items": [entry(r, epoch) for r in rows],
                "event_cursor": cursor(epoch, seq),
                "has_more": int(position) + len(rows) < seq,
            }
