"""Quiescent backup and a non-destructive restore into an isolated, fresh location."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from synapse.core.jobs.domain import Fault, Object, digest, encoded, identifier, stamp, uid
from synapse.core.resources import Refused

from .book import CATALOG_LIMIT, MIB, snapshot
from .catalog import Catalog
from .files import directory, gate, inspect_file, output_path, write_new
from .intake import INTAKE_TABLES
from .schema import VERSION, migrate, verify
from .sources import SOURCE_TABLES

TABLES = ("jobs", "attempts", "intents", "receipts", "events", "holds", "slot")


def inventory(db: sqlite3.Connection) -> Object:
    version = db.execute("PRAGMA user_version").fetchone()[0]
    tables = TABLES + (SOURCE_TABLES if version >= 2 else ())
    if version >= 3:
        tables += INTAKE_TABLES
    counts = {k: db.execute(f"SELECT COUNT(*) FROM {k}").fetchone()[0] for k in tables}
    if counts["holds"] or counts["slot"] or counts.get("intake_slot"):
        raise Fault("operation_requires_idle_book")
    items = [
        dict(row)
        for row in db.execute("SELECT id,digest,size FROM intents WHERE status='ready' ORDER BY id")
    ]
    return {"schema": version, "counts": counts, "items": items}


def _read(path: Path, limit: int, expected: str | None = None) -> bytes:
    inspect_file(path, limit=limit)
    data = path.read_bytes()
    if len(data) > limit or (expected is not None and digest(data) != expected):
        raise Fault("backup_mismatch")
    return data


def backup(book: Catalog) -> str:
    with gate(book.root, "owner"), gate(book.root, "worker"):
        book.initialize()
        label = uid()
        # Keep other writers out until all verified bytes and the commit marker exist.
        with book.write(), book.read() as db:
            manifest = inventory(db)
            book.preflight(
                2 * book.path.stat().st_size
                + MIB
                + sum(item["size"] for item in manifest["items"]),
                db,
            )
            destination = directory(book.root, ".runtime", "console", "backups", label)
            snapshot(db, destination)
            for item in manifest["items"]:
                source = output_path(book.root, item["id"])
                data = _read(source, 4096, item["digest"])
                if len(data) != item["size"]:
                    raise Fault("output_mismatch")
                write_new(destination / source.name, data)
            manifest["catalog"] = digest(
                _read(destination / "catalog.sqlite3", CATALOG_LIMIT + 2 * MIB)
            )
            write_new(destination / "manifest.json", encoded(manifest))
        return label


def restore_check(book: Catalog, backup_id: str) -> str:
    """Never replace the live database, even when the source backup is damaged."""
    with gate(book.root, "owner"), gate(book.root, "worker"):
        origin = directory(
            book.root, ".runtime", "console", "backups", identifier(backup_id), create=False
        )
        manifest = json.loads(_read(origin / "manifest.json", 16 * MIB))
        if not isinstance(manifest, dict) or manifest.get("schema") not in range(1, VERSION + 1):
            raise Fault("unsupported_schema")
        data = _read(origin / "catalog.sqlite3", CATALOG_LIMIT + 2 * MIB, manifest["catalog"])
        label = uid()
        with book.write() as live:
            if live.execute("SELECT 1 FROM holds LIMIT 1").fetchone():
                raise Fault("operation_requires_idle_book")
            book.preflight(2 * len(data) + MIB + 4096 * len(manifest["items"]), live)
            dest = directory(book.root, ".runtime", "console", "restores") / label
            dest.mkdir(exist_ok=False)
            destination = Catalog(dest, book.profile)
            directory(dest, ".runtime", "reservations")
            write_new(destination.path, data)
            with destination.read() as restored:
                if inventory(restored) != {k: v for k, v in manifest.items() if k != "catalog"}:
                    raise Fault("backup_mismatch")
            # The verified source is already the pre-upgrade snapshot. A second
            # backup nested in this fresh clone can exceed Windows path limits.
            with destination.write() as db:
                migrate(db)
                destination.preferences(db)
            for item in manifest["items"]:
                target = output_path(dest, item["id"])
                write_new(target, _read(origin / target.name, 4096, item["digest"]))
            if destination.audit_outputs():
                raise Fault("backup_mismatch")
            with destination.write() as db:
                db.execute("UPDATE info SET epoch=?,revision=revision+1", (uid(),))
                db.execute("UPDATE jobs SET revision=revision+1")
                db.execute("UPDATE demos SET availability='recheck'")
                db.execute(
                    """UPDATE import_items SET revision=revision+1,state='interrupted',
                       reason='restore_recheck' WHERE state IN ('queued','copying','cancelling')"""
                )
                destination.event(db, "catalog.restored")
                verify(db)
            write_new(dest / "verified.json", encoded({"source": backup_id, "verified": stamp()}))
        return label


def maintenance(root: Path, operation: str, source: str | None) -> int:
    try:
        book = Catalog(root)
        if operation == "backup" and source is None:
            label = backup(book)
        elif operation == "restore-check" and source is not None:
            label = restore_check(book, source)
        else:
            raise Fault("check_arguments", 422)
    except (OSError, Fault, Refused, ValueError, KeyError, TypeError, sqlite3.Error) as exc:
        reason = exc.code if isinstance(exc, Fault) else "check_storage_and_backup"
        print(json.dumps({"status": "refused", "reason": reason}))
        return 2
    print(json.dumps({"status": "verified", "operation": operation, "id": label}))
    return 0
