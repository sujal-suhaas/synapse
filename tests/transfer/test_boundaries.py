from dataclasses import replace
from pathlib import Path
from shutil import copyfile

import pytest

from synapse.api.transfer import transfer_report
from synapse.core.jobs.domain import Fault
from synapse.datasets.artifacts import checksum, encode, inventory
from synapse.evaluation.transfer import (
    CONFIG,
    DEMO,
    MODELS,
    RELAY,
    VIDEO,
    protocol,
    require,
    store,
    validate_groups,
    validate_recording,
)


def test_contract():
    protocol(Path.cwd())
    for rate in (4, 8):
        require(DEMO, "displacement", rate, 500)
    for item in (VIDEO, replace(DEMO, authorized=False), replace(DEMO, available=False)):
        with pytest.raises(PermissionError):
            require(item, "displacement", 4, 500)
    for item in (
        RELAY,
        replace(VIDEO, available=True, authorized=True),
        replace(DEMO, clock_hz=63),
        replace(DEMO, fields=DEMO.fields - {"tick"}),
        replace(DEMO, perspective="player"),
        replace(DEMO, frame="mirage-y-down"),
        replace(DEMO, unit="pixels"),
    ):
        with pytest.raises(ValueError):
            require(item, "displacement", 8, 500)
    for task, rate, horizon in (
        ("action", 8, 500),
        ("displacement", 16, 500),
        ("displacement", 4, 250),
    ):
        with pytest.raises(ValueError):
            require(DEMO, task, rate, horizon)


def test_invalid_metadata():
    quality = dict(profile="mirage-64-v1", error_us=0, rate=64)
    validate_recording(quality)
    for change in (dict(rate=32), dict(profile="relay"), dict(error_us=10), dict(rate=None)):
        with pytest.raises(ValueError):
            validate_recording(quality | change)
    sources = [dict(group=i, match=i, sha256=i) for i in range(5)]
    groups = [dict(group=i, members=[dict(group=i, match=i, digest=i)]) for i in range(5)]
    validate_groups(groups, sources)
    with pytest.raises(ValueError, match="overlap"):
        validate_groups(groups, sources[:-1] + sources[:1])
    with pytest.raises(ValueError, match="changed"):
        validate_groups(groups[::-1], sources)


def test_review_recovery_and_redaction(tmp_path, monkeypatch):
    assert transfer_report(tmp_path) is None
    for name in store.FILES:
        f = tmp_path / name
        f.parent.mkdir(parents=True, exist_ok=True)
        copyfile(Path(name), f)
    run = tmp_path / "checkpoints/transfer" / ("f" * 32)
    run.mkdir(parents=True)
    seal = tmp_path / "complete.json"
    seal.write_bytes(b"approved")
    monkeypatch.setattr(store, "parent", lambda root: root)
    manifest = dict(files=inventory(tmp_path, store.FILES), parent=checksum(seal))
    (run / "manifest.json").write_bytes(encode(manifest))
    assert transfer_report(tmp_path) is None
    scores = [
        dict(model=k, reference=1.0, probe=2.0, round_gap=1.0, worse=2, interval=[1.0, 1.0])
        for k in MODELS
    ]
    report = dict(
        eligible=5,
        candidates=4,
        overall=dict(rounds=2, windows=3, scores=scores),
        pairs=dict(rounds=0, windows=0, scores=[]),
        seconds=1.0,
        reference_seconds=0.1,
        probe_seconds=0.2,
        peak_bytes=1,
    )

    def save(value):
        (run / "report.json").write_bytes(encode(value))
        (run / "complete.json").write_bytes(encode(inventory(run, store.OUTPUTS)))

    save(report)
    assert transfer_report(tmp_path).overall.windows == 3
    for changed in (
        dict(filename="private"),
        dict(candidates=1),
        dict(overall=dict(rounds=1, windows=1, scores=scores)),
    ):
        save(report | changed)
        with pytest.raises(Fault):
            transfer_report(tmp_path)
    save(report)
    for path in (seal, run / "report.json", tmp_path / CONFIG):
        data = path.read_bytes()
        path.write_bytes(b"changed")
        with pytest.raises(Fault):
            transfer_report(tmp_path)
        path.write_bytes(data)
        assert transfer_report(tmp_path).pairs.scores == []
    (tmp_path / CONFIG).write_bytes(b"{}")
    with pytest.raises(ValueError):
        protocol(tmp_path)
