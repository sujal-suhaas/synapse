"""Fence one intake member at a time with a durable attempt and a disk hold."""

from __future__ import annotations

import json
import sqlite3
from dataclasses import asdict, dataclass

from synapse.core.jobs.domain import Fault, encoded, identifier, stamp, uid
from synapse.core.resources import Refused, Request
from synapse.storage.book import MIB, Book
from synapse.storage.commands import expect
from synapse.storage.files import gate

from .audit import reconcile
from .header import Header
from .inspection import Candidate
from .rights.ledger import Grant, recheck

ITEM = """SELECT i.*,b.source,b.scope,b.review FROM import_items i JOIN imports b ON b.id=i.batch"""
RETRYABLE = ("failed", "interrupted", "cancelled")
BUSY = ("copying", "cancelling", "queued")


def row_for(db: sqlite3.Connection, item: str) -> sqlite3.Row:
    row: sqlite3.Row | None = db.execute(ITEM + " WHERE i.id=?", (identifier(item),)).fetchone()
    if row is None:
        raise Fault("unknown_item", 404)
    return row


def grant_for(row: sqlite3.Row) -> Grant:
    return Grant(row["source"], row["scope"], "intake", row["review"], row["review"])


def candidate_for(row: sqlite3.Row) -> Candidate:
    return Candidate(
        row["identity"],
        row["member"],
        row["size"],
        row["sha256"],
        Header(**json.loads(row["header"])) if row["header"] else None,
    )


def _capacity(db: sqlite3.Connection, n: int) -> None:
    count = db.execute(
        "SELECT COUNT(*) FROM import_items WHERE state IN ('queued','copying','cancelling')"
    ).fetchone()[0]
    if count + n > 256:
        raise Fault("queue_full", 429)


def enqueue(
    db: sqlite3.Connection,
    grant: Grant,
    rows: list[Candidate],
    preview: str,
    selected: set[int] | None = None,
) -> str:
    recheck(db, [grant], "intake")
    valid = [
        r for n, r in enumerate(rows, 1) if not r.reason and (selected is None or n in selected)
    ]
    if not valid:
        raise Fault("no_candidates", 422)
    _capacity(db, len(valid))
    if db.execute("SELECT 1 FROM imports WHERE preview=?", (identifier(preview),)).fetchone():
        raise Fault("preview_used")
    batch = uid()
    now = stamp()
    db.execute(
        "INSERT INTO imports VALUES(?,?,?,?,?,?)",
        (batch, grant.source, grant.intake, grant.scope, now, preview),
    )
    for index, c in enumerate(rows):
        if selected is not None and index + 1 not in selected and not c.reason:
            continue
        state = "quarantined" if c.reason else "queued"
        db.execute(
            """INSERT INTO import_items VALUES(?,?,?,?,?,?,?,?,?,0,?,1,0,?,NULL)""",
            (
                uid(),
                batch,
                index + 1,
                c.identity,
                c.member,
                c.size,
                c.sha256,
                encoded(asdict(c.header)).decode() if c.header else None,
                state,
                c.reason,
                now,
            ),
        )
    Book.event(db, "intake.queued", revision=1)
    return batch


def actions(row: sqlite3.Row, allowed: bool) -> list[str]:
    if row["state"] in ("queued", "copying"):
        return ["cancel"]
    if allowed and row["state"] in RETRYABLE:
        return ["retry"]
    return []


def control(db: sqlite3.Connection, item: str, action: str, revision: int) -> int:
    row = row_for(db, item)
    expect(row, revision)
    if action not in actions(row, True):
        raise Fault("action_unavailable")
    if action == "retry":
        _capacity(db, 1)
        recheck(db, [grant_for(row)], "intake")
        db.execute("UPDATE import_items SET progress=0 WHERE id=?", (item,))
        state = "queued"
    else:
        state = "cancelling" if row["state"] == "copying" else "cancelled"
    db.execute(
        "UPDATE import_items SET state=?,revision=revision+1,updated=?,reason=NULL WHERE id=?",
        (state, stamp(), item),
    )
    Book.event(db, "intake." + state, revision=revision + 1)
    return revision + 1


@dataclass(frozen=True)
class Attempt:
    item: str
    attempt: str
    generation: int
    token: str
    candidate: Candidate
    existing: str | None


def current(db: sqlite3.Connection) -> Attempt | None:
    slot = db.execute("""SELECT a.*,s.token FROM intake_slot s
        JOIN import_attempts a ON a.id=s.attempt""").fetchone()
    if slot is None:
        return None
    row = row_for(db, slot["item"])
    demo = db.execute("SELECT object_id FROM demos WHERE sha256=?", (row["sha256"],)).fetchone()
    return Attempt(
        slot["item"],
        slot["id"],
        slot["generation"],
        slot["token"],
        candidate_for(row),
        demo[0] if demo else None,
    )


def _owned(db: sqlite3.Connection, job: Attempt) -> sqlite3.Row:
    if current(db) != job:
        raise Fault("stale_attempt")
    row = row_for(db, job.item)
    if row["generation"] != job.generation or row["state"] not in ("copying", "cancelling"):
        raise Fault("stale_attempt")
    return row


