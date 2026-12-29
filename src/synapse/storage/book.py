"""Shared transaction boundary for reservations, attempts and durable events."""

from __future__ import annotations

import json
import os
import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from pathlib import Path

from synapse.core.jobs.domain import Fault, Object, digest, encoded, settings, stamp, uid
from synapse.core.resources import Profile, Refused, Request, Reservations, assess, usage

from . import schema
from .files import directory, inspect_file, write_new

MIB = 1024 * 1024
SLOT_BYTES = 2 * MIB
CATALOG_LIMIT = 128 * MIB


class Book:
    def __init__(self, root: Path, profile: Profile | None = None) -> None:
        self.root = root.resolve(strict=True)
        self.profile = profile or Profile.load(self.root / "configs/hardware/laptop.json")
        self.budget = Reservations(self.root, self.profile)
        self.path = self.budget.directory / "holds.sqlite3"

    def preflight(self, estimate: int, conn: sqlite3.Connection | None = None) -> None:
        held = (
            {}
            if conn is None
            else dict(conn.execute("SELECT category, SUM(peak) FROM holds GROUP BY category"))
        )
        assess(
            self.profile,
            Request("temporary", estimate),
            free=self.budget._free(),
            used=usage(self.root, "temporary"),
            held=held,
        )

    def initialize(self) -> None:
        """Back up an idle supported predecessor before upgrading the catalog."""
        if os.path.lexists(self.path):
            with self.read() as db:
                version = db.execute("PRAGMA user_version").fetchone()[0]
                if version not in range(schema.VERSION + 1):
                    raise Fault("unsupported_schema", 503)
                if version < schema.VERSION:
                    self.preflight(2 * inspect_file(self.path) + MIB, db)
                    if db.execute("SELECT COUNT(*) FROM holds").fetchone()[0]:
                        raise Fault("migration_requires_idle_book", 503)
                    folder = directory(self.root, ".runtime", "console", "backups", uid())
                    snapshot(db, folder)
        else:
            self.preflight(MIB)
        with self.write() as db:
            schema.migrate(db)
            self.preferences(db)

    @contextmanager
    def read(self) -> Iterator[sqlite3.Connection]:
        directory(self.root, ".runtime", "reservations", create=False)
        inspect_file(self.path)
        uri = self.path.as_uri() + "?mode=ro"
        with closing(sqlite3.connect(uri, uri=True, timeout=2, isolation_level=None)) as db:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA foreign_keys=ON")
            if db.execute("PRAGMA foreign_keys").fetchone()[0] != 1:
                raise Fault("foreign_keys_required", 503)
            db.execute("BEGIN")
            yield db

    @contextmanager
    def write(self) -> Iterator[sqlite3.Connection]:
        with self.budget.writer() as db:
            db.row_factory = sqlite3.Row
            yield db

    @staticmethod
    def preferences(db: sqlite3.Connection) -> Object:
        row = db.execute("SELECT preferences, revision FROM info WHERE singleton=1").fetchone()
        if not row:
            raise Fault("invalid_settings", 503)
        return {
            "schema": 1,
            "revision": row["revision"],
            **settings(json.loads(row["preferences"])),
        }

    @staticmethod
    def event(
        db: sqlite3.Connection,
        kind: str,
        row: sqlite3.Row | None = None,
        *,
        revision: int = 0,
        code: str | None = None,
    ) -> None:
        db.execute(
            """INSERT INTO events(kind,job,state,revision,completed,code,created)
               VALUES(?,?,?,?,?,?,?)""",
            (
                kind,
                row["id"] if row else None,
                row["state"] if row else None,
                row["revision"] if row else revision,
                row["completed"] if row else None,
                code,
                stamp(),
            ),
        )

    def allow_growth(self, db: sqlite3.Connection) -> None:
        if self.path.stat().st_size > CATALOG_LIMIT:
            raise Fault("catalog_full", 507)
        try:
            self.preflight(MIB, db)
        except Refused:
            raise Fault("storage_pressure", 507) from None


def snapshot(source: sqlite3.Connection, folder: Path) -> Path:
    """Back up only a stable read transaction, never an in-progress writer."""
    path = folder / "catalog.sqlite3"
    path.touch(exist_ok=False)
    with closing(sqlite3.connect(path, timeout=2)) as dst:
        dst.execute("PRAGMA foreign_keys=ON")
        source.backup(dst)
        schema.verify(dst)
        version = dst.execute("PRAGMA user_version").fetchone()[0]
    inspect_file(path, limit=CATALOG_LIMIT + 2 * MIB)
    write_new(
        folder / "catalog.json",
        encoded({"schema": version, "sha256": digest(path.read_bytes()), "created": stamp()}),
    )
    return path
