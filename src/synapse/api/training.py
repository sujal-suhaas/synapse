"""Local training commands. No user-supplied program, filename or split."""

import json
import subprocess
import sys
from pathlib import Path
from threading import Thread
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Request
from pydantic import Field

from synapse.api.boundary import key, revision
from synapse.api.models import Id, Strict
from synapse.core.jobs.domain import Fault, Object, stamp, uid
from synapse.datasets.artifacts import encode
from synapse.storage.catalog import Catalog
from synapse.training.store import (
    ACTIVE,
    authorize,
    change,
    current,
    digest,
    fetch,
    permission,
    public,
    read,
    recover,
    review,
    runs,
    save,
    transaction,
)


class Draft(Strict):
    name: str = Field(min_length=1, max_length=48, pattern=r"^[A-Za-z0-9][A-Za-z0-9 _.-]*$")
    source: Literal["generated", "mirage"]
    model: Literal["feedforward", "gru"]
    epochs: int = Field(ge=1, le=6)
    seed: int = Field(ge=1, le=99999)
    batch: Literal[16, 32, 64]
    learning_rate: float = Field(ge=0.00001, le=0.01)
    weight_decay: float = Field(ge=0, le=0.01)
    dropout: float = Field(ge=0, le=0.5)
    sample: bool
    slots: Literal[32]
    channels: Literal[16]
    parent: Id | None = None


class Start(Strict):
    draft: Draft
    token: str = Field(pattern="^[a-f0-9]{64}$")


class Change(Strict):
    action: Literal[
        "pause",
        "resume",
        "stop",
        "save",
        "evaluate",
        "archive",
        "restore",
        "promote",
        "rollback",
        "export",
    ]
    previous: Id | None = None


class Commit(Strict):
    run: Id
    index: int = Field(ge=0, lt=24)
    other: Id | None = None


class Reveal(Strict):
    pass


def launch(book: Catalog, root: Path, run: Object) -> None:
    try:
        proc = subprocess.Popen(
            [
                root / ".venv-cpu/Scripts/python.exe",
                "-I",
                "-B",
                "-m",
                "synapse.training.worker",
                str(book.root),
                run["id"],
                run["_attempt"],
            ],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
        )
        Thread(target=proc.wait, daemon=True).start()
    except OSError:
        with transaction(book) as db:
            r = fetch(db, run["id"])
            r.update(
                state=r.get("_prior", "Failed"), error="Could not start the locked CPU worker."
            )
            save(db, r, "launch failed")


def issue(
    book: Catalog, root: Path, k: str, body: Start | Change, rid: str = "", rev: int = 0
) -> Object:
    try:
        UUID(k)
    except ValueError:
        raise Fault("invalid_parameter", 422) from None
    k = UUID(k).hex
    fingerprint = digest([body.model_dump(), rid, rev])
    spawn = False
    with transaction(book) as db:
        existing = db.execute("SELECT hash,result FROM receipts WHERE key=?", (k,)).fetchone()
        if existing:
            if existing[0] != fingerprint:
                raise Fault("idempotency_conflict")
            result: Object = json.loads(existing[1])
            return result
        recover(db, book)
        all_runs = runs(db)
        if isinstance(body, Start):
            draft = body.draft.model_dump()
            if body.draft.parent:
                authorize(book, fetch(db, body.draft.parent))
            if len(all_runs) >= 64:
                raise Fault("training_capacity")
            permit = permission(book, body.draft.source)
            checked = review(book, root, draft)
            if body.token != checked["token"] or permit != permission(book, body.draft.source):
                raise Fault("stale_revision", 412)
            r: Object = dict(
                id=uid(),
                created=stamp(),
                revision=0,
                state="Preparing",
                draft=draft,
                review=checked,
                attempts=1,
                step=0,
                epoch=0,
                cursor=0,
                seconds=0,
                curve=[],
                layers=[],
                saves=0,
                best=None,
                latest=None,
                error=None,
                archived=False,
                _permit=permit,
                _attempt=uid(),
            )
            save(db, r, "created")
            spawn = True
        else:
            r = fetch(db, rid)
            authorize(book, r)
            if r["revision"] != rev:
                raise Fault("stale_revision", 412)
            if body.action in ("resume", "evaluate"):
                if (
                    r["archived"]
                    or not r["latest"]
                    or review(book, root, r["draft"]) != r["review"]
                ):
                    raise Fault("checkpoint_unavailable")
            if body.action == "save" and r["saves"] >= 24:
                raise Fault("training_capacity")
            spawn = change(db, book, r, body.action, body.previous)
        if spawn and any(t["state"] in ACTIVE for t in all_runs):
            raise Fault("worker_busy", 409)
        receipt = {"id": r["id"], "revision": r["revision"], "state": r["state"]}
        db.execute("INSERT INTO receipts VALUES(?,?,?)", (k, fingerprint, encode(receipt)))
    if spawn:
        launch(book, root, r)
    return receipt


