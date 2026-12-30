"""Compare two independently calibrated, single-segment traces of the same input."""

from dataclasses import dataclass
from fractions import Fraction
from itertools import pairwise
from math import dist, isfinite
from typing import NamedTuple


@dataclass(frozen=True)
class Clock:
    anchors: tuple[tuple[int, int], ...]
    tolerance_us: int

    def __post_init__(self) -> None:
        if len(self.anchors) < 3 or type(self.tolerance_us) is not int or self.tolerance_us < 0:
            raise ValueError("need endpoints, interior reference and error budget")
        for tick, us in self.anchors:
            if type(tick) is not int or type(us) is not int or us < 0:
                raise ValueError("invalid time unit")
        for (t, u), (s, v) in pairwise(self.anchors):
            if s <= t or v <= u or v - u < s - t:
                raise ValueError("clock reset, pause or insufficient resolution")
        if self.error_us > self.tolerance_us:
            raise ValueError("clock drift")

    @property
    def error_us(self) -> int:
        return max(abs(self.at(tick) - us) for tick, us in self.anchors[1:-1])

    def at(self, tick: int) -> int:
        a, start = self.anchors[0]
        b, end = self.anchors[-1]
        if type(tick) is not int or not a <= tick <= b:
            raise ValueError("outside calibrated segment")
        return start + round(Fraction((tick - a) * (end - start), b - a))


class Sample(NamedTuple):
    tick: int
    actor: str
    round_id: int
    side: str
    life: int
    xyz: tuple[float, float, float] | None


class Event(NamedTuple):
    tick: int
    ordinal: int
    round_id: int
    kind: str
    actor: str | None


@dataclass(frozen=True)
class Trace:
    clock: Clock
    samples: tuple[Sample, ...]
    events: tuple[Event, ...]

    def __post_init__(self) -> None:
        if not self.samples:
            raise ValueError("empty trace")
        previous = None
        seen = set()
        for row in self.samples:
            self.clock.at(row.tick)
            key = (row.tick, row.actor)
            if not row.actor or key in seen or (previous is not None and row.tick < previous):
                raise ValueError("invalid sample order or identity")
            if row.xyz is not None and (len(row.xyz) != 3 or not all(map(isfinite, row.xyz))):
                raise ValueError("invalid position")
            seen.add(key)
            previous = row.tick
        last: tuple[int, int] | None = None
        for event in self.events:
            self.clock.at(event.tick)
            order = (event.tick, event.ordinal)
            if event.ordinal < 0 or (last is not None and order <= last):
                raise ValueError("invalid event order")
            last = order


class Agreement(NamedTuple):
    shared_samples: int
    unmatched_samples: int
    changed_rounds: int
    changed_side_or_life: int
    compared_positions: int
    max_distance: float | None
    max_clock_error_us: int | None
    shared_events: int
    unmatched_events: int
    changed_events: int


def compare(left: Trace, right: Trace) -> Agreement:
    a, b = ({(s.tick, s.actor): s for s in t.samples} for t in (left, right))
    common = a.keys() & b.keys()
    distances = []
    rounds = identities = 0
    for key in common:
        x, y = a[key], b[key]
        rounds += x.round_id != y.round_id
        identities += (x.side, x.life) != (y.side, y.life)
        if x.xyz is not None and y.xyz is not None:
            distances.append(dist(x.xyz, y.xyz))
    p, q = ({(e.tick, e.ordinal): e for e in t.events} for t in (left, right))
    events = p.keys() & q.keys()
    ticks = {tick for tick, _ in common} | {tick for tick, _ in events}
    offsets = (abs(left.clock.at(t) - right.clock.at(t)) for t in ticks)
    return Agreement(
        len(common),
        len(a.keys() ^ b.keys()),
        rounds,
        identities,
        len(distances),
        max(distances, default=None),
        max(offsets, default=None),
        len(events),
        len(p.keys() ^ q.keys()),
        sum(p[k] != q[k] for k in events),
    )
