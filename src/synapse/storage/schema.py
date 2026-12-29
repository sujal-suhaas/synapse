"""Version one extends the existing reservation book in one rollback transaction."""

from __future__ import annotations

import sqlite3

from synapse.core.jobs.domain import (
    DEFAULTS,
    PRESETS,
    TRANSITIONS,
    Fault,
    digest,
    encoded,
    stamp,
    uid,
)

VERSION = 1
STATEMENTS = (
    """CREATE TABLE migrations(
        version INTEGER PRIMARY KEY, digest TEXT NOT NULL, installed TEXT NOT NULL,
        runtime TEXT NOT NULL)""",
    """CREATE TABLE info(
        singleton INTEGER PRIMARY KEY CHECK(singleton=1), epoch TEXT NOT NULL,
        preferences TEXT NOT NULL, revision INTEGER NOT NULL CHECK(revision>0))""",
    f"""CREATE TABLE jobs(
        id TEXT PRIMARY KEY NOT NULL, parent TEXT REFERENCES jobs(id),
        preset TEXT NOT NULL CHECK(preset IN {tuple(PRESETS)}),
        state TEXT NOT NULL CHECK(state IN {tuple(TRANSITIONS)}),
        revision INTEGER NOT NULL CHECK(revision>0), generation INTEGER NOT NULL DEFAULT 0,
        created TEXT NOT NULL, updated TEXT NOT NULL, fault TEXT,
        completed INTEGER NOT NULL DEFAULT 0 CHECK(completed>=0), total INTEGER NOT NULL,
        error_mm INTEGER NOT NULL DEFAULT 0 CHECK(error_mm>=0),
        CHECK(completed<=total AND total>0))""",
    "CREATE INDEX queue ON jobs(state,created,id)",
    "CREATE INDEX history ON jobs(created,id)",
    """CREATE TABLE attempts(
        id TEXT PRIMARY KEY NOT NULL, job TEXT NOT NULL REFERENCES jobs(id),
        generation INTEGER NOT NULL CHECK(generation>0), started TEXT NOT NULL,
        heartbeat TEXT NOT NULL, ended TEXT, UNIQUE(job,generation))""",
    """CREATE TABLE slot(
        cpu INTEGER PRIMARY KEY CHECK(cpu=1), attempt TEXT UNIQUE NOT NULL REFERENCES attempts(id),
        token TEXT UNIQUE NOT NULL REFERENCES holds(token))""",
    """CREATE TABLE intents(
        id TEXT PRIMARY KEY NOT NULL, attempt TEXT UNIQUE NOT NULL REFERENCES attempts(id),
        status TEXT NOT NULL CHECK(status IN ('staging','ready','quarantined','missing','corrupt')),
        digest TEXT, size INTEGER CHECK(size>0), verified TEXT)""",
    """CREATE TABLE receipts(
        actor TEXT NOT NULL, key_hash TEXT NOT NULL, fingerprint TEXT NOT NULL,
        response TEXT NOT NULL, created TEXT NOT NULL, PRIMARY KEY(actor,key_hash))""",
    """CREATE TABLE events(
        seq INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, job TEXT REFERENCES jobs(id),
        state TEXT, revision INTEGER NOT NULL, completed INTEGER,
        code TEXT, created TEXT NOT NULL)""",
    "CREATE INDEX job_events ON events(job,seq)",
)
FINGERPRINT = digest(encoded(STATEMENTS))


def verify(conn: sqlite3.Connection) -> None:
    if conn.execute("PRAGMA integrity_check").fetchall()[0][0] != "ok":
        raise Fault("catalog_integrity", 503)
    if conn.execute("PRAGMA foreign_key_check").fetchone():
        raise Fault("invalid_references", 503)


def migrate(conn: sqlite3.Connection) -> None:
    if not conn.in_transaction or conn.execute("PRAGMA foreign_keys").fetchone()[0] != 1:
        raise Fault("unsafe_migration", 503)
    version = conn.execute("PRAGMA user_version").fetchone()[0]
    if version == VERSION:
        row = conn.execute("SELECT digest FROM migrations WHERE version=?", (version,)).fetchone()
        if row is None or row[0] != FINGERPRINT:
            raise Fault("schema_mismatch", 503)
        verify(conn)
        return
    if version != 0:
        raise Fault("unsupported_schema", 503)
    tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    if tables != {"holds"} or conn.execute("SELECT 1 FROM holds LIMIT 1").fetchone():
        raise Fault("migration_requires_idle_book", 503)
    for statement in STATEMENTS:
        conn.execute(statement)
    conn.execute("INSERT INTO info VALUES(1,?,?,1)", (uid(), encoded(DEFAULTS).decode()))
    conn.execute(
        "INSERT INTO migrations VALUES(?,?,?,?)",
        (VERSION, FINGERPRINT, stamp(), sqlite3.sqlite_version),
    )
    verify(conn)
    conn.execute(f"PRAGMA user_version={VERSION}")
