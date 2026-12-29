"""The caller's SQLite transaction binds source, reviews and any dependent change."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterable
from dataclasses import dataclass
from typing import get_args

from synapse.core.jobs.domain import Fault, Object, identifier, stamp, uid
from synapse.storage.book import Book
from synapse.storage.commands import expect

from .policy import (
    ORIGINS,
    PURPOSES,
    Category,
    Provider,
    Purpose,
    Retention,
    Review,
    Status,
    scope_id,
)


def register(
    db: sqlite3.Connection,
    category: Category,
    provider: Provider,
    scope: str,
    count: int,
    retention: Retention,
) -> str:
    if provider not in ORIGINS or ORIGINS[provider][0] != category:
        raise Fault("invalid_origin", 422)
    if count < 1 or retention not in get_args(Retention.__value__):
        raise Fault("invalid_scope", 422)
    source = uid()
    db.execute(
        "INSERT INTO sources VALUES(?,?,?,?,?,?,?,1)",
        (source, category, provider, scope_id(scope), count, retention, stamp()),
    )
    Book.event(db, "source.registered", revision=1)
    return source


def source_row(db: sqlite3.Connection, source: str) -> sqlite3.Row:
    row: sqlite3.Row | None = db.execute(
        "SELECT * FROM sources WHERE id=?", (identifier(source),)
    ).fetchone()
    if row is None:
        raise Fault("unknown_source", 404)
    return row


def append(db: sqlite3.Connection, source: str, revision: int, review: Review) -> str:
    row = source_row(db, source)
    expect(row, revision)
    now = stamp()
    expires = review.validate(row["provider"], row["retention"], now)
    review_id = uid()
    updated = db.execute(
        "UPDATE sources SET revision=revision+1 WHERE id=? AND revision=?", (source, revision)
    )
    if updated.rowcount != 1:
        raise Fault("stale_revision", 412)
    db.execute(
        """INSERT INTO source_reviews VALUES(?,?,?,?,?,?,?,?,
           (SELECT epoch FROM info WHERE singleton=1),?,?)""",
        (
            review_id,
            source,
            review.purpose,
            revision + 1,
            review.decision,
            review.basis,
            review.evidence,
            review.reviewer,
            now,
            expires,
        ),
    )
    Book.event(db, "source.reviewed", revision=revision + 1, code=review.decision)
    return review_id


def _latest(db: sqlite3.Connection, source: str, purpose: Purpose) -> sqlite3.Row | None:
    if purpose not in PURPOSES:
        raise Fault("invalid_purpose", 422)
    row: sqlite3.Row | None = db.execute(
        """SELECT r.*, r.epoch=i.epoch AS current_epoch FROM source_reviews r
           CROSS JOIN info i WHERE i.singleton=1 AND r.source=? AND r.purpose=?
           ORDER BY r.revision DESC LIMIT 1""",
        (source, purpose),
    ).fetchone()
    return row


def _status(review: sqlite3.Row | None, now: str) -> Status:
    if review is None:
        return "unknown"
    if review["decision"] == "withdraw":
        return "withdrawn"
    if review["decision"] == "deny":
        return "denied"
    if not review["current_epoch"] or review["reviewed"] > now or review["decision"] != "allow":
        return "recheck"
    if review["expires"] is not None and review["expires"] <= now:
        return "expired"
    return "allowed"


def describe(db: sqlite3.Connection, source: str) -> Object:
    row = dict(source_row(db, source))
    del row["scope"]
    now = stamp()
    reviews = []
    for purpose in PURPOSES:
        last = _latest(db, source, purpose)
        details = {
            k: last[k] if last else None
            for k in ("id", "basis", "reviewed", "expires", "evidence", "reviewer")
        }
        reviews.append({"purpose": purpose, "status": _status(last, now), **details})
    return {**row, "reviews": reviews}


@dataclass(frozen=True)
class Grant:
    """Immutable proof references for one origin and one operation."""

    source: str
    scope: str
    purpose: Purpose
    intake: str
    review: str


def _require(db: sqlite3.Connection, source: str, purpose: Purpose, now: str) -> str:
    last = _latest(db, source, purpose)
    status = _status(last, now)
    if status != "allowed" or last is None:
        raise Fault("permission_" + status, 403)
    return str(last["id"])


def freeze(db: sqlite3.Connection, source: str, scope: str, purpose: Purpose) -> Grant:
    row = source_row(db, source)
    if row["scope"] != scope_id(scope):
        raise Fault("scope_changed", 403)
    now = stamp()
    intake = _require(db, source, "intake", now)
    review = intake if purpose == "intake" else _require(db, source, purpose, now)
    return Grant(source, scope, purpose, intake, review)


def recheck(db: sqlite3.Connection, grants: Iterable[Grant], purpose: Purpose) -> None:
    found = False
    for grant in grants:
        found = True
        if grant.purpose != purpose:
            raise Fault("wrong_purpose", 403)
        if freeze(db, grant.source, grant.scope, purpose) != grant:
            raise Fault("review_superseded", 403)
    if not found:
        raise Fault("permission_unknown", 403)
