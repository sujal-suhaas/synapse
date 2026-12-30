from itertools import chain
from math import nan

import pytest

from synapse.datasets.windows.index import STEP, Frame, Key, anchors, targets, windows
from synapse.features.motion import CHANNELS, Moments, State, encode


def point(us=0, x=0.0):
    return State(us, x, 0.0, 0.0, 179.0, 0.0, None, None)


def rows(n=60):
    return [
        Frame(1, i * STEP, encode(point(i * STEP - 15625, i - 0.25), point(i * STEP, float(i))))
        for i in range(n)
    ]


def fit(data):
    stats = Moments()
    for row in data:
        stats.add("train", row.features)
    return stats.finish()


def test_backward_velocity_masks_and_angle_wrap():
    a = point()
    b = point(15625, 1.0)
    x = encode(a, b)
    assert len(x) == len(CHANNELS) == 16
    assert x[3:9] == (64, 0, 64, 1, 0, 1)
    assert x[12:] == (0, 0, 0, 0)
    y = encode(b, point(31250, 1)._replace(yaw=-179, duck=0.75, airborne=False))
    assert y[3:9] == (0, 0, 0, 0, 0, 0)
    assert y[12:] == (1, 1, 1, 1)
    assert abs(x[9] - y[9]) < 0.04 and x[10] == pytest.approx(y[10])
    for invalid in [
        a,
        b._replace(us=31251),
        b._replace(x=nan),
        b._replace(pitch=91),
        b._replace(duck=2),
    ]:
        with pytest.raises(ValueError):
            encode(a, invalid)
    with pytest.raises(TypeError):
        State(**b._asdict(), outcome=1)


def test_train_only_scale_and_heldout_extrema():
    stats = Moments()
    with pytest.raises(ValueError):
        stats.finish()
    data = rows()
    for r in data:
        stats.add("train", r.features)
    scale = stats.finish()
    assert scale.count == 60 and scale.mean[0] == pytest.approx(29.5)
    assert scale.scale[1] == 1 and scale.constant[1]
    for p in ["validation", "test"]:
        with pytest.raises(ValueError):
            stats.add(p, (1e30,) * 16)
    assert stats.finish() == scale
    with pytest.raises(ValueError, match="schema"):
        scale.apply(data[0].features + (1.0,))


def test_anchor_label_separation_and_future_mutation():
    data = rows(40)
    scale = fit(data[:32])
    key = Key(1, 31 * STEP)
    assert list(anchors(data[:32])) == [key]
    assert not list(targets(data[:39]))
    (label,) = targets(data)
    assert label.key == key and (label.dx, label.dy) == (8, 0)
    assert data[-1].us - label.key.us == 500000
    changed = data[:32] + [r._replace(features=(999.0, *r.features[1:])) for r in data[32:]]
    assert next(windows(changed, scale)) == next(windows(data, scale))
    assert next(targets(changed)) != label
    assert list(anchors(data)) == list(anchors(changed))


def test_streaming_keys_chunk_edges_life_and_staleness():
    data = rows(89)
    scale = fit(data)
    expected = list(windows(data, scale))
    for chunk in [1, 7, 31, 32, 33, 40, 80]:
        stream = chain.from_iterable(data[i : i + chunk] for i in range(0, len(data), chunk))
        assert list(windows(stream, scale)) == expected
    assert not list(targets(data[:31] + data[32:63]))
    assert not list(anchors(data[:31] + [row._replace(segment=2) for row in data[31:62]]))
    with pytest.raises(ValueError):
        list(anchors([data[0], data[0]]))
    with pytest.raises(ValueError):
        list(anchors(data[::-1]))
