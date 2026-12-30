"""Round-trip original actions through the authenticated boundary."""

import shutil
from pathlib import Path

import pytest

from synapse.core.resources import Reservations
from tests.api.test_service import service


@pytest.fixture
def browser(tmp_path, monkeypatch):
    monkeypatch.setattr(Reservations, "_free", lambda _: 300_000_000_000)
    shutil.copytree(Path("configs/simulation"), tmp_path / "configs/simulation")
    with service(tmp_path) as client:
        client.pair()
        yield client


def test_lab(browser):
    url = "/simulation/episodes"
    setup = {"layout": "switchyard", "mode": "escort", "seed": 17}
    summary = browser.call(url, "POST", {"source": setup, "view": "headless"})
    assert summary["frames"] == [] and summary["outcome"] == "captured"
    record = summary["trace"]
    limited = browser.call(url, "POST", {"source": record})
    assert all(f["sentry"] is None for f in limited["frames"])
    assert limited["frames"][0]["contact"] == [0, 0, 0]
    truth = browser.call(url, "POST", {"source": record, "view": "spectator"})
    assert truth["frames"][0]["sentry"] and truth["trace"] == limited["trace"] == record
    assert len(truth["frames"]) == truth["steps"] + 1
    record["hashes"][3] = "a" * 64
    assert browser.call(url, "POST", {"source": record}) == dict(mismatch=3, version="relay-1")
    record["actions"][0][3] = -1
    browser.call(url, "POST", {"source": record}, expected=422)
    for patch in (
        {"layout": "../config"},
        {"mode": "live"},
        {"seed": True},
        {"cap": 289},
        {"hashes": []},
    ):
        browser.call(url, "POST", {"source": {**setup, **patch}}, expected=422)


def test_changed_trace_rejected_before_display(browser):
    url = "/simulation/episodes"
    record = browser.call(url, "POST", {"source": {"cap": 8}})["trace"]

    def submit(**changes):
        return browser.call(url, "POST", {"source": {**record, **changes}, "view": "spectator"})

    assert submit(seed=18) == {"mismatch": 0, "version": "relay-1"}
    assert submit(version="relay-2") == {"mismatch": 0, "version": "relay-1"}
    assert submit(actions=record["actions"][:-1])["mismatch"] == 8
    assert submit(hashes=record["hashes"][:-1])["mismatch"] == 8
    assert submit(actions=record["actions"] + [[0, 0, 0, 0]])["mismatch"] == 8
    changed = record["actions"][:]
    changed[1] = [0, 0, 0, 0]
    assert submit(actions=changed)["mismatch"] == 2


def test_study_missing(browser):
    assert browser.call("/simulation/study") is None


def test_study_partial_and_corrupt(browser, tmp_path):
    import json

    folder = tmp_path / "storage" / "simulation" / "policy" / ("1" * 32)
    folder.mkdir(parents=True)
    (folder / "manifest.json").write_text(json.dumps(dict(arms=[["B", 17, "full"]])))
    entry = dict(
        key="B-17-full",
        interactions=0,
        examples=14,
        updates=[],
        score=dict(wins=[1] * 32, deaths=0),
        private="excluded",
    )
    file = folder / "result-0.json"
    file.write_text(json.dumps(entry))
    result = browser.call("/simulation/study")
    assert not result["complete"] and result["arms"][0]["wins"] == 32
    assert "excluded" not in str(result)
    file.write_text("{}")
    browser.call("/simulation/study", expected=409)
