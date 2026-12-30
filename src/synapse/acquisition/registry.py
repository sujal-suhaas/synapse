"""Read only sanitized projections. A history row is never proof of present permission."""

from __future__ import annotations

import json
import sqlite3
from typing import Literal

from synapse.core.jobs.domain import Fault, Object, identifier
from synapse.storage.book import Book

from . import scheduler
from .rights.ledger import Grant, describe, recheck


def _allowed(db: sqlite3.Connection, grant: Grant) -> bool:
    try:
        recheck(db, [grant], "intake")
        return True
    except Fault:
        return False


def _items(db: sqlite3.Connection, batch: str) -> Object:
    job = db.execute("SELECT * FROM imports WHERE id=?", (identifier(batch),)).fetchone()
    if job is None:
        raise Fault("unknown_import", 404)
    allowed = _allowed(db, scheduler.grant_for(job))
    items = []
    for row in db.execute("SELECT * FROM import_items WHERE batch=? ORDER BY ordinal", (batch,)):
        header = json.loads(row["header"]) if row["header"] and allowed else {}
        items.append(
            {
                "id": row["id"],
                "ordinal": row["ordinal"],
                "state": row["state"],
                "bytes": row["size"],
                "progress": row["progress"],
                "updated": row["updated"],
                "revision": row["revision"],
                "generation": row["generation"],
                "map_name": header.get("map_name"),
                "reason": row["reason"],
                "demo": row["demo"] if allowed else None,
                "actions": scheduler.actions(row, allowed),
            }
        )
    return {
        "id": batch,
        "source": job["source"],
        "review": job["review"],
        "created": job["created"],
        "allowed": allowed,
        "items": items,
    }


def _demo(db: sqlite3.Connection, demo: str) -> Object:
    row = db.execute("SELECT * FROM demos WHERE id=?", (identifier(demo),)).fetchone()
    if row is None:
        raise Fault("unknown_demo", 404)
    origins = []
    for link in db.execute(
        """SELECT l.source,l.review,l.imported,s.scope,s.category,s.provider
          FROM demo_sources l JOIN sources s ON s.id=l.source WHERE l.demo=?
          ORDER BY l.imported,l.source""",
        (demo,),
    ):
        origins.append(
            {
                "source": link["source"],
                "review": link["review"],
                "category": link["category"],
                "provider": link["provider"],
                "imported": link["imported"],
                "allowed": _allowed(db, scheduler.grant_for(link)),
            }
        )
    allowed = any(o["allowed"] for o in origins)
    status = row["availability"] if allowed else "restricted"
    gaps = {
        "match": "group_review_required",
        "date": "unknown",
        "tournament": "unknown",
        "teams": "not_parsed",
        "roster": "not_parsed",
        "rounds": "not_parsed",
        "split": "unassigned",
    }
    for field in ("map_name", "build", "protocol"):
        if not allowed or row[field] is None:
            gaps[field] = "restricted" if not allowed else "unavailable_in_header"
    return {
        "id": demo,
        "status": status,
        "bytes": row["size"],
        "imported": row["imported"],
        "sha256": row["sha256"] if allowed else None,
        "map_name": row["map_name"] if allowed else None,
        "build": row["build"] if allowed else None,
        "protocol": row["protocol"] if allowed else None,
        "profile": row["profile"],
        "origins": origins,
        "gaps": gaps,
        "parse_status": "not_parsed",
        "training_eligible": False,
        "quality": "header_only",
        "match_review": "required",
    }


type Kind = Literal["sources", "imports", "demos"]


def detail(db: sqlite3.Connection, kind: Kind, target: str) -> Object:
    if kind == "sources":
        return describe(db, target)
    if kind == "imports":
        return _items(db, target)
    return _demo(db, target)


def page(
    book: Book,
    kind: Kind,
    limit: int,
    offset: int,
    order: Literal["recent", "oldest", "largest"] = "recent",
) -> Object:
    if not 1 <= limit <= 100 or offset < 0:
        raise Fault("invalid_page", 422)
    with book.read() as db:
        if kind == "sources":
            sql = "SELECT id FROM sources ORDER BY created DESC,rowid DESC"
        elif kind == "imports":
            sql = """SELECT id FROM imports ORDER BY EXISTS(
                    SELECT 1 FROM import_items WHERE batch=imports.id AND state IN ('queued','copying','cancelling')
                ) DESC, created DESC,rowid DESC"""
        elif kind == "demos":
            sql = (
                "SELECT id FROM demos ORDER BY "
                + {
                    "recent": "imported DESC,id",
                    "oldest": "imported,id",
                    "largest": "size DESC,id",
                }[order]
            )
        else:
            raise Fault("invalid_page", 422)
        total = db.execute(f"SELECT count(*) FROM {kind}").fetchone()[0]
        rows = db.execute(sql + " LIMIT ? OFFSET ?", (limit, offset))
        return {"items": [detail(db, kind, r[0]) for r in rows], "total": total, "offset": offset}