def example(book: Catalog, r: Object, i: int) -> Object:
    authorize(book, r)
    if r["state"] != "Completed" or r["archived"] or not r.get("_examples") or not 0 <= i < 24:
        raise Fault("action_unavailable")
    read(book, r["best"])
    result: Object = json.loads(read(book, r["_examples"]))[i]
    return result


def router(book: Catalog, root: Path) -> APIRouter:
    api = APIRouter()

    @api.post("/training/validate")
    def validate(body: Draft) -> Object:
        if body.parent:
            with transaction(book) as db:
                authorize(book, fetch(db, body.parent))
        return review(book, root, body.model_dump())

    @api.get("/runs")
    def listing() -> Object:
        with transaction(book) as db:
            recover(db, book)
            items = []
            for r in runs(db):
                try:
                    authorize(book, r)
                except Fault:
                    continue
                item = public(r)
                item["promoted"] = current(db, r["_permit"]) == r["id"]
                items.append(item)
            return {"items": items}

    @api.post("/runs", status_code=202)
    def start(body: Start, request: Request) -> Object:
        return issue(book, root, key(request), body)

    @api.post("/runs/{rid}/commands", status_code=202)
    def command(rid: Id, body: Change, request: Request) -> Object:
        return issue(book, root, key(request), body, rid, revision(request))

    @api.get("/runs/{rid}/verify")
    def verify(rid: Id) -> Object:
        with transaction(book) as db:
            selected = fetch(db, rid)
            authorize(book, selected)
            if not selected["latest"]:
                raise Fault("action_unavailable")
            read(book, selected["latest"])
            if selected["best"]:
                read(book, selected["best"])
            return {
                "revision": selected["revision"],
                "verified": True,
                "events": [
                    {"action": row[0], "at": row[1]}
                    for row in db.execute(
                        "SELECT action,at FROM events WHERE id=? ORDER BY rowid DESC LIMIT 32",
                        (rid,),
                    )
                ],
            }

    @api.get("/observations/{rid}/{index}")
    def context(rid: Id, index: int) -> Object:
        with transaction(book) as db:
            selected = fetch(db, rid)
            item = example(book, selected, index)
            return {
                "run": rid,
                "index": index,
                "version": selected["best"]["id"],
                "history": item["history"],
                "channels": selected["channels"],
            }

    @api.post("/predictions")
    def commit(body: Commit, request: Request) -> Object:
        try:
            identity = UUID(key(request)).hex
        except ValueError:
            raise Fault("invalid_parameter", 422) from None
        with transaction(book) as db:
            selected = fetch(db, body.run)
            tips = example(book, selected, body.index)["tips"]
            versions = [selected["best"]["id"]]
            if body.other:
                other = fetch(db, body.other)
                if other["_permit"] != selected["_permit"] or body.other == body.run:
                    raise Fault("invalid_parameter", 422)
                candidate = example(book, other, body.index)
                if candidate["history"] != example(book, selected, body.index)["history"]:
                    raise Fault("invalid_parameter", 422)
                tips["comparison"] = candidate["tips"]["model"]
                versions.append(other["best"]["id"])
            payload = {"id": identity, **body.model_dump(), "versions": versions, "tips": tips}
            old = db.execute("SELECT body FROM forecasts WHERE id=?", (identity,)).fetchone()
            if old and old[0] != encode(payload):
                raise Fault("idempotency_conflict")
            db.execute("INSERT OR IGNORE INTO forecasts VALUES(?,?)", (identity, encode(payload)))
            return payload

    @api.post("/predictions/{pid}/reveal")
    def reveal(pid: Id, body: Reveal) -> Object:
        with transaction(book) as db:
            row = db.execute("SELECT body FROM forecasts WHERE id=?", (pid,)).fetchone()
            if not row:
                raise Fault("action_unavailable")
            prediction = json.loads(row[0])
            if prediction["other"]:
                authorize(book, fetch(db, prediction["other"]))
            data = example(book, fetch(db, prediction["run"]), prediction["index"])
            return {"id": pid, "actual": data["future"]}

    return api
