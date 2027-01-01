"""Exercise ownership, publication races and replay from a durable item boundary."""

from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

import pytest

from synapse.acquisition import registry, scheduler
from synapse.acquisition.inspection import inspect_selection, location, transfer
from synapse.acquisition.intake import Intake
from synapse.acquisition.rights.ledger import append, freeze, register
from synapse.acquisition.rights.policy import Review
from synapse.acquisition.selection import scan, scope_of
from synapse.core.jobs.domain import Fault, uid
from synapse.core.jobs.supervisor import Supervisor
from synapse.core.resources import Reservations
from synapse.storage.catalog import Catalog
from synapse.storage.files import gate
from synapse.storage.recovery import backup, restore_check
from tests.intake_samples import demo


def submit(book: Catalog, count: int = 1) -> tuple[str, str]:
    source_dir = book.root / "demos/inbox"
    source_dir.mkdir(parents=True, exist_ok=True)
    for i in range(count):
        (source_dir / f"sample{i}.dem").write_bytes(demo())
    ids = [entry.identity for entry in scan(book.root)[0]]
    with book.write() as db:
        scope = scope_of(ids)
        source = register(db, "simulated", "simulator", scope, len(ids), "until_review")
        append(db, source, 1, Review("intake", "allow", "original", uid()))
        grant = freeze(db, source, scope, "intake")
        batch = scheduler.enqueue(db, grant, inspect_selection(book.root, ids), uid())
    return source, batch


def run(book: Catalog, job: scheduler.Attempt) -> None:
    transfer(
        book.root,
        job.candidate,
        job.attempt,
        job.existing,
        lambda count: scheduler.progress(book, job, count),
    )


def test_interrupt_retry_stale_worker_and_snapshot(book: Catalog) -> None:
    _, batch = submit(book)
    assert book.snapshot()["active_imports"] == 1
    claim = scheduler.claim(book)
    assert claim
    assert book.snapshot()["active_imports"] == 1
    partial = location(book.root, claim.attempt, create=True)
    partial.write_bytes(b"partial")
    scheduler.progress(book, claim, 7)
    with gate(book.root, "worker"), pytest.raises(Fault, match="worker_busy"):
        scheduler.recover(book)
    with pytest.raises(Fault, match="idle"):
        backup(book)
    scheduler.recover(book)
    assert book.snapshot()["active_imports"] == 0
    assert book.snapshot()["registered_demos"] == 0
    with book.write() as db:
        row = registry.detail(db, "imports", batch)["items"][0]
        assert row["state"] == "interrupted" and row["progress"] == 7
        assert not db.execute("SELECT 1 FROM holds").fetchone()
        scheduler.control(db, row["id"], "retry", row["revision"])
    resumed = scheduler.claim(book)
    assert resumed and resumed.generation == claim.generation + 1
    assert resumed.attempt != claim.attempt and resumed.item == claim.item
    with pytest.raises(Fault, match="stale_attempt"):
        scheduler.finish(book, claim, None)
    run(book, resumed)
    scheduler.finish(book, resumed, None)
    assert partial.read_bytes() == b"partial"
    label = restore_check(book, backup(book))
    restored = Catalog(book.root / ".runtime/console/restores" / label, book.profile)
    restored_detail = registry.page(restored, "demos", 10, 0)["items"][0]
    assert restored_detail["status"] == "restricted" and not restored_detail["sha256"]
    with restored.read() as db:
        assert db.execute("SELECT availability FROM demos").fetchone()[0] == "recheck"
    assert not (restored.root / "demos").exists()


