"""Per-group 16 Hz windows. Rows are emitted on the exact grid of the 64 Hz profile."""

from collections import deque
from collections.abc import Iterable, Iterator
from typing import NamedTuple

from synapse.features.motion import Scale, Vector

STEP = 62500
HISTORY = 32
FUTURE = 8


class Frame(NamedTuple):
    segment: int
    us: int
    features: Vector


class Key(NamedTuple):
    segment: int
    us: int


class Label(NamedTuple):
    key: Key
    dx: float
    dy: float


def _continuous(rows: Iterable[Frame], size: int) -> Iterator[deque[Frame]]:
    buf: deque[Frame] = deque(maxlen=size)
    for row in rows:
        if buf:
            prev = buf[-1]
            if row.segment < prev.segment or (row.segment == prev.segment and row.us <= prev.us):
                raise ValueError("nonmonotone history")
            if row.segment != prev.segment or row.us - prev.us != STEP:
                buf.clear()
        buf.append(row)
        if len(buf) == size:
            yield buf


def anchors(rows: Iterable[Frame]) -> Iterator[Key]:
    for buf in _continuous(rows, HISTORY):
        yield Key(buf[-1].segment, buf[-1].us)


def targets(rows: Iterable[Frame]) -> Iterator[Label]:
    for buf in _continuous(rows, HISTORY + FUTURE):
        a, b = buf[HISTORY - 1], buf[-1]
        yield Label(
            Key(a.segment, a.us), b.features[0] - a.features[0], b.features[1] - a.features[1]
        )


def windows(rows: Iterable[Frame], scale: Scale) -> Iterator[tuple[Key, tuple[Vector, ...]]]:
    transformed = (Frame(row.segment, row.us, scale.apply(row.features)) for row in rows)
    for buf in _continuous(transformed, HISTORY):
        yield Key(buf[-1].segment, buf[-1].us), tuple(t.features for t in buf)
