"""Local append-only artifact store for a private experiment. Never accept upload paths."""

import hashlib
import json
import sqlite3
from collections.abc import Callable
from pathlib import Path
from typing import Any
from uuid import uuid4

from synapse.core.jobs.domain import stamp
from synapse.datasets.artifacts import encode
from synapse.storage.files import inspect_file, write_new


class Journal:
    def __init__(self, folder: Path, check: Callable[[], None], *, create: bool = False) -> None:
        self.folder = folder
        self.check = check
        self.attempt = uuid4().hex
        index = folder / "journal.sqlite3"
        if create:
            with index.open("xb"):
                pass
        inspect_file(index, limit=32_000_000)
        self.db = sqlite3.connect(index, timeout=5)
        if create:
            self.db.executescript("""
                CREATE TABLE artifacts (
                    seq INTEGER PRIMARY KEY, id TEXT UNIQUE NOT NULL, name TEXT NOT NULL,
                    digest TEXT NOT NULL, bytes INTEGER NOT NULL, attempt TEXT, created TEXT, meta TEXT
                );
                CREATE TABLE pointers (name TEXT PRIMARY KEY, id TEXT NOT NULL);
                CREATE TABLE events (seq INTEGER PRIMARY KEY, attempt TEXT, created TEXT, tag TEXT, payload TEXT);
            """)

    def note(self, tag: str, **values: Any) -> None:
        with self.db:
            self.db.execute(
                "INSERT INTO events VALUES(NULL,?,?,?,?)",
                (self.attempt, stamp(), tag, encode(values).decode()),
            )

    def pointer(self, name: str) -> str | None:
        row = self.db.execute("SELECT id FROM pointers WHERE name=?", (name,)).fetchone()
        return str(row[0]) if row else None

    def save(
        self,
        name: str,
        payload: bytes,
        *,
        also: tuple[str, ...] = (),
        replace: bool = False,
        meta: dict[str, Any] | None = None,
        expected: str | None = None,
    ) -> str:
        self.check()
        if not 0 < len(payload) <= 64_000_000:
            raise ValueError("artifact bound")
        uid = uuid4().hex
        path = self.folder / (uid + ".bin")
        digest = hashlib.sha256(payload).hexdigest()
        write_new(path, payload)
        if (
            inspect_file(path) != len(payload)
            or hashlib.sha256(path.read_bytes()).hexdigest() != digest
        ):
            raise ValueError("write verification")
        self.check()
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            if self.pointer(name) != expected or (
                not replace and any(self.pointer(p) for p in also)
            ):
                raise ValueError("stale or duplicate publication")
            self.db.execute(
                "INSERT INTO artifacts VALUES(NULL,?,?,?,?,?,?,?)",
                (
                    uid,
                    name,
                    digest,
                    len(payload),
                    self.attempt,
                    stamp(),
                    encode(meta or {}).decode(),
                ),
            )
            for key in (name, *also):
                self.db.execute("INSERT OR REPLACE INTO pointers VALUES(?,?)", (key, uid))
            self.db.execute(
                "INSERT INTO events VALUES(NULL,?,?,?,?)",
                (
                    self.attempt,
                    stamp(),
                    "published",
                    encode({"id": uid, "name": name, "also": also}).decode(),
                ),
            )
        return uid

    def get(self, name: str, *, prior: str | None = None) -> bytes:
        self.check()
        uid = prior or self.pointer(name)
        row = self.db.execute(
            "SELECT digest,bytes,name FROM artifacts WHERE id=?", (uid,)
        ).fetchone()
        if not row or not uid or len(uid) != 32 or not uid.isalnum() or (prior and name != row[2]):
            raise ValueError("missing artifact")
        path = self.folder / (uid + ".bin")
        if inspect_file(path, limit=64_000_000) != row[1]:
            raise ValueError("artifact size")
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != row[0]:
            raise ValueError("artifact digest")
        return data

    def record(self, name: str) -> dict[str, Any]:
        result: dict[str, Any] = json.loads(self.get(name))
        return result
