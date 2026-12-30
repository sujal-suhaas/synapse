"""Real local HTTP with an isolated worker and generated envelopes only."""

from __future__ import annotations

import json
import time
from pathlib import Path

import pytest

from synapse.core.jobs.domain import Object, digest, uid
from synapse.core.resources import Reservations
from synapse.monitoring.live import Stream
from tests.api.test_service import Browser, service
from tests.intake_samples import bundle, demo


def _register(client: Browser) -> str:
    inbox = client.call("/inbox")
    folder = next(x for x in inbox["choices"] if x["folder"])
    assert folder["count"] == 2
    form = {
        "category": "simulated",
        "provider": "simulator",
        "retention": "until_review",
        "listing": inbox["listing"],
        "handles": [folder["handle"]],
    }
    client.call("/sources", "POST", {**form, "path": "elsewhere"}, key=uid(), expected=422)
    key = uid()
    created = client.call("/sources", "POST", form, key=key, expected=201)
    assert client.call("/sources", "POST", form, key=key, expected=201) == created
    client.call("/sources", "POST", {**form, "handles": [uid()]}, key=key, expected=409)
    return str(created["id"])


def _approve(client: Browser, source: str) -> None:
    client.call("/imports/preview", "POST", {"source": source}, key=uid(), revision=1, expected=403)
    fields = {"decision": "allow", "purpose": "intake", "basis": "original", "evidence": uid()}
    route = f"/sources/{source}/reviews"
    client.call(route, "POST", fields, key=uid(), expected=428)
    accepted = client.call(route, "POST", fields, key=uid(), revision=1)
    assert accepted["revision"] == 2
    client.call(route, "POST", fields, key=uid(), revision=1, expected=412)
    view = client.call("/sources/" + source)
    assert view["reviews"][0]["status"] == "allowed"
    assert "scope" not in view


def _import(client: Browser, source: str, repeat: bool = False) -> Object:
    selection = {"source": source}
    key = uid()
    preview = client.call("/imports/preview", "POST", selection, key=key, revision=2)
    assert len(preview["items"]) == 3 and preview["eligible"] == 2
    assert preview["peak"] > preview["bytes"] and preview["remaining"] > preview["reserve"]
    assert any(x["same_as"] for x in preview["items"])
    assert any(x["existing"] for x in preview["items"]) == repeat
    assert (
        client.call("/imports/preview", "POST", selection, key=key, revision=2)["id"]
        == preview["id"]
    )
    form = {**selection, "preview": preview["id"]}
    if repeat:
        invalid = next(x["ordinal"] for x in preview["items"] if x["reason"])
        client.call(
            "/imports", "POST", {**form, "ordinals": [invalid]}, key=uid(), revision=2, expected=422
        )
        last = max(x["ordinal"] for x in preview["items"] if not x["reason"])
        form["ordinals"] = [last]
    key = uid()
    result = client.call("/imports", "POST", form, key=key, revision=2, expected=202)
    assert client.call("/imports", "POST", form, key=key, revision=2, expected=202) == result
    client.call("/imports", "POST", form, key=uid(), revision=2, expected=409)
    until = time.monotonic() + 15
    while True:
        batch = client.call("/imports/" + result["id"])
        states = [x["state"] for x in batch["items"]]
        if not {"queued", "copying"} & set(states):
            break
        assert time.monotonic() < until, batch
        time.sleep(0.08)
    expected = ["quarantined", "duplicate"] if repeat else ["quarantined", "duplicate", "imported"]
    assert sorted(states) == sorted(expected), batch
    if repeat:
        assert [x["ordinal"] for x in batch["items"] if x["demo"]] == form["ordinals"]
    assert all(x["progress"] == x["bytes"] for x in batch["items"] if x["demo"])
    return batch


def test_http_approval_duplicate_revocation_and_restart(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(Reservations, "_free", lambda _: 300_000_000_000)
    monkeypatch.setattr(Stream, "dispatch_hold", lambda _: None)
    folder = tmp_path / "demos/inbox" / "data"
    folder.mkdir(parents=True)
    original = demo()
    path = folder / "input-canary.dem"
    path.write_bytes(original)
    (folder / "bundle.zip").write_bytes(
        bundle({"other.dem": original, "escape/../bad.dem": original})
    )
    with service(tmp_path) as client:
        client.call("/inbox", expected=401)
        client.pair()
        first = _register(client)
        _approve(client, first)
        batch = _import(client, first)
        second = _register(client)
        _approve(client, second)
        _import(client, second, True)
        snapshot = client.call("/snapshot")
        assert snapshot["registered_demos"] == 1
        assert snapshot["active_imports"] == snapshot["active"] == 0
        page = client.call("/demos?order=largest")
        assert page["total"] == 1 and client.call("/demos?offset=1")["items"] == []
        row = page["items"][0]
        assert row["sha256"] == digest(original) and row["status"] == "verified"
        assert not row["training_eligible"] and row["map_name"] == "de_mirage"
        assert row["build"] is None and "build" in row["gaps"]
        assert len(row["origins"]) == 2
        assert batch["review"] == next(
            link["review"] for link in row["origins"] if link["source"] == first
        )
        assert sum(1 for _ in (tmp_path / "demos/vault").glob("*.dem")) == 1
        for i, source in enumerate((first, second)):
            client.call(
                f"/sources/{source}/reviews",
                "POST",
                {
                    "decision": "withdraw",
                    "purpose": "intake",
                    "basis": "rescinded",
                    "evidence": uid(),
                },
                key=uid(),
                revision=2,
            )
            detail = client.call("/demos/" + row["id"])
            assert sum(o["allowed"] for o in detail["origins"]) == 1 - i
            if i == 0:
                assert detail["status"] == "verified"
                assert not client.call("/imports/" + batch["id"])["allowed"]
            else:
                assert detail["status"] == "restricted"
                assert detail["sha256"] is None and detail["map_name"] is None
        for query in ("/imports", "/sources", "/logs", "/snapshot", "/demos"):
            public = json.dumps(client.call(query))
            assert "canary" not in public and "escape/" not in public
    with service(tmp_path) as client:
        client.pair()
        assert client.call("/demos")["items"][0]["status"] == "restricted"
        assert client.call("/imports")["total"] == 2
    assert path.read_bytes() == original
