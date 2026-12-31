from pathlib import Path
from shutil import copyfile

import pytest

from synapse.agents.team import receipts
from synapse.api.teams import recorded
from synapse.datasets.artifacts import encode, inventory


def test_private_integrity_and_revocation(tmp_path, monkeypatch):
    assert recorded(tmp_path) is None
    run = tmp_path / "checkpoints/recorded-teams" / ("a" * 32)
    run.mkdir(parents=True)
    for name in receipts.FILES:
        dst = tmp_path / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        copyfile(Path(name), dst)
    monkeypatch.setattr(receipts, "Catalog", lambda root: root)
    monkeypatch.setattr(receipts, "access", lambda root: "ok")
    (run / "manifest.json").write_bytes(
        encode(dict(permission="ok", files=inventory(tmp_path, receipts.FILES)))
    )
    (run / "weights.json").write_bytes(b"{}")
    errors = dict.fromkeys(["velocity", "independent", "shared", "team", "delayed", "dropped"], 1.0)
    row = dict(windows=1, improved=0, rounds=1, mean=errors, round_delta=0.0)
    report = dict(
        train_windows=3,
        train_pairs=1,
        candidates=3,
        folds=[row] * 3,
        sides=[row] * 2,
        overall=dict(row, windows=2),
        pairs=row,
        specialist=row,
        frames=[],
        peak_bytes=1,
        forecast_seconds=0.1,
        seconds=1.0,
    )

    def write():
        (run / "report.json").write_bytes(encode(report))
        (run / "complete.json").write_bytes(encode(inventory(run, receipts.OUTPUTS)))

    assert recorded(tmp_path) is None
    write()
    assert recorded(tmp_path).overall.windows == 2
    (run / "weights.json").write_bytes(b"changed")
    with pytest.raises(ValueError, match="artifact"):
        recorded(tmp_path)
    (run / "weights.json").write_bytes(b"{}")
    assert recorded(tmp_path).train_pairs == 1
    report["frames"] = [[dict(actor="private")] * 4]
    write()
    with pytest.raises(ValueError):
        recorded(tmp_path)
    report["frames"] = []
    report["candidates"] = 1
    write()
    with pytest.raises(ValueError, match="support"):
        recorded(tmp_path)
    monkeypatch.setattr(receipts, "access", lambda root: "changed")
    with pytest.raises(ValueError, match="review"):
        recorded(tmp_path)
