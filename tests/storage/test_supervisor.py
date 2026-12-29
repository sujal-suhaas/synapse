"""Exercise real spawned processes, restart and independent coordinator ownership."""

from pathlib import Path
from time import monotonic, sleep

import pytest

from synapse.core.jobs.domain import Fault, Object, uid
from synapse.core.jobs.supervisor import Supervisor
from synapse.core.resources import Profile, Reservations
from synapse.storage.catalog import Catalog

LIMITS = Profile.load(Path("configs/hardware/laptop.json"))


def until(book: Catalog, job: str, state: str, minimum: int = 0) -> Object:
    start = monotonic()
    while monotonic() - start < 15:
        data = book.job(job)
        if data["state"] == state and data["progress"]["completed"] >= minimum:
            return data
        sleep(0.03)
    pytest.fail(f"Expected {state}, last read {book.job(job)['state']}")


@pytest.fixture
def store(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Catalog:
    monkeypatch.setattr(Reservations, "_free", lambda _: 300_000_000_000)
    return Catalog(tmp_path, LIMITS)


def test_slot_survives_coordinator_shutdown(store: Catalog) -> None:
    with Supervisor(store, interval=0.05):
        with pytest.raises(Fault, match="owner_busy"), Supervisor(store):
            pytest.fail("another owner started")
        job = store.command(uid(), "create", preset="quick")["job_id"]
        until(store, job, "RUNNING", 1)
    with Supervisor(store, interval=0.015) as owner:
        ctx = until(store, job, "INTERRUPTED", 1)
        store.command(uid(), "resume", revision=ctx["revision"], job=job)
        output = until(store, job, "COMPLETED")
        assert output["generation"] == 2
        assert output["artifact"]["mean_error_mm"] > 0
        assert owner.fault is None
        assert store.audit_outputs() == 0


def test_pressure_pauses_a_running_worker_and_requires_explicit_resume(store: Catalog) -> None:
    from threading import Event

    hot = Event()
    with Supervisor(
        store, interval=0.04, dispatch_hold=lambda: "thermal_throttle" if hot.is_set() else None
    ) as owner:
        job = store.command(uid(), "create", preset="quick")["job_id"]
        until(store, job, "RUNNING", 1)
        hot.set()
        paused = until(store, job, "PAUSED", 1)
        assert paused["fault"] == "thermal_throttle"
        assert paused["progress"]["completed"] < paused["progress"]["total"]
        with store.read() as db:
            assert not db.execute("SELECT 1 FROM holds").fetchone()
        hot.clear()
        assert store.job(job)["allowed_actions"] == ["resume", "stop"]
        store.command(uid(), "resume", job=job, revision=paused["revision"])
        result = until(store, job, "COMPLETED")
        assert result["generation"] == 2 and result["artifact"]["status"] == "ready"
        assert owner.fault is None


def test_killed_worker_and_paused_job(store: Catalog) -> None:
    with Supervisor(store, interval=0.04) as owner:
        first = store.command(uid(), "create", preset="quick")["job_id"]
        until(store, first, "RUNNING", 1)
        process = owner.active
        assert process is not None and process.name == "synapse-diagnostic"
        process.terminate()
        until(store, first, "INTERRUPTED")
        second = store.command(uid(), "create", preset="quick")["job_id"]
        active = until(store, second, "RUNNING", 1)
        store.command(uid(), "pause", job=second, revision=active["revision"])
        paused = until(store, second, "PAUSED", 1)
        assert owner.fault is None
    with Supervisor(store, interval=0.02):
        assert store.job(second)["state"] == "PAUSED"
        store.command(uid(), "resume", job=second, revision=paused["revision"])
        run = until(store, second, "RUNNING")
        store.command(uid(), "stop", job=second, revision=run["revision"])
        until(store, second, "STOPPED")
        with store.read() as db:
            assert not db.execute("SELECT 1 FROM holds").fetchone()
