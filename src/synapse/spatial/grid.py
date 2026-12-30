"""North-up projection and duration-weighted cells on a local world grid."""

from __future__ import annotations

from dataclasses import dataclass
from math import floor, hypot, isfinite


@dataclass(frozen=True, slots=True)
class Profile:
    map_id: str
    build: int
    version: int
    xmin: int
    ymin: int
    xmax: int
    ymax: int
    cell: int
    split_z: int

    def __post_init__(self) -> None:
        if not self.map_id or any(
            type(n) is not int
            for n in (
                self.build,
                self.version,
                self.xmin,
                self.xmax,
                self.ymin,
                self.ymax,
                self.cell,
                self.split_z,
            )
        ):
            raise ValueError("invalid_profile")
        if (
            min(self.build, self.version, self.cell, self.xmax - self.xmin, self.ymax - self.ymin)
            < 1
        ):
            raise ValueError("invalid_geometry")
        if any(span % self.cell for span in (self.xmax - self.xmin, self.ymax - self.ymin)):
            raise ValueError("partial_cell")

    def cell_at(self, x: float, y: float) -> tuple[int, int]:
        if not self.xmin <= x <= self.xmax or not self.ymin <= y <= self.ymax:
            raise ValueError("outside_grid")

        def axis(v: float, lo: int, hi: int) -> int:
            return min(floor((v - lo) / self.cell), (hi - lo) // self.cell - 1)

        return axis(x, self.xmin, self.xmax), axis(y, self.ymin, self.ymax)

    def level(self, z: float | None) -> str:
        if z is None:
            return "unknown"
        if not isfinite(z):
            raise ValueError("invalid_height")
        return "lower" if z < self.split_z else "upper"


@dataclass(frozen=True, slots=True)
class View:
    profile: Profile
    scale: float
    left: float
    top: float

    def __post_init__(self) -> None:
        if self.scale <= 0 or not all(map(isfinite, (self.scale, self.left, self.top))):
            raise ValueError("invalid_view")

    def screen(self, x: float, y: float) -> tuple[float, float]:
        return self.left + (x - self.profile.xmin) * self.scale, self.top + (
            self.profile.ymax - y
        ) * self.scale

    def world(self, u: float, v: float) -> tuple[float, float]:
        return self.profile.xmin + (u - self.left) / self.scale, self.profile.ymax - (
            v - self.top
        ) / self.scale

    def zoom(self, u: float, v: float, factor: float) -> View:
        return View(
            self.profile,
            self.scale * factor,
            u + (self.left - u) * factor,
            v + (self.top - v) * factor,
        )


@dataclass(frozen=True, slots=True)
class Point:
    us: int
    x: float
    y: float
    z: float | None
    yaw: float
    life: int
    round_no: int = 1
    alive: bool = True


@dataclass(frozen=True, slots=True)
class Interval:
    us: int
    column: int
    row: int
    level: str
    reason: str | None


def intervals(
    profile: Profile, points: list[Point], *, max_us: int, max_speed: float
) -> list[Interval]:
    """Left-sample hold over [start,end). Never interpolate a missing interval."""
    if type(max_us) is not int or max_us <= 0 or not isfinite(max_speed) or max_speed <= 0:
        raise ValueError("invalid_limit")
    cells = []
    for p in points:
        if type(p.us) is not int or p.us < 0 or not isfinite(p.yaw):
            raise ValueError("invalid_sample")
        cells.append((*profile.cell_at(p.x, p.y), profile.level(p.z)))
    spans = []
    for a, b, (column, row, level) in zip(points[:-1], points[1:], cells[:-1], strict=True):
        dt = b.us - a.us
        if dt <= 0:
            raise ValueError("invalid_clock")
        reason = None
        if a.round_no != b.round_no:
            reason = "round"
        elif not a.alive or not b.alive or a.life != b.life:
            reason = "life"
        elif dt > max_us:
            reason = "gap"
        elif hypot(b.x - a.x, b.y - a.y) > max_speed * dt / 1_000_000:
            reason = "jump"
        spans.append(Interval(dt, column, row, level, reason))
    return spans
