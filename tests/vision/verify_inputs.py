"""Tensor-only negative checks for the isolated CPU profile."""

from pathlib import Path

from synapse.models.fusion import inputs
from synapse.monitoring.qualification import Unavailable, load_torch, select_device
from synapse.vision.fixture import build


def reject(f):
    try:
        f()
    except (ValueError, Unavailable):
        return
    raise AssertionError("expected rejection")


if __name__ == "__main__":
    t = load_torch()
    reject(lambda: select_device(t, "cuda", Path.cwd()))
    assert select_device(t, "cpu", Path.cwd()).target == "cpu"
    group = build()["test"]
    x = t.randn(len(group), 4)
    for mode in ("structured", "time", "missing"):
        assert t.equal(inputs(t, group, x, mode), inputs(t, group, x * 4, mode))
    skipped = inputs(t, group, x, "skip")
    assert t.equal(skipped[1::2], skipped[::2])
    assert t.equal(skipped[::2], inputs(t, group, x, "visual")[::2])
    reject(lambda: inputs(t, group[1:], x[1:], "skip"))
    reject(lambda: inputs(t, group, x[:-1], "visual"))
    reject(lambda: inputs(t, group, x * float("nan"), "fusion"))
    print("CPU fallback, causal skip, missing views, bad support and nonfinite features checked")