@pytest.mark.parametrize("when", ["before_claim", "during_copy", "after_verify"])
def test_withdrawal_prevents_admission_at_each_boundary(book: Catalog, when: str) -> None:
    source, batch = submit(book)

    def withdraw() -> None:
        with book.write() as db:
            append(db, source, 2, Review("intake", "withdraw", "rescinded", uid()))

    if when == "before_claim":
        withdraw()
        assert not scheduler.claim(book)
    else:
        attempt = scheduler.claim(book)
        assert attempt
        if when == "during_copy":
            withdraw()
            with pytest.raises(Fault, match="permission_withdrawn"):
                scheduler.progress(book, attempt, 1)
        else:
            run(book, attempt)
            withdraw()
        scheduler.finish(book, attempt, None)
    with book.read() as db:
        entry = registry.detail(db, "imports", batch)["items"][0]
        assert entry["state"] == "failed" and entry["reason"] == "permission_withdrawn"
        assert entry["actions"] == []
        for name in ("demos", "demo_sources", "holds", "intake_slot"):
            assert not db.execute(f"SELECT 1 FROM {name}").fetchone()


def test_pressure_cancellation_racing_claim_and_reuse(book: Catalog) -> None:
    _, batch = submit(book, 3)
    intake = Intake(Supervisor(book))
    with patch.object(Reservations, "_free", return_value=book.profile.reserve):
        assert scheduler.claim(book) is None
    with book.read() as db:
        rows = registry.detail(db, "imports", batch)["items"]
        assert rows[0]["reason"] == "storage_pressure"
    key = uid()
    args = (key, rows[1]["id"], rows[1]["revision"], "cancel")
    assert intake.control(*args) == intake.control(*args)
    with ThreadPoolExecutor(max_workers=3) as pool:
        claims = list(pool.map(lambda _: scheduler.claim(book), range(3)))
    assert claims.count(None) == 2
    first = next(c for c in claims if c)
    queued = book.command(uid(), "create", preset="quick")["job_id"]
    assert not book.claim() and book.job(queued)["blocked"] == "cpu_busy"
    with book.read() as db:
        row = scheduler.row_for(db, first.item)
    intake.control(uid(), first.item, row["revision"], "cancel")
    with pytest.raises(Fault, match="cancelled"):
        scheduler.progress(book, first, 0)
    scheduler.finish(book, first, None)
    with book.read() as db:
        row = scheduler.row_for(db, first.item)
        assert row["state"] == "cancelled"
    intake.control(uid(), first.item, row["revision"], "retry")
    for i in range(2):
        attempt = scheduler.claim(book)
        assert attempt and (attempt.existing is not None) == bool(i)
        run(book, attempt)
        scheduler.finish(book, attempt, None)
    assert registry.page(book, "demos", 10, 0)["total"] == 1
    assert [p.stat().st_size for p in (book.root / "demos/vault").glob("*.dem")] == [len(demo())]
    diagnostic = book.claim()
    assert diagnostic and not scheduler.claim(book)
    book.finish(diagnostic, outcome="interrupted")


def test_changed_source_and_preview_constraints(book: Catalog) -> None:
    intake = Intake(Supervisor(book))
    root = book.root / "demos/inbox"
    root.mkdir(parents=True)
    path = root / "ok.dem"
    path.write_bytes(demo())
    listing = intake.picker.choices("owner")
    source = intake.register(
        "owner",
        uid(),
        listing["listing"],
        [listing["choices"][0]["handle"]],
        "simulated",
        "simulator",
        "until_review",
    )["id"]
    intake.review(uid(), source, 1, Review("intake", "allow", "original", uid()))
    with patch.object(
        intake.supervisor,
        "inspect",
        return_value=inspect_selection(book.root, [scan(book.root)[0][0].identity]),
    ):
        preview = intake.preview("owner", uid(), source, 2)
    with pytest.raises(Fault, match="preview_expired"):
        intake.start("other", uid(), source, 2, preview["id"])
    with (
        patch("synapse.acquisition.intake.monotonic", return_value=1e20),
        pytest.raises(Fault, match="preview_expired"),
    ):
        intake.start("owner", uid(), source, 2, preview["id"])
    path.write_bytes(demo(payload=b"changed"))
    with pytest.raises(Fault, match="source_changed"):
        intake.start("owner", uid(), source, 2, preview["id"])
    assert registry.page(book, "imports", 10, 0)["total"] == 0


