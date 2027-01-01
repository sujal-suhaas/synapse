"""Reconcile stored objects by digest at restart. Never reopen a restricted source."""

from __future__ import annotations

import hashlib
import os
import sqlite3
from collections.abc import Callable
from time import monotonic

from synapse.core.jobs.domain import Fault
from synapse.core.resources import Refused
from synapse.storage.book import Book
from synapse.storage.files import inspect_file

from .inspection import location
from .limits import LIMITS
from .rights.ledger import Grant, recheck


def _grant(db: sqlite3.Connection, demo: str) -> Grant | None:
    for row in db.execute(
        """SELECT d.source,d.review,s.scope FROM demo_sources d JOIN sources s ON d.source=s.id
           WHERE d.demo=?""",
        (demo,),
    ):
        grant = Grant(row["source"], row["scope"], "intake", row["review"], row["review"])
        try:
            recheck(db, [grant], "intake")
            return grant
        except Fault:
            continue
    return None


def _status(
    book: Book, row: sqlite3.Row, deadline: float, cancelled: Callable[[], bool] = lambda: False
) -> str:
    if cancelled() or monotonic() > deadline:
        return "recheck"
    with book.read() as db:
        grant = _grant(db, row["id"])
    if not grant:
        return "recheck"
    try:
        path = location(book.root, row["object_id"])
        if inspect_file(path, limit=LIMITS.member_bytes) != row["size"]:
            return "damaged"
        checksum = hashlib.sha256()
        with path.open("rb") as stream:
            info = os.fstat(stream.fileno())
            if not os.path.samestat(info, path.lstat()) or info.st_nlink != 1:
                return "damaged"
            left = row["size"]
            while left:
                if cancelled() or monotonic() > deadline:
                    return "recheck"
                with book.read() as db:
                    recheck(db, [grant], "intake")
                part = stream.read(min(left, 4 * LIMITS.chunk))
                if not part:
                    return "damaged"
                left -= len(part)
                checksum.update(part)
            if stream.read(1) or checksum.hexdigest() != row["sha256"]:
                return "damaged"
            if (
                not os.path.samestat(info, path.lstat())
                or info.st_mtime_ns != path.lstat().st_mtime_ns
            ):
                return "damaged"
    except (FileNotFoundError, Refused):
        return "damaged"
    except (OSError, Fault):
        return "recheck"
    return "verified"


def reconcile(book: Book) -> None:
    """Bound eager verification. The owner resumes deferred objects when idle."""
    deadline = monotonic() + LIMITS.scan_seconds
    with book.read() as db:
        rows = db.execute("SELECT * FROM demos ORDER BY imported DESC,id").fetchall()
    for row in rows:
        status = _status(book, row, deadline)
        if row["availability"] != status:
            with book.write() as db:
                db.execute("UPDATE demos SET availability=? WHERE id=?", (status, row["id"]))
                book.event(db, "intake.audit", code=status)


def resume(book: Book, demo: str, cancelled: Callable[[], bool]) -> None:
    """Verify one deferred object under the caller's worker lock."""
    with book.read() as db:
        row = db.execute(
            "SELECT * FROM demos WHERE id=? AND availability='recheck'", (demo,)
        ).fetchone()
    if row is None:
        return
    status = _status(book, row, monotonic() + LIMITS.item_seconds, cancelled)
    if status == "recheck" or cancelled():
        return
    with book.write() as db:
        if _grant(db, demo) is None:
            return
        changed = db.execute(
            """UPDATE demos SET availability=? WHERE id=? AND availability='recheck'
               AND object_id=? AND sha256=? AND size=?""",
            (status, demo, row["object_id"], row["sha256"], row["size"]),
        )
        if changed.rowcount:
            book.event(db, "intake.audit", code=status)
