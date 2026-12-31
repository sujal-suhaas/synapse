import pytest

from synapse.vision.alignment import Label, align, calibrate, partitions
from synapse.vision.capture import Scope


def test_disjoint_anchors():
    a = [(i * 100000, i * 100020 + 500) for i in range(10)]
    fit = calibrate(a[::2], a[1::2])
    assert fit.p95 < 1e-5 and fit.slope == pytest.approx(1.0002)
    for audit in (a[::2], a[1::2][::-1], [(x, y + 70000) for x, y in a[1::2]]):
        with pytest.raises(ValueError):
            calibrate(a[::2], audit)


def test_causal_masks_and_cold_build():
    a = [(i, i) for i in range(8)]
    clock = calibrate(a[::2], a[1::2])
    ts = [0, 125000, 125000, 375000, 500000, 625000, 750000, 875000]
    labels = [
        Label(0, 0),
        Label(125001, 1),
        Label(375000, 0),
        Label(500000, 1, "spectator"),
        Label(625000, 1, overlay=True),
        Label(750000, None),
        Label(875000, 1),
    ]
    rows = align(clock, ts, labels, allowed=True)
    assert [r.reason for r in rows] == [
        None,
        "stale",
        "duplicate",
        "gap",
        "privileged",
        "privileged",
        "uncertain",
        None,
    ]
    assert rows == align(calibrate(a[::2], a[1::2]), ts, labels, allowed=True)
    assert all(r.label is None for r in rows[1:-1])
    with pytest.raises(PermissionError):
        align(clock, ts, labels, allowed=False)
    with pytest.raises(ValueError):
        align(clock, [100, 50], labels, allowed=True)


def test_families():
    entries = [(Scope(k, k, "fixture"), k) for k in ("train", "validation", "test")]
    assert partitions(entries)["test"] == "test"
    with pytest.raises(ValueError):
        partitions(entries + [(Scope("variant", "train", "fixture"), "test")])
