"""Exercise migrations from a real predecessor, including an isolated v1 restore."""

from pathlib import Path
from unittest.mock import patch

import pytest

from synapse.core.jobs.domain import Fault, uid
from synapse.core.resources import Profile, Reservations
from synapse.storage import schema
from synapse.storage.catalog import Catalog
from synapse.storage.recovery import backup, restore_check


@pytest.fixture(params=[1, 2])
def previous(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, request: pytest.FixtureRequest
) -> Catalog:
    monkeypatch.setattr(Reservations, "_free", lambda _: 300_000_000_000)
    book = Catalog(tmp_path, Profile.load(Path("configs/hardware/laptop.json")))
    with patch.object(schema, "VERSION", request.param):
        book.initialize()
        book.command(uid(), "create", preset="quick")
    return book


def test_upgrade_preserves_history_and_legacy_restore(previous: Catalog) -> None:
    with previous.read() as db:
        version = db.execute("PRAGMA user_version").fetchone()[0]
    with patch.object(schema, "VERSION", version):
        label = backup(previous)
    origin = previous.root / ".runtime/console/backups" / label / "catalog.sqlite3"
    original = origin.read_bytes()
    before = previous.snapshot()
    previous.initialize()
    assert previous.snapshot() == before
    with previous.read() as db:
        assert db.execute("PRAGMA user_version").fetchone()[0] == schema.VERSION
        assert db.execute("SELECT count(*) FROM sources").fetchone()[0] == 0
    assert len(list((previous.root / ".runtime/console/backups").glob("*/catalog.json"))) == 2
    restored = restore_check(previous, label)
    copy = Catalog(previous.root / ".runtime/console/restores" / restored, previous.profile)
    assert not (copy.root / ".runtime/console/backups").exists()
    assert origin.read_bytes() == original
    assert copy.snapshot()["total"] == 1
    with copy.read() as db:
        assert db.execute("PRAGMA user_version").fetchone()[0] == schema.VERSION


def test_deep_restore_failure_preserves_live_and_backup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(Reservations, "_free", lambda _: 300_000_000_000)
    # A redundant backup beneath the restore would put the SQLite journal past 260.
    root = tmp_path / ("r" * max(1, 124 - len(str(tmp_path))))
    root.mkdir()
    book = Catalog(root, Profile.load(Path("configs/hardware/laptop.json")))
    with patch.object(schema, "VERSION", 2):
        book.initialize()
        book.command(uid(), "create", preset="quick")
        label = backup(book)
    book.initialize()
    home = root / ".runtime/console"
    source = home / "backups" / label / "catalog.sqlite3"
    before = source.read_bytes(), book.snapshot()
    with patch.object(schema, "verify", side_effect=RuntimeError), pytest.raises(RuntimeError):
        restore_check(book, label)
    assert not list((home / "restores").glob("*/verified.json"))
    assert (source.read_bytes(), book.snapshot()) == before
    restored = restore_check(book, label)
    assert (home / "restores" / restored / "verified.json").is_file()
    assert (source.read_bytes(), book.snapshot()) == before


def test_upgrade_fault_rolls_back_and_rejects_drift(previous: Catalog) -> None:
    with previous.read() as db:
        version = db.execute("PRAGMA user_version").fetchone()[0]
    with (
        patch.object(schema, "verify", side_effect=[None, RuntimeError]),
        pytest.raises(RuntimeError),
    ):
        previous.initialize()
    with previous.write() as db:
        assert db.execute("PRAGMA user_version").fetchone()[0] == version
        assert db.execute("SELECT count(*) FROM jobs").fetchone()[0] == 1
        assert bool(db.execute("SELECT 1 FROM sqlite_master WHERE name='sources'").fetchone()) == (
            version == 2
        )
        assert not db.execute("SELECT 1 FROM sqlite_master WHERE name='imports'").fetchone()
        db.execute("UPDATE migrations SET digest='wrong' WHERE version=1")
    with pytest.raises(Fault, match="schema_mismatch"):
        previous.initialize()
