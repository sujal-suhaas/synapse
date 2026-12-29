from pathlib import Path

import pytest

from synapse.core.resources import Profile, Reservations
from synapse.storage.catalog import Catalog


@pytest.fixture
def book(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Catalog:
    monkeypatch.setattr(Reservations, "_free", lambda _: 300_000_000_000)
    store = Catalog(tmp_path, Profile.load(Path("configs/hardware/laptop.json")))
    store.initialize()
    return store