def test_busy_and_cancelled_preview(book: Catalog) -> None:
    source, _ = submit(book)
    supervisor = Supervisor(book)
    with book.read() as db:
        record = db.execute("SELECT scope FROM sources WHERE id=?", (source,)).fetchone()
        grant = freeze(db, source, record[0], "intake")
    ids = [scan(book.root)[0][0].identity]
    with supervisor.dispatch, pytest.raises(Fault, match="worker_busy"):
        supervisor.inspect(ids, grant, lambda: False)
    with pytest.raises(Fault, match="cancelled"):
        supervisor.inspect(ids, grant, lambda: True)


def test_startup_verifies_authorized_bytes_only(book: Catalog) -> None:
    source, _ = submit(book)
    job = scheduler.claim(book)
    assert job
    run(book, job)
    scheduler.finish(book, job, None)
    path = location(book.root, job.attempt)
    actual = path.read_bytes()
    path.write_bytes(actual[:-1] + b"x")
    scheduler.recover(book)
    assert registry.page(book, "demos", 1, 0)["items"][0]["status"] == "damaged"
    with book.write() as db:
        append(db, source, 2, Review("intake", "withdraw", "rescinded", uid()))
    with patch("synapse.acquisition.audit.location", side_effect=AssertionError):
        scheduler.recover(book)
    assert registry.page(book, "demos", 1, 0)["items"][0]["status"] == "restricted"


def test_deferred_startup_waits_and_verifies(book: Catalog) -> None:
    from dataclasses import replace
    from threading import Event
    from time import monotonic, sleep

    from synapse.acquisition import audit

    submit(book)
    job = scheduler.claim(book)
    assert job
    run(book, job)
    scheduler.finish(book, job, None)
    ready = Event()
    with (
        patch.object(audit, "LIMITS", replace(audit.LIMITS, scan_seconds=-1)),
        Supervisor(
            book, dispatch_hold=lambda: None if ready.is_set() else "monitor_starting"
        ) as owner,
    ):
        assert len(owner.deferred) == 1
        with gate(book.root, "worker"):
            owner._resume_audit()
            assert len(owner.deferred) == 1
        assert registry.page(book, "demos", 1, 0)["items"][0]["status"] == "recheck"
        ready.set()
        deadline = monotonic() + 5
        while owner.deferred and monotonic() < deadline:
            sleep(0.02)
        assert not owner.deferred and not owner.fault
        assert registry.page(book, "demos", 1, 0)["items"][0]["status"] == "verified"


def test_deferred_audit_rechecks_rights_and_damage(book: Catalog) -> None:
    from synapse.acquisition import audit

    source, _ = submit(book)
    job = scheduler.claim(book)
    assert job
    run(book, job)
    scheduler.finish(book, job, None)
    with book.write() as db:
        demo_id = db.execute("SELECT id FROM demos").fetchone()[0]
        db.execute("UPDATE demos SET availability='recheck'")
    audit.resume(book, demo_id, lambda: True)
    assert registry.page(book, "demos", 1, 0)["items"][0]["status"] == "recheck"
    path = location(book.root, job.attempt)
    path.write_bytes(path.read_bytes()[:-1] + b"x")
    audit.resume(book, demo_id, lambda: False)
    assert registry.page(book, "demos", 1, 0)["items"][0]["status"] == "damaged"
    with book.write() as db:
        db.execute("UPDATE demos SET availability='recheck'")
        append(db, source, 2, Review("intake", "withdraw", "rescinded", uid()))
    with patch("synapse.acquisition.audit.location", side_effect=AssertionError):
        audit.resume(book, demo_id, lambda: False)
    assert registry.page(book, "demos", 1, 0)["items"][0]["status"] == "restricted"
