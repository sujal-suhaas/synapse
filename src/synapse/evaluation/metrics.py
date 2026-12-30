"""Native horizontal displacement errors on identical, ordered anchors."""

import math
from collections.abc import Sequence
from typing import NamedTuple

type Point = tuple[float, float]
type Key = tuple[str, int, int]


class Estimate(NamedTuple):
    key: Key
    delta: Point


def velocity(v: Point) -> Point:
    return v[0] * 0.5, v[1] * 0.5


def quantile(values: list[float], q: float) -> float:
    index = (len(values) - 1) * q
    left = int(index)
    return values[left] + (values[math.ceil(index)] - values[left]) * (index - left)


def measure(truth: Sequence[Estimate], output: Sequence[Estimate]) -> dict[str, float]:
    if not truth or len(output) != len(truth):
        raise ValueError("empty or unequal support")
    previous = None
    groups: dict[str, list[float]] = {}
    distances = []
    x = y = squares = 0.0
    for (key, (a, b)), (other, (u, v)) in zip(truth, output, strict=True):
        if key != other or (previous is not None and key <= previous):
            raise ValueError("mismatched, duplicate or unsorted anchor")
        previous = key
        dx, dy = abs(a - u), abs(b - v)
        d = math.hypot(dx, dy)
        if not math.isfinite(d * d):
            raise ValueError("nonfinite error")
        groups.setdefault(key[0], []).append(d)
        distances.append(d)
        squares += dx * dx + dy * dy
        x += dx
        y += dy
    n = len(distances)
    distances.sort()
    return {
        "count": n,
        "mean": math.fsum(distances) / n,
        "match_mean": math.fsum(math.fsum(g) / len(g) for g in groups.values()) / len(groups),
        "median": quantile(distances, 0.5),
        "p90": quantile(distances, 0.9),
        "mae_x": x / n,
        "mae_y": y / n,
        "mae": (x + y) / (2 * n),
        "rmse": math.sqrt(squares / (2 * n)),
    }
