"""Measure only prediction, with cached float64 arrays on both paths."""

from collections.abc import Callable
from dataclasses import dataclass
from time import perf_counter_ns
from typing import Any

from synapse.agents.team.recorded import Matrix, Model, np, predict
from synapse.evaluation.inference import REPEATS, SEED, TOLERANCE, WARMUP


@dataclass(frozen=True)
class Linear:
    mean: Matrix
    scale: Matrix
    weights: Matrix
    bias: Matrix

    @classmethod
    def prepare(cls, model: Model, width: int) -> "Linear":
        params = []
        for name, shape in (
            ("mean", (width,)),
            ("scale", (width,)),
            ("weights", (width, 2)),
            ("bias", (2,)),
        ):
            a = np.array(model[name], dtype=np.float64)
            if a.shape != shape or not np.isfinite(a).all():
                raise ValueError("invalid predictor")
            a.setflags(write=False)
            params.append(a)
        if (params[1] <= 0).any():
            raise ValueError("invalid scale")
        return cls(*params)

    def reference(self, x: Matrix) -> Matrix:
        return ((x - self.mean) / self.scale) @ self.weights + self.bias

    def fold(self) -> Callable[[Matrix], Matrix]:
        w = self.weights / self.scale[:, None]
        b = self.bias - self.mean @ w
        if not np.isfinite(w).all() or not np.isfinite(b).all():
            raise ValueError("nonfinite coefficients")

        def apply(x: Matrix) -> Matrix:
            return x @ w + b

        return apply


def difference(a: Matrix, b: Matrix) -> float:
    if a.shape != b.shape or not a.size:
        raise ValueError("output shape")
    error = float(np.max(np.abs(a - b)))
    if not np.isfinite(error) or error > TOLERANCE:
        raise ValueError("prediction mismatch")
    return error


def verify(
    x: Matrix,
    model: Model,
    linear: Linear,
    folded: Callable[[Matrix], Matrix],
    truth: Matrix,
    expected: float,
) -> float:
    original = predict(model, x)
    difference(original, linear.reference(x))
    error = difference(original, folded(x))
    mean = float(np.linalg.norm(original - truth, axis=1).mean())
    if not np.isfinite(mean) or not np.isfinite(expected) or abs(mean - expected) > TOLERANCE:
        raise ValueError("reference drift")
    return error


def measure(
    x: Matrix, linear: Linear, folded: Callable[[Matrix], Matrix], batch: int
) -> tuple[dict[str, Any], list[list[int]]]:
    if len(x) < batch or batch < 1:
        raise ValueError("insufficient batch support")
    starts = np.random.default_rng(SEED).integers(0, len(x) - batch + 1, size=WARMUP + REPEATS)
    funcs = (linear.reference, folded)
    times: list[list[int]] = [[], []]
    error = 0.0
    for i, start in enumerate(starts):
        block = x[start : start + batch]
        outputs = [None, None]
        for j in (i % 2, 1 - i % 2):
            func = funcs[j]
            t = perf_counter_ns()
            value = func(block)
            elapsed = perf_counter_ns() - t
            outputs[j] = value
            if i >= WARMUP:
                if elapsed <= 0:
                    raise ValueError("timer resolution")
                times[j].append(elapsed)
        error = max(error, difference(*outputs))
    med, tail = np.quantile(times, [0.5, 0.95], axis=1) / 1000
    return dict(
        batch=batch,
        reference_us=float(med[0]),
        folded_us=float(med[1]),
        reference_p95_us=float(tail[0]),
        folded_p95_us=float(tail[1]),
        max_error=error,
    ), times
