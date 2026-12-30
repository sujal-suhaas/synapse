"""Freeze all physical inputs before the first decision."""

import json
from dataclasses import dataclass
from functools import lru_cache
from math import dist, isfinite
from pathlib import Path
from random import Random

from synapse.simulation.world.geometry import Box, Point, clear

VERSION = "relay-1"
WIDTH, HEIGHT = 27.0, 16.0
EDGES: tuple[Box, ...] = ((-1, -1, 0, 17), (27, -1, 28, 17), (0, -1, 27, 0), (0, 16, 27, 17))


@dataclass(frozen=True)
class Scenario:
    layout: str
    seed: int
    mirrored: bool
    walls: tuple[Box, ...]
    start: Point
    goal: Point
    sentry: Point
    route: tuple[Point, ...]
    cap: int = 288
    version: str = VERSION
    dt: float = 1 / 32
    substeps: int = 2
    acceleration: float = 30.0
    drag: float = 6.0
    speed: float = 4.5
    radius: float = 0.4
    sight: float = 10.0
    half_fov: float = 1.22
    turn: float = 0.18
    health: int = 3
    ammo: int = 8
    cooldown: int = 7
    sentry_cooldown: int = 20
    hold: int = 12
    goal_radius: float = 1.15
    timeout: int = 288

    def __post_init__(self) -> None:
        if (
            type(self.seed) is not int
            or not 0 <= self.seed <= 999999
            or type(self.cap) is not int
            or not 1 <= self.cap <= self.timeout
            or type(self.mirrored) is not bool
        ):
            raise ValueError("scenario bounds")
        for a, b, c, d in self.walls:
            if not (0 <= a < c <= WIDTH and 0 <= b < d <= HEIGHT):
                raise ValueError("wall bounds")
        for p in (self.start, self.goal, self.sentry, *self.route):
            if not (
                0 <= p[0] <= WIDTH and 0 <= p[1] <= HEIGHT and clear(p, self.radius, self.barriers)
            ):
                raise ValueError("invalid spawn or waypoint")
        if (
            not all(isfinite(x) for x in (*self.sentry, *self.start, *self.goal))
            or dist(self.start, self.sentry) < 2 * self.radius
            or dist(self.start, self.goal) <= self.goal_radius
            or dist(self.goal, self.sentry) < self.goal_radius + 2 * self.radius
        ):
            raise ValueError("overlap")

    @property
    def barriers(self) -> tuple[Box, ...]:
        return EDGES + self.walls


@lru_cache(maxsize=4)
def layouts(root: Path) -> dict[str, dict[str, list[list[float]]]]:
    value: dict[str, dict[str, list[list[float]]]] = json.loads(
        (root / "configs/simulation/layouts.json").read_bytes()
    )
    return value


def scenario(
    root: Path, layout: str, seed: int, mirrored: bool = False, cap: int = 288
) -> Scenario:
    if layout not in ("switchyard", "foundry"):
        raise ValueError("unknown layout")
    data = layouts(root)[layout]
    rng = Random(seed)
    flip = rng.choice([False, True])
    offset = rng.uniform(-0.38, 0.38)

    def point(x: float, y: float) -> Point:
        return (WIDTH - x if mirrored else x, HEIGHT - y if flip else y)

    walls = []
    for i, (a, b, c, d) in enumerate(data["walls"]):
        if i == 2:
            a += offset
            c += offset
        x, y = point(a, b)
        u, v = point(c, d)
        walls.append((min(x, u), min(y, v), max(x, u), max(y, v)))
    route = tuple(point(x, y) for x, y in data["route"])
    sx, sy = data["sentry"][0]
    return Scenario(
        layout,
        seed,
        mirrored,
        tuple(walls),
        point(2.5, 8),
        route[-1],
        point(float(sx), float(sy)),
        route,
        cap,
    )
