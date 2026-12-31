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


def test_half_interval_sensitivity():
    anchors = [(i, i) for i in range(8)]
    clock = calibrate(anchors[::2], anchors[1::2])
    pts = [i * 125000 for i in range(1, 33)]
    for age in (-1, 0, 62500, 62501):
        labels = [Label(t - age, i % 2) for i, t in enumerate(pts)]
        rows = align(clock, pts, labels, allowed=True)
        if 0 <= age <= 62500:
            assert [r.label for r in rows] == [i % 2 for i in range(32)]
        else:
            assert all(r.label is None and r.reason == "stale" for r in rows)
