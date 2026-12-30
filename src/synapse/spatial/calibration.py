"""A deterministic two-track instrument check, independent of the demo registry."""

from dataclasses import dataclass
from math import atan2, degrees
from typing import Literal

from .grid import Interval, Point, Profile, intervals

GRID = Profile("calibration", 1, 1, -800, -450, 800, 450, 50, 64)
STEP_US = 100_000
# Elapsed tenths, X, Y. Height is assigned independently below.
ROUTES = {
    "A": [
        (0, -700, -250),
        (18, -490, -40),
        (28, -325, -40),
        (40, -325, 140),
        (52, -95, 140),
        (64, 35, 10),
        (78, 255, 10),
        (88, 255, 155),
        (98, 410, 310),
        (109, 610, 310),
        (120, 700, 220),
    ],
    "B": [
        (0, -605, 330),
        (15, -480, 205),
        (25, -330, 205),
        (39, -120, -5),
        (51, 60, -5),
        (66, 60, -230),
        (78, 240, -230),
        (90, 400, -70),
        (106, 635, -70),
        (120, 635, -290),
    ],
}


def track(name: str) -> list[Point]:
    route = ROUTES[name]
    samples = []
    for (t, x, y), (end, ex, ey) in zip(route[:-1], route[1:], strict=True):
        yaw = degrees(atan2(ey - y, ex - x))
        for i in range(t, end + int(end == route[-1][0])):
            f = (i - t) / (end - t)
            z = (
                None
                if name == "B" and 66 <= i < 75
                else (128.0 if (name == "A") == (i >= 60) else 0.0)
            )
            life = 2 if name == "B" and i >= 87 else 1
            samples.append(Point(i * STEP_US, x + (ex - x) * f, y + (ey - y) * f, z, yaw, life))
    return samples


@dataclass(frozen=True)
class Track:
    name: str
    points: list[Point]
    spans: list[Interval]


@dataclass(frozen=True)
class Calibration:
    schema: Literal[1]
    kind: Literal["generated"]
    profile: Profile
    step_us: int
    tracks: list[Track]


def calibration() -> Calibration:
    tracks = []
    for name in ROUTES:
        points = track(name)
        spans = intervals(GRID, points, max_us=150_000, max_speed=300)
        tracks.append(Track(name, points, spans))
    return Calibration(1, "generated", GRID, STEP_US, tracks)
