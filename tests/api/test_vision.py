import pytest

from synapse.api.vision import count, latest_vision
from synapse.core.jobs.domain import Fault


def test_bad_record(tmp_path):
    assert latest_vision(tmp_path) is None
    folder = tmp_path / "storage" / "simulation" / "vision" / ("0" * 32)
    folder.mkdir(parents=True)
    (folder / "complete.json").write_bytes(b"{}")
    with pytest.raises(Fault):
        latest_vision(tmp_path)


def test_counts():
    assert count(dict(support=128, matrix=[[60, 4], [3, 61]], correct=121)) == 121
    with pytest.raises(ValueError):
        count(dict(support=128, matrix=[[60, 3], [4, 61]], correct=121))
