"""Generated fixtures only. Never load a tensor runtime in the coordinator."""

import json
import time
from pathlib import Path
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from synapse.api import training as api
from synapse.core.jobs.domain import Fault, uid
from synapse.core.resources import Profile, Request, Reservations
from synapse.storage.catalog import Catalog
from synapse.training import store
from tests.api.test_service import service

DRAFT = dict(
    name="Run",
    source="generated",
    model="gru",
    epochs=2,
    seed=7,
    batch=32,
    learning_rate=0.001,
    weight_decay=0.001,
    dropout=0.1,
    sample=False,
    slots=32,
    channels=16,
)
TOKEN = "a" * 64


@pytest.fixture
def book(tmp_path, monkeypatch):
    monkeypatch.setattr(Reservations, "_free", lambda _: 300_000_000_000)
    b = Catalog(tmp_path, Profile.load(Path("configs/hardware/laptop.json")))
    b.initialize()
    return b


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("channels", 17),
        ("slots", 31),
        ("dropout", float("nan")),
        ("epochs", 100),
        ("model", "file"),
        ("path", "arbitrary"),
    ],
)
def test_limits(key, value):
    with pytest.raises(ValidationError):
        api.Draft.model_validate({**DRAFT, key: value})


def test_admission(book, monkeypatch):
    exe = book.root / ".venv-cpu/Scripts/python.exe"
    exe.parent.mkdir(parents=True)
    exe.touch()
    monkeypatch.setattr(store.ps, "sensors_battery", lambda: SimpleNamespace(power_plugged=True))
    monkeypatch.setattr(
        store.ps, "virtual_memory", lambda: SimpleNamespace(available=40_000_000_000)
    )
    monkeypatch.setattr(store.shutil, "disk_usage", lambda _: SimpleNamespace(free=50))
    with pytest.raises(Fault) as exc:
        store.review(book, book.root, DRAFT)
    assert exc.value.code == "training_capacity"
    with pytest.raises(Fault) as exc:
        store.permission(book, "mirage")
    assert exc.value.code == "training_permission"


def test_controls(book, monkeypatch):
    launches = []
    monkeypatch.setattr(api, "launch", lambda *args: launches.append(args))
    monkeypatch.setattr(api, "review", lambda *args: {"token": TOKEN})
    start = api.Start(draft=api.Draft.model_validate(DRAFT), token=TOKEN)
    key = uid()
    with pytest.raises(Fault) as exc:
        api.issue(book, book.root, key, start.model_copy(update={"token": "b" * 64}))
    assert exc.value.status == 412
    one = api.issue(book, book.root, key, start)
    rid = one["id"]
    assert one == api.issue(book, book.root, key, start)
    with pytest.raises(Fault) as exc:
        api.issue(book, book.root, key, api.Change(action="stop"), rid, 1)
    assert exc.value.code == "idempotency_conflict"
    with pytest.raises(Fault):
        api.issue(book, book.root, uid(), start)
    assert len(launches) == 1
    with store.transaction(book) as db:
        r = store.fetch(db, rid)
        r["state"] = "Running"
        store.save(db, r, "running")
    body = api.Change(action="pause")
    with pytest.raises(Fault) as exc:
        api.issue(book, book.root, uid(), body, rid, 1)
    assert exc.value.status == 412
    key = uid()
    receipt = api.issue(book, book.root, key, body, rid, 2)
    assert receipt["state"] == "Pausing"
    assert receipt == api.issue(book, book.root, key, body, rid, 2)
    with pytest.raises(Fault):
        api.issue(book, book.root, uid(), body, rid, 3)
    token, _ = book.budget.reserve(Request("checkpoints", store.SPACE))
    with store.transaction(book) as db:
        r = store.fetch(db, rid)
        r.update(_reservation=token, _heartbeat=time.time() - 120)
        db.execute("UPDATE runs SET body=? WHERE id=?", (json.dumps(r), rid))
        store.recover(db, book)
        assert store.fetch(db, rid)["state"] == "Interrupted"
    with book.read() as db:
        assert not db.execute("SELECT 1 FROM holds").fetchone()


def completed(book, offset=0):
    ref = store.put(book, b"fixture")
    examples = [
        dict(
            history=[[i, 0] for i in range(32)],
            tips={"model": [3 + offset, 4]},
            future=[0, 0] if j != 23 else None,
        )
        for j in range(24)
    ]
    run = dict(
        id=uid(),
        draft=DRAFT,
        revision=0,
        state="Completed",
        archived=False,
        best=ref,
        latest=ref,
        _permit="generated-v1",
        _examples=store.put(book, json.dumps(examples).encode()),
        channels=["x", "y"],
        layers=[],
        curve=[],
        review={"dataset": "generated-v1"},
    )
    with store.transaction(book) as db:
        store.save(db, run, "completed")
    return run


def test_integrity_and_rollback(book):
    first, second = completed(book), completed(book)
    with store.transaction(book) as db:

        def change(run, action, previous=None):
            return store.change(db, book, run, action, previous)

        change(first, "archive")
        with pytest.raises(Fault):
            change(first, "promote")
        change(first, "restore")
        change(first, "export")
        report = store.folder(book) / (first["id"] + ".json")
        assert set(json.loads(report.read_bytes())) == {"review", "layers", "curve"}
        with pytest.raises(Fault):
            change(first, "export")
        change(first, "promote")
        for action in ("archive", "delete"):
            with pytest.raises(Fault):
                change(first, action)
        with pytest.raises(Fault):
            change(second, "promote")
        change(second, "promote", first["id"])
        change(first, "rollback", second["id"])
        assert store.read(book, first["best"]) == b"fixture"
        path = store.folder(book) / (second["best"]["id"] + ".bin")
        path.write_bytes(b"corrupt")
        with pytest.raises(Fault):
            change(second, "promote", first["id"])
        path.unlink()
        with pytest.raises(Fault):
            change(second, "rollback", first["id"])
        assert store.current(db, "generated-v1") == first["id"]
        assert db.execute("SELECT count(*) FROM picks").fetchone()[0] == 3


def test_forecast_boundary(book):
    first, second = completed(book), completed(book, 1)
    with service(book.root) as client:
        client.pair()
        assert all(not k.startswith("_") for r in client.call("/runs")["items"] for k in r)
        rid = first["id"]
        path = f"/observations/{rid}/0"
        context = client.call(path)
        assert set(context) == {"history", "run", "version", "index", "channels"}
        client.call(f"/predictions/{uid()}/reveal", "POST", {}, expected=409)
        body = dict(run=rid, index=0, other=second["id"])
        key = uid()
        forecast = client.call("/predictions", "POST", body, key=key)
        assert forecast == client.call("/predictions", "POST", body, key=key)
        assert set(forecast) == {"id", "run", "index", "other", "versions", "tips"}
        assert forecast["tips"] == {"model": [3, 4], "comparison": [4, 4]}
        assert client.call(f"/predictions/{key}/reveal", "POST", {})["actual"] == [0, 0]
        body["index"] = 23
        client.call("/predictions", "POST", body, key=key, expected=409)
        key = uid()
        client.call("/predictions", "POST", body, key=key)
        assert client.call(f"/predictions/{key}/reveal", "POST", {})["actual"] is None
        with store.transaction(book) as db:
            second["_permit"] = "revoked"
            store.save(db, second)
        client.call("/predictions", "POST", body, key=uid(), expected=422)
        client.call(f"/predictions/{key}/reveal", "POST", {}, expected=403)
        assert len(client.call("/runs")["items"]) == 1
