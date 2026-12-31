import sqlite3
from concurrent.futures import ThreadPoolExecutor

import pytest

from synapse.selfplay.population import digest
from synapse.selfplay.records import decide, history, publish, read


def fixture(root, reasons):
    record = {"reasons": reasons, "pins": {}}
    for name in ("G0", "G1", "G2", "games", "manifest"):
        data = {"name": name}
        record["pins"][name] = digest(data)
        publish(root / f"{name}.json", data)
    publish(root / "report.json", record)
    return digest(record)


def test_pins_and_retention(tmp_path):
    binding = fixture(tmp_path, ["retention"])
    assert decide(tmp_path, binding) == "retain"
    with pytest.raises(ValueError):
        decide(tmp_path, binding, rollback=True)
    with pytest.raises(ValueError):
        publish(tmp_path / "G1.json", {})
    assert read(tmp_path / "G1.json") == {"name": "G1"}
    with pytest.raises(ValueError):
        publish(tmp_path / "big.json", {"bad": "a" * 4000000})
    assert not (tmp_path / "big.json").exists()


def test_race_and_crash(tmp_path):
    binding = fixture(tmp_path, [])

    def attempt(_):
        try:
            return decide(tmp_path, binding)
        except ValueError:
            return "stale"

    with ThreadPoolExecutor(2) as pool:
        assert sorted(pool.map(attempt, range(2))) == ["promote", "stale"]
    with pytest.raises(ValueError):
        decide(tmp_path, "stale", rollback=True)
    db = sqlite3.connect(tmp_path / "champion.sqlite3")
    db.execute("DELETE FROM events")
    db.close()
    assert history(tmp_path, binding) == ["promote"]
    assert decide(tmp_path, binding, rollback=True) == "rollback"
    assert history(tmp_path, binding) == ["promote", "rollback"]
    assert decide(tmp_path, binding, resume=True) == "rollback"
    with pytest.raises(ValueError):
        decide(tmp_path, binding, rollback=True)
