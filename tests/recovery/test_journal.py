from pathlib import Path
from unittest.mock import Mock, patch

import pytest

from synapse.storage.checkpoints import Journal


def test_recover_prior_after_partial_disk_stale_and_corrupt(tmp_path: Path):
    check = Mock()
    store = Journal(tmp_path, check, create=True)
    try:
        first = store.save("latest", b"first", also=("best",))
        with (
            patch("synapse.storage.checkpoints.write_new", side_effect=OSError("full disk")),
            pytest.raises(OSError),
        ):
            store.save("latest", b"next", expected=first)
        with pytest.raises(ValueError, match="stale"):
            store.save("latest", b"stale")
        assert store.get("latest") == b"first"
        second = store.save("latest", b"new", expected=first)
        current = tmp_path / (second + ".bin")
        current.write_bytes(b"bad")
        with pytest.raises(ValueError, match="digest"):
            store.get("latest")
        current.write_bytes(b"x")
        with pytest.raises(ValueError, match="size"):
            store.get("latest")
        assert store.get("latest", prior=first) == store.get("best") == b"first"
        check.side_effect = PermissionError()
        with pytest.raises(PermissionError):
            store.get("best")
    finally:
        store.db.close()
