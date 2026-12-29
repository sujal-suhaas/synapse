"""The durable job contract without a browser or hardware dependencies."""

import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

import pytest

from synapse.core.jobs.domain import Fault, result_bytes, segment, uid
from synapse.core.resources import Profile, Request, Reservations
from synapse.storage import schema
from synapse.storage.catalog import Catalog, current
from synapse.storage.files import gate, output_path, write_new

LIMITS = Profile.load(Path("configs/hardware/laptop.json"))


@pytest.fixture
def book(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Catalog:
    monkeypatch.setattr(Reservations, "_free", lambda _: 300_000_000_000)
    store = Catalog(tmp_path, LIMITS)
    store.initialize()
    return store


def test_concurrent_admission_and_crash(book: Catalog) -> None:
    key = uid()
    with ThreadPoolExecutor(4) as pool:
        accepted = list(pool.map(lambda _: book.command(key, "create", preset="quick"), range(4)))
        assert all(ack == accepted[0] for ack in accepted)
        other = book.command(uid(), "create", preset="standard")
        claims = list(pool.map(lambda _: book.claim(), range(4)))
    assert claims.count(None) == 3
    first = next(c for c in claims if c)
    with book.read() as db:
        assert db.execute("SELECT count(*) FROM holds").fetchone()[0] == 1
    assert book.job(other["job_id"])["blocked"] == "cpu_busy"
    book.started(first)
    book.progress(first, 1, segment(0))
    with gate(book.root, "worker"), pytest.raises(Fault, match="worker_busy"):
        book.recover()
    assert book.claim() is None
    book.recover()
    row = book.job(first.job)
    assert row["state"] == "INTERRUPTED" and row["progress"]["completed"] == 1
    book.command(uid(), "resume", job=first.job, revision=row["revision"])
    second = book.claim()
    assert second and second.job == first.job and second.generation == 2
    with pytest.raises(Fault, match="stale_attempt"):
        book.progress(first, 2, segment(1))
    with pytest.raises(Fault, match="stale_attempt"):
        book.finish(first, outcome="complete")
    book.finish(second, outcome="interrupted")
    assert book.command(key, "create", preset="quick") == accepted[0]
    with pytest.raises(Fault, match="key_conflict"):
        book.command(key, "create", preset="standard")


def test_pause_resume_and_stop_race(book: Catalog) -> None:
    receipt = book.command(uid(), "create", preset="quick")
    job = receipt["job_id"]
    claim = book.claim()
    assert claim
    book.started(claim)
    with pytest.raises(Fault, match="stale_revision"):
        book.command(uid(), "pause", revision=1, job=job)
    key = uid()
    ack = book.command(key, "pause", revision=3, job=job)
    assert book.progress(claim, 1, segment(0)) == "PAUSING"
    book.finish(claim, outcome="boundary")
    assert book.job(job)["state"] == "PAUSED"
    assert book.command(key, "pause", revision=3, job=job) == ack
    book.command(uid(), "resume", revision=5, job=job)
    claim = book.claim()
    assert claim and claim.completed == 1
    book.started(claim)
    book.command(uid(), "stop", revision=8, job=job)
    book.finish(claim, outcome="complete")
    assert book.job(job)["state"] == "STOPPED"
    retry = book.command(uid(), "retry", job=job, revision=10)
    assert book.job(retry["job_id"])["parent_id"] == job


@pytest.mark.parametrize("breakpoint", ["before", "after", "committed"])
def test_output_boundary(book: Catalog, breakpoint: str) -> None:
    book.command(uid(), "create", preset="quick")
    claim = book.claim()
    assert claim
    book.started(claim)
    for i in range(claim.total):
        book.progress(claim, i + 1, segment(i))
    body = result_bytes(claim.job, claim.total, sum(map(segment, range(claim.total))))
    write_new(output_path(book.root, claim.artifact, staging=True), body)
    if breakpoint == "after":
        with (
            patch("synapse.storage.catalog.transition", side_effect=RuntimeError),
            pytest.raises(RuntimeError),
        ):
            book.finish(claim, outcome="complete")
    elif breakpoint == "committed":
        book.finish(claim, outcome="complete")
    reopened = Catalog(book.root, LIMITS)
    reopened.initialize()
    reopened.recover()
    with reopened.read() as db:
        assert current(db) is None and not db.execute("SELECT 1 FROM holds").fetchone()
    row = reopened.job(claim.job)
    if breakpoint == "committed":
        assert row["state"] == "COMPLETED" and row["artifact"]["bytes"] == len(body)
        path = output_path(book.root, claim.artifact)
        path.write_bytes(b"bad")
        assert reopened.audit_outputs() == 1
        assert reopened.job(claim.job)["artifact"]["mean_error_mm"] is None
        assert path.read_bytes() == b"bad"
    else:
        assert row["state"] == "INTERRUPTED" and row["artifact"] is None
        assert reopened.orphan_count() == 1


def test_migration_rollback_and_reopen(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(Reservations, "_free", lambda _: 300_000_000_000)
    book = Catalog(tmp_path, LIMITS)
    token, _ = book.budget.reserve(Request("temporary", 128))
    with pytest.raises(Fault, match="migration_requires_idle"):
        book.initialize()
    book.budget.release(token)
    with (
        patch.object(schema, "verify", side_effect=[None, RuntimeError]),
        pytest.raises(RuntimeError),
    ):
        book.initialize()
    with sqlite3.connect(book.path) as db:
        assert not db.execute("SELECT name FROM sqlite_master WHERE name='jobs'").fetchone()
        assert db.execute("PRAGMA user_version").fetchone()[0] == 0
    book.initialize()
    assert book.snapshot()["total"] == 0
    with book.write() as db:
        db.execute("PRAGMA user_version=999")
    with pytest.raises(Fault, match="unsupported_schema"):
        book.initialize()


def test_ordered_events_and_settings(book: Catalog) -> None:
    start = book.snapshot()
    key = uid()
    ack = book.command(key, "settings", revision=1, changes={"sample_seconds": 1})
    assert book.command(key, "settings", revision=1, changes={"sample_seconds": 1}) == ack
    book.command(uid(), "create", preset="quick")
    page = book.events(start["event_cursor"], limit=1)
    event = page["items"][0]
    assert event["previous_cursor"] == start["event_cursor"] and page["has_more"]
    assert book.events(event["cursor"])["items"][0]["cursor"] == book.snapshot()["event_cursor"]
    with pytest.raises(Fault, match="invalid_settings"):
        book.command(uid(), "settings", revision=2, changes={"temperature_alert_c": 99})
    assert book.snapshot()["settings"]["revision"] == 2
