"""Float64 tall-skinny QR and paired endpoint scores on one complete group."""

from collections.abc import Callable
from time import perf_counter
from typing import Any

from .cohort import Array, Match, np
from .metrics import Estimate, measure

NAMES = ("stationary", "velocity", "linear")


def design(data: Match, rows: slice) -> Array:
    x = data.history(rows).reshape(-1, 512)
    return np.column_stack((x, np.ones(len(x))))


def fit(groups: list[Match], rcond: float, check: Callable[[], None]) -> tuple[Array, int]:
    if not groups or len({g.group for g in groups}) != len(groups):
        raise ValueError("invalid groups")
    r = np.empty((0, 515))
    for data in groups:
        for i in range(0, len(data.keys), 16384):
            check()
            rows = slice(i, i + 16384)
            block = np.column_stack((design(data, rows), data.truth[rows]))
            r = np.linalg.qr(np.vstack((r, block)), mode="r")
    weights, _, rank, _ = np.linalg.lstsq(r[:, :513], r[:, 513:], rcond=rcond)
    if not np.isfinite(weights).all():
        raise ValueError("invalid fit")
    return weights, int(rank)


def predict(data: Match, weights: Array, name: str) -> tuple[Array, dict[str, float]]:
    parts = []
    times = []
    for i in range(0, len(data.keys), 4096):
        rows = slice(i, i + 4096)
        start = perf_counter()
        idx = data.indices[rows]
        if name == "stationary":
            result = np.zeros((len(idx), 2))
        elif name == "velocity":
            result = data.raw[idx, 5:7] * 0.5
        elif name == "linear":
            result = design(data, rows) @ weights
        else:
            raise ValueError("unknown control")
        times.append(perf_counter() - start)
        parts.append(result)
    return np.vstack(parts), cost(times, len(data.keys))


def cost(times: list[float], n: int) -> dict[str, float]:
    return {
        "seconds": sum(times),
        "p95_batch_ms": float(np.quantile(times, 0.95) * 1000),
        "rows_per_s": n / sum(times),
        "batches": len(times),
    }


def score(data: Match, keys: Array, output: Array, *, audit: bool = False) -> dict[str, Any]:
    if (
        data.truth is None
        or output.shape != (len(data.keys), 2)
        or not np.array_equal(keys, data.keys)
        or not np.isfinite(output).all()
    ):
        raise ValueError("prediction support mismatch")
    err = output.astype(np.float64) - data.truth
    distance = np.linalg.norm(err, axis=1)
    ax, ay = np.abs(err).mean(axis=0)
    metrics = {
        "count": len(err),
        "mean": distance.mean(),
        "match_mean": distance.mean(),
        "mae": (ax + ay) / 2,
        "mae_x": ax,
        "mae_y": ay,
        "rmse": np.sqrt(np.mean(err**2)),
        "median": np.median(distance),
        "p90": np.quantile(distance, 0.9),
    }
    if audit:

        def records(points: Array) -> list[Estimate]:
            return [
                Estimate((data.group, int(k[0]), int(k[1])), (float(p[0]), float(p[1])))
                for k, p in zip(keys, points, strict=True)
            ]

        reference = measure(records(data.truth), records(output))
        if not all(abs(metrics[key] - value) <= 1e-6 for key, value in reference.items()):
            raise ValueError("independent scores disagree")
    return {k: float(v) for k, v in metrics.items()}
