"""The paired service exposes bounded aggregates only."""

import hashlib
from pathlib import Path

import pytest

from synapse.api import behavior as reader
from synapse.core.jobs.domain import Fault
from synapse.core.resources import Reservations
from synapse.datasets.artifacts import encode
from tests.api.test_service import LIMITS, Catalog, service
from tests.behavior_sample import example


def write(root, doc):
    folder = root / doc["id"]
    folder.mkdir(parents=True)
    for name in ("manifest", "audit"):
        (folder / (name + ".json")).write_bytes(b"{}")
        doc[name] = hashlib.sha256(b"{}").hexdigest()
    payload = encode(doc)
    path = root / (hashlib.sha256(payload).hexdigest() + ".json")
    path.write_bytes(payload)
    return path


def test_private_review(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(Reservations, "_free", lambda _: 300_000_000_000)
    with service(tmp_path) as client:
        route = "/pilot/behavior"
        client.pair()
        assert client.call(route) is None
        path = write(tmp_path / "checkpoints/behavior-v1", example())
        monkeypatch.setattr(reader, "permission", lambda *_: "private")
        result = client.call(route)
        assert set(result) == {"version", "folds", "retain", "bounded"}
        assert len(result["folds"]) == 4 and "hidden" not in str(result)
        monkeypatch.setattr(reader, "permission", lambda *_: "changed")
        assert client.call(route) is None
        monkeypatch.setattr(reader, "permission", lambda *_: "private")
        path.write_bytes(b"{}")
        assert client.call(route) is None


@pytest.mark.parametrize("fault", ["seed", "support", "order", "evidence", "review"])
def test_reject_incomplete(tmp_path: Path, monkeypatch, fault: str):
    doc = example()
    first = doc["folds"][0]
    if fault == "seed":
        first["scores"][0] = first["scores"][3]
    if fault == "support":
        first["scores"][0]["movement_n"] -= 1
    if fault == "order":
        first["held"] = 1
    root = tmp_path / "checkpoints/behavior-v1"
    write(root, doc)
    if fault == "evidence":
        (root / doc["id"] / "audit.json").unlink()

    def permission(*args):
        if fault == "review":
            raise Fault("training_permission")
        return "private"

    monkeypatch.setattr(reader, "permission", permission)
    assert reader.behavior(Catalog(tmp_path, LIMITS)) is None
