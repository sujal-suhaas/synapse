"""Recovery tests with independent database and artifact copies."""

from pathlib import Path
from time import monotonic, sleep

import pytest

from synapse.core.jobs.domain import Fault, uid
from synapse.core.jobs.supervisor import Supervisor
from synapse.core.resources import Profile, Refused, Reservations
from synapse.storage.catalog import Catalog
from synapse.storage.files import output_path
from synapse.storage.recovery import backup, restore_check

LIMITS = Profile.load(Path("configs/hardware/laptop.json"))


def test_restore_rehearsal_and_corruption(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(Reservations, "_free", lambda _: 300_000_000_000)
    book = Catalog(tmp_path, LIMITS)
    with Supervisor(book, interval=0.005):
        job = book.command(uid(), "create", preset="quick")["job_id"]
        start = monotonic()
        while book.job(job)["state"] != "COMPLETED":
            assert monotonic() - start < 15
            sleep(0.03)
        with pytest.raises(Fault, match="owner_busy"):
            backup(book)
    original = book.snapshot()
    artifact = original["jobs"][0]["artifact"]
    source = backup(book)
    duplicate = restore_check(book, source)
    home = tmp_path / ".runtime/console"
    recovered = Catalog(home / "restores" / duplicate, LIMITS)
    assert recovered.job(job)["artifact"] == artifact
    with pytest.raises(Fault, match="cursor_expired"):
        recovered.events(original["event_cursor"])
    assert book.snapshot() == original
    (home / "backups" / source / (artifact["id"] + ".json")).write_bytes(b"broken")
    with pytest.raises(Fault, match="backup_mismatch"):
        restore_check(book, source)
    assert book.audit_outputs() == 0
    output_path(tmp_path, artifact["id"]).unlink()
    assert book.audit_outputs() == 1
    assert book.job(job)["artifact"]["status"] == "missing"
    assert recovered.audit_outputs() == 0


def test_pressure_and_unknown_source(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(Reservations, "_free", lambda _: 300_000_000_000)
    book = Catalog(tmp_path, LIMITS)
    book.initialize()
    with pytest.raises(Fault, match="invalid_id"):
        restore_check(book, "../other")
    monkeypatch.setattr(Reservations, "_free", lambda _: 74_000_000_000)
    with pytest.raises(Refused):
        backup(book)
    with pytest.raises(Fault, match="storage_pressure"):
        book.command(uid(), "create", preset="quick")
    assert book.snapshot()["total"] == 0