def _state(
    db: sqlite3.Connection,
    row: sqlite3.Row,
    state: str,
    reason: str | None = None,
    demo: str | None = None,
) -> None:
    db.execute(
        """UPDATE import_items SET state=?,reason=?,demo=?,revision=revision+1,updated=?
                  WHERE id=?""",
        (state, reason, demo, stamp(), row["id"]),
    )
    Book.event(db, "intake." + state, revision=row["revision"] + 1, code=reason)


def claim(book: Book, hold: str | None = None) -> Attempt | None:
    with book.write() as db:
        if db.execute("SELECT 1 FROM slot UNION ALL SELECT 1 FROM intake_slot").fetchone():
            return None
        row = db.execute(
            ITEM + " WHERE i.state='queued' ORDER BY i.updated,i.batch,i.ordinal LIMIT 1"
        ).fetchone()
        if not row:
            return None
        try:
            recheck(db, [grant_for(row)], "intake")
            if hold:
                if row["reason"] != hold:
                    _state(db, row, "queued", hold)
                return None
            existing = db.execute(
                "SELECT size FROM demos WHERE sha256=?", (row["sha256"],)
            ).fetchone()
            if existing and existing[0] != row["size"]:
                raise Fault("content_conflict")
            size = 0 if existing else row["size"]
            token, _ = book.budget.reserve_in(db, Request("demos", size, size, MIB), exclusive=True)
        except Refused as exc:
            code = "reservation_busy" if "already reserved" in str(exc) else "storage_pressure"
            if row["reason"] != code:
                _state(db, row, "queued", code)
            return None
        except Fault as exc:
            _state(db, row, "failed", exc.code)
            return None
        attempt = uid()
        generation = row["generation"] + 1
        db.execute(
            "INSERT INTO import_attempts VALUES(?,?,?,?,NULL,'staging',NULL)",
            (attempt, row["id"], generation, stamp()),
        )
        db.execute("INSERT INTO intake_slot VALUES(1,?,?)", (attempt, token))
        db.execute("UPDATE import_items SET generation=? WHERE id=?", (generation, row["id"]))
        _state(db, row, "copying")
        return current(db)


def progress(book: Book, job: Attempt, count: int) -> None:
    with book.write() as db:
        row = _owned(db, job)
        if row["state"] == "cancelling":
            raise Fault("cancelled")
        recheck(db, [grant_for(row)], "intake")
        if type(count) is not int or not row["progress"] <= count <= row["size"]:
            raise Fault("invalid_progress")
        if book.budget._free() < book.profile.reserve:
            raise Fault("storage_pressure")
        db.execute(
            "UPDATE import_items SET progress=?,updated=? WHERE id=?", (count, stamp(), job.item)
        )
        if row["progress"] != count:
            Book.event(db, "intake.progress", revision=row["revision"])


def _publish(db: sqlite3.Connection, job: Attempt, row: sqlite3.Row) -> tuple[str, str]:
    c = job.candidate
    if row["progress"] != c.size or c.header is None:
        raise Fault("incomplete_copy")
    if job.existing:
        demo = str(
            db.execute("SELECT id FROM demos WHERE object_id=?", (job.existing,)).fetchone()[0]
        )
        db.execute("UPDATE demos SET availability='verified' WHERE id=?", (demo,))
        state = "duplicate"
    else:
        demo = uid()
        db.execute(
            """INSERT INTO demos VALUES(?,?,?,?,?,?,?,?,'source2-header-v1','verified')""",
            (
                demo,
                c.sha256,
                c.size,
                job.attempt,
                stamp(),
                c.header.map_name,
                c.header.build,
                c.header.protocol,
            ),
        )
        state = "imported"
    db.execute(
        """INSERT INTO demo_sources VALUES(?,?,?,?)
                  ON CONFLICT(demo,source,review) DO NOTHING""",
        (demo, row["source"], row["review"], stamp()),
    )
    return demo, state


def finish(book: Book, job: Attempt, error: str | None) -> None:
    """A stopped or unverifiable attempt keeps any bytes private and unreferenced."""
    with book.write() as db:
        row = _owned(db, job)
        demo = None
        if row["state"] == "cancelling":
            error = "cancelled"
        if not error:
            try:
                recheck(db, [grant_for(row)], "intake")
                demo, state = _publish(db, job, row)
            except Fault as exc:
                error = exc.code
        if error:
            state = "failed"
            if error in ("worker_stopped", "time_limit", "storage_pressure", "resource_pressure"):
                state = "interrupted"
            elif error == "cancelled":
                state = "cancelled"
            elif error == "existing_copy_damaged":
                db.execute(
                    "UPDATE demos SET availability='damaged' WHERE object_id=?", (job.existing,)
                )
        disposition = "quarantined" if error else ("reused" if job.existing else "verified")
        db.execute(
            "UPDATE import_attempts SET ended=?,status=?,reason=? WHERE id=?",
            (stamp(), disposition, error, job.attempt),
        )
        _state(db, row, state, error, demo)
        db.execute("DELETE FROM intake_slot WHERE attempt=?", (job.attempt,))
        if db.execute("DELETE FROM holds WHERE token=?", (job.token,)).rowcount != 1:
            raise Fault("missing_reservation")


def recover(book: Book) -> None:
    with gate(book.root, "worker"):
        with book.read() as db:
            job = current(db)
        if job:
            finish(book, job, "worker_stopped")
        reconcile(book)
