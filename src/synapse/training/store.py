"""Serializable console commands, experiment lineage and immutable artifacts."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sqlite3
import time
from collections.abc import Iterator
from contextlib import contextmanager
from importlib import import_module
from pathlib import Path

from synapse.acquisition.rights.ledger import freeze
from synapse.core.jobs.domain import Fault, Object, identifier, stamp, uid
from synapse.core.resources import Refused, Request, assess, usage
from synapse.datasets.artifacts import checksum, encode
from synapse.datasets.review import summary
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory, gate, inspect_file, write_new

ps = import_module("psutil")
SPACE = 256 * 1024**2
ACTIVE = {"Preparing", "Running", "Saving", "Pausing", "Stopping", "Evaluating"}


def digest(obj: object) -> str:
    return hashlib.sha256(encode(obj)).hexdigest()


def permission(book: Catalog, source: str) -> str:
    if source == "generated":
        return "generated-v1"
    if source != "mirage" or summary(book) is None:
        raise Fault("training_permission", 403)
    pin = directory(book.root, "configs", "private", create=False) / "pilot-version.txt"
    selection = pin.read_text("ascii")
    version = selection.split()[0]
    path = directory(book.root, "datasets", "private-pilots", version, create=False) / "basis.json"
    if checksum(path) != version:
        raise Fault("training_permission", 403)
    with book.read() as db:
        reviews = [
            freeze(db, g["source"], g["grant"]["scope"], "training").review
            for g in json.loads(path.read_bytes())["inputs"]
        ]
    return digest([selection, reviews])


def authorize(book: Catalog, run: Object) -> None:
    if permission(book, run["draft"]["source"]) != run["_permit"]:
        raise Fault("training_permission", 403)


def review(book: Catalog, root: Path, draft: Object) -> Object:
    source = draft["source"]
    permit = permission(book, source)
    exe = root / ".venv-cpu/Scripts/python.exe"
    if not exe.is_file():
        raise Fault("training_runtime", 409)
    ram = 4_000_000_000 if source == "mirage" else 1_000_000_000
    battery = ps.sensors_battery()
    if (
        not battery
        or not battery.power_plugged
        or ps.virtual_memory().available < book.profile.ram_headroom + ram
    ):
        raise Fault("training_power", 409)
    with book.read() as conn:
        held = dict(conn.execute("SELECT category,SUM(peak) FROM holds GROUP BY category"))
    try:
        assess(
            book.profile,
            Request("checkpoints", SPACE),
            free=shutil.disk_usage(book.root).free,
            used=usage(book.root, "checkpoints"),
            held=held,
        )
    except Refused:
        raise Fault("training_capacity", 409) from None
    files = [
        "uv.lock",
        "src/synapse/imitation/engine.py",
        "src/synapse/evaluation/cohort.py",
        "src/synapse/features/motion.py",
        "src/synapse/models/movement.py",
        "src/synapse/training/worker.py",
        "src/synapse/training/store.py",
    ]
    code = digest({f: checksum(root / f) for f in files})
    return {
        "token": digest([draft, permit, code]),
        "dataset": permit[:12],
        "code": code[:12],
        "disk": SPACE,
        "ram": ram,
        "vram": 0,
        "device": "CPU",
        "rows": 3072 if source == "mirage" else 2048,
        "shape": [draft["batch"], 32, 16],
        "parameters": 65922 if draft["model"] == "feedforward" else 137090,
    }


def folder(book: Catalog) -> Path:
    return directory(book.root, "checkpoints", "console-v1")


@contextmanager
def transaction(book: Catalog) -> Iterator[sqlite3.Connection]:
    path = folder(book) / "runs.sqlite3"
    if os.path.lexists(path):
        inspect_file(path, limit=128_000_000)
    db = sqlite3.connect(path, timeout=5)
    try:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY, body BLOB)")
        db.execute(
            "CREATE TABLE IF NOT EXISTS receipts(key TEXT PRIMARY KEY, hash TEXT, result BLOB)"
        )
        db.execute(
            "CREATE TABLE IF NOT EXISTS events(id TEXT, at TEXT, action TEXT, revision INTEGER)"
        )
        db.execute("CREATE TABLE IF NOT EXISTS picks(dataset TEXT, id TEXT)")
        db.execute("CREATE TABLE IF NOT EXISTS forecasts(id TEXT PRIMARY KEY, body BLOB)")
        yield db
        db.commit()
    finally:
        db.close()


def fetch(db: sqlite3.Connection, rid: str) -> Object:
    row = db.execute("SELECT body FROM runs WHERE id=?", (identifier(rid),)).fetchone()
    if not row:
        raise Fault("job_not_found", 404)
    obj: Object = json.loads(row[0])
    return obj


def save(db: sqlite3.Connection, run: Object, event: str = "") -> None:
    if event:
        run["revision"] += 1
        db.execute(
            "INSERT INTO events VALUES(?,?,?,?)", (run["id"], stamp(), event, run["revision"])
        )
    run["_heartbeat"] = time.time()
    db.execute(
        "INSERT INTO runs VALUES(?,?) ON CONFLICT(id) DO UPDATE SET body=excluded.body",
        (run["id"], encode(run)),
    )


def runs(db: sqlite3.Connection) -> list[Object]:
    return [
        json.loads(r[0]) for r in db.execute("SELECT body FROM runs ORDER BY rowid DESC LIMIT 64")
    ]


def recover(db: sqlite3.Connection, book: Catalog) -> None:
    for r in runs(db):
        if r["state"] not in ACTIVE or time.time() - r["_heartbeat"] < 90:
            continue
        if r.get("_pid") and ps.pid_exists(r["_pid"]):
            continue
        if token := r.get("_reservation"):
            # The worker gate is held for the entire write, including release.
            # Reconcile only the exact hold registered for this attempt.
            try:
                with gate(book.root, "worker"), book.budget.writer() as ledger:
                    ledger.execute(
                        "DELETE FROM holds WHERE token=? AND category='checkpoints' AND peak=?",
                        (token, SPACE),
                    )
            except (Fault, Refused):
                continue
        r.update(
            state=r["_prior"] if r["state"] == "Evaluating" else "Interrupted",
            error="Worker exited. Verify storage and the last checkpoint before resuming.",
        )
        save(db, r, "worker lost")


def put(book: Catalog, data: bytes) -> Object:
    if not 0 < len(data) <= 8_000_000:
        raise ValueError("artifact size")
    name = uid()
    path = folder(book) / (name + ".bin")
    write_new(path, data)
    if checksum(path) != hashlib.sha256(data).hexdigest():
        raise ValueError("artifact reread")
    return {"id": name, "digest": hashlib.sha256(data).hexdigest(), "bytes": len(data)}


def read(book: Catalog, ref: Object) -> bytes:
    path = folder(book) / (identifier(ref["id"]) + ".bin")
    try:
        if inspect_file(path, limit=8_000_000) == ref["bytes"]:
            data = path.read_bytes()
            if hashlib.sha256(data).hexdigest() == ref["digest"]:
                return data
    except (OSError, Fault, Refused):
        pass
    raise Fault("checkpoint_unavailable", 409)


def public(run: Object) -> Object:
    return {k: v for k, v in run.items() if not k.startswith("_")}


def current(db: sqlite3.Connection, dataset: str) -> str | None:
    row = db.execute(
        "SELECT id FROM picks WHERE dataset=? ORDER BY rowid DESC LIMIT 1", (dataset,)
    ).fetchone()
    return str(row[0]) if row else None


def change(
    db: sqlite3.Connection, book: Catalog, r: Object, action: str, previous: str | None
) -> bool:
    state = r["state"]
    launch = False
    if action == "stop" and state in ("Paused", "Interrupted"):
        r["state"] = "Stopped"
    elif action in ("pause", "save", "stop") and state == "Running":
        r["state"] = {"pause": "Pausing", "save": "Saving", "stop": "Stopping"}[action]
    elif action == "stop" and state == "Preparing":
        r["state"] = "Stopping"
    elif (action == "resume" and state in ("Paused", "Interrupted")) or (
        action == "evaluate" and state in ("Completed", "Stopped", "Paused")
    ):
        read(book, r["latest"] or {})
        r["_prior"] = state
        r["state"] = "Preparing" if action == "resume" else "Evaluating"
        r["_attempt"] = uid()
        r["_pid"] = None
        r["_reservation"] = None
        r["attempts"] += 1
        r["error"] = None
        launch = True
    elif (
        state == "Completed"
        and r.get("best")
        and action in ("archive", "restore", "promote", "rollback", "export")
    ):
        active = current(db, r["_permit"])
        if action == "restore" and r["archived"]:
            read(book, r["best"])
            r["archived"] = False
        elif action == "archive" and not r["archived"] and active != r["id"]:
            read(book, r["best"])
            r["archived"] = True
        elif action in ("promote", "rollback") and not r["archived"] and active != r["id"]:
            if active != previous:
                raise Fault("stale_revision", 412)
            if (
                action == "rollback"
                and not db.execute(
                    "SELECT 1 FROM picks WHERE dataset=? AND id=?", (r["_permit"], r["id"])
                ).fetchone()
            ):
                raise Fault("action_unavailable")
            read(book, r["best"])
            db.execute("INSERT INTO picks VALUES(?,?)", (r["_permit"], r["id"]))
            r["everPromoted"] = True
        elif (
            action == "export"
            and not r["archived"]
            and not r.get("exported")
            and r["draft"]["source"] == "generated"
        ):
            read(book, r["best"])
            data = encode({k: r[k] for k in ("review", "curve", "layers")})
            report = folder(book) / (r["id"] + ".json")
            if not os.path.lexists(report):
                write_new(report, data)
            inspect_file(report, limit=8_000_000)
            if checksum(report) != hashlib.sha256(data).hexdigest():
                raise Fault("checkpoint_unavailable")
            r["exported"] = True
        else:
            raise Fault("action_unavailable")
    else:
        raise Fault("action_unavailable")
    save(db, r, action)
    return launch
