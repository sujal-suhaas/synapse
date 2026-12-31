"""Clock estimates never use held-out anchors. All input units are microseconds."""

from bisect import bisect_right
from dataclasses import dataclass
from math import ceil, isfinite
from statistics import mean
from typing import NamedTuple

from synapse.vision.capture import INTERVAL, Scope

type Anchor = tuple[int, int]


@dataclass(frozen=True)
class Clock:
    slope: float
    offset: float
    p50: float
    p95: float

    def at(self, pts: int) -> float:
        return self.offset + self.slope * pts


def increasing(values: list[int]) -> bool:
    return all(type(v) is int and 0 <= v <= 10**13 for v in values) and all(
        a < b for a, b in zip(values, values[1:], strict=False)
    )


def calibrate(train: list[Anchor], audit: list[Anchor]) -> Clock:
    anchors = sorted(train + audit)
    if (
        len(train) < 3
        or len(audit) < 3
        or any(
            not increasing([r[i] for r in group])
            for group in (train, audit, anchors)
            for i in (0, 1)
        )
    ):
        raise ValueError("anchor order or duplicate")
    x = mean(r[0] for r in train)
    y = mean(r[1] for r in train)
    slope = sum((a - x) * (b - y) for a, b in train) / sum((a - x) ** 2 for a, _ in train)
    offset = y - slope * x
    residuals = sorted(abs(a * slope + offset - b) for a, b in audit)
    p95 = residuals[ceil(0.95 * len(audit)) - 1]
    if not isfinite(p95) or slope <= 0 or p95 > INTERVAL / 2:
        raise ValueError("timing bound")
    return Clock(slope, offset, residuals[ceil(0.5 * len(audit)) - 1], p95)


class Label(NamedTuple):
    pts: int
    visible: int | None
    perspective: str = "first"
    overlay: bool = False


class Aligned(NamedTuple):
    pts: int
    label: int | None
    reason: str | None


def align(clock: Clock, pts: list[int], labels: list[Label], *, allowed: bool) -> list[Aligned]:
    times = [r.pts for r in labels]
    if not allowed:
        raise PermissionError("revoked")
    if (
        not increasing(times)
        or any(type(t) is not int or t < 0 for t in pts)
        or any(a > b for a, b in zip(pts, pts[1:], strict=False))
    ):
        raise ValueError("clock discontinuity")
    rows = []
    previous = None
    for t in pts:
        instant = clock.at(t)
        i = bisect_right(times, instant) - 1
        reason = None
        if previous == t:
            reason = "duplicate"
        elif previous is not None and instant - clock.at(previous) > 1.5 * INTERVAL:
            reason = "gap"
        elif i < 0 or instant - times[i] > INTERVAL / 2:
            reason = "stale"
        elif labels[i].perspective != "first" or labels[i].overlay:
            reason = "privileged"
        elif type(labels[i].visible) is not int or labels[i].visible not in (0, 1):
            reason = "uncertain"
        rows.append(Aligned(t, None if reason else labels[i].visible, reason))
        previous = t
    return rows


def partitions(entries: list[tuple[Scope, str]]) -> dict[str, str]:
    result: dict[str, str] = {}
    groups: dict[str, str] = {}
    for s, part in entries:
        if (
            s.session in result
            or part not in ("train", "validation", "test")
            or groups.setdefault(s.family, part) != part
        ):
            raise ValueError("session leakage")
        result[s.session] = part
    if set(result.values()) != {"train", "validation", "test"}:
        raise ValueError("missing split")
    return result
