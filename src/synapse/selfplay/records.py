"""Private write-once artifacts and a transactional, revisioned champion journal."""

import json
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any

from synapse.core.jobs.domain import stamp
from synapse.datasets.artifacts import encode
from synapse.selfplay.league import Match, ordered
from synapse.selfplay.population import digest
from synapse.storage.files import inspect_file, write_new

MAX = 4_000_000
type Data = dict[str, Any]


def read(path: Path) -> Data:
    inspect_file(path, limit=MAX)
    payload = json.loads(path.read_bytes())
    if not isinstance(payload, dict) or digest(payload["data"]) != payload["hash"]:
        raise ValueError("damaged artifact")
    value = payload["data"]
    if not isinstance(value, dict):
        raise ValueError("invalid structure")
    return value


def publish(path: Path, value: Data) -> None:
    raw = encode(dict(data=value, hash=digest(value)))
    if len(raw) > MAX:
        raise ValueError("storage limit")
    if not path.exists():
        stage = path.with_suffix(".part")
        if stage.exists():
            if encode(read(stage)) != encode(value):
                raise ValueError("unverified stage")
        else:
            write_new(stage, raw)
        if encode(read(stage)) != encode(value):
            raise ValueError("stage mismatch")
        # The caller owns the exclusive worker lease. No overwrite of a finished artifact.
        if path.exists():
            raise FileExistsError(path.name)
        stage.rename(path)
    if encode(read(path)) != encode(value):
        raise ValueError("pinned evidence differs")


def load_matches(folder: Path) -> list[Match]:
    games = read(folder / "games.json")["games"]
    return ordered(
        [
            Match(a, b, seed, outcome, cause, tuple((i, j) for i, j in moves), ref)
            for a, b, seed, outcome, cause, moves, ref in games
        ]
    )


def validate_files(folder: Path) -> Data:
    report = read(folder / "report.json")
    for name in ("G0", "G1", "G2", "manifest", "games"):
        if digest(read(folder / f"{name}.json")) != report["pins"][name]:
            raise ValueError("pin mismatch")
    return report


def journal(folder: Path) -> Path:
    path = folder / "champion.sqlite3"
    for file in (path, path.with_name(path.name + "-journal")):
        if file.exists() or file.is_symlink():
            inspect_file(file, limit=1_000_000)
    return path


def history(folder: Path, binding: str) -> list[str]:
    path = journal(folder)
    if not path.exists():
        raise ValueError("missing decision")
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        entries = db.execute("SELECT action, binding FROM events ORDER BY revision").fetchall()
    actions = [a for a, b in entries if b == binding]
    if len(actions) != len(entries) or actions not in (
        ["retain"],
        ["promote"],
        ["promote", "rollback"],
    ):
        raise ValueError("unbound decision")
    return actions


def decide(folder: Path, binding: str, *, rollback: bool = False, resume: bool = False) -> str:
    report = validate_files(folder)
    if digest(report) != binding:
        raise ValueError("stale decision")
    with closing(sqlite3.connect(journal(folder), isolation_level=None)) as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute(
            "CREATE TABLE IF NOT EXISTS events(revision INTEGER PRIMARY KEY, action TEXT, binding TEXT, reason TEXT, created TEXT)"
        )
        rows = db.execute("SELECT action,binding FROM events ORDER BY revision").fetchall()
        if rollback:
            if rows != [("promote", binding)]:
                raise ValueError("no eligible promotion")
            action = "rollback"
        elif rows:
            if resume and all(b == binding for _, b in rows):
                return str(rows[-1][0])
            raise ValueError("decision exists")
        else:
            action = "retain" if report["reasons"] else "promote"
        db.execute(
            "INSERT INTO events VALUES(?,?,?,?,?)",
            (
                len(rows) + 1,
                action,
                binding,
                "operator rollback"
                if rollback
                else ",".join(report["reasons"]) or "all gates passed",
                stamp(),
            ),
        )
        db.commit()
        return action
