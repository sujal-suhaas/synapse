"""Self-motion v1. Outcomes, identifiers and split keys are outside this interface."""

from dataclasses import dataclass
from math import cos, hypot, isfinite, radians, sin, sqrt
from typing import NamedTuple

CHANNELS = (
    "x",
    "y",
    "z",
    "vx",
    "vy",
    "speed",
    "unit_x",
    "unit_y",
    "moving",
    "yaw_sin",
    "yaw_cos",
    "pitch_90",
    "crouched",
    "grounded",
    "known_crouched",
    "known_grounded",
)
type Vector = tuple[float, ...]


class State(NamedTuple):
    us: int
    x: float
    y: float
    z: float
    yaw: float
    pitch: float
    duck: float | None
    airborne: bool | None


def encode(previous: State, current: State) -> Vector:
    dt = current.us - previous.us
    if not 0 < dt <= 31250 or not -90 <= current.pitch <= 90 or not -180 <= current.yaw <= 180:
        raise ValueError("invalid time or angles")
    if current.duck is not None and not 0 <= current.duck <= 1:
        raise ValueError("invalid crouch")
    if current.airborne is not None and type(current.airborne) is not bool:
        raise ValueError("invalid airborne flag")
    vx = (current.x - previous.x) * 1000000 / dt
    vy = (current.y - previous.y) * 1000000 / dt
    speed = hypot(vx, vy)
    moving = speed > 1e-6
    angle = radians(current.yaw)
    values = (
        current.x,
        current.y,
        current.z,
        vx,
        vy,
        speed,
        vx / speed if moving else 0.0,
        vy / speed if moving else 0.0,
        float(moving),
        sin(angle),
        cos(angle),
        current.pitch / 90,
        float(current.duck is not None and current.duck >= 0.5),
        float(current.airborne is False),
        float(current.duck is not None),
        float(current.airborne is not None),
    )
    if not all(map(isfinite, values)):
        raise ValueError("nonfinite motion")
    return values


@dataclass(frozen=True)
class Scale:
    count: int
    mean: Vector
    scale: Vector
    constant: tuple[bool, ...]

    def apply(self, row: Vector) -> Vector:
        if len(row) != len(CHANNELS) or not all(map(isfinite, row)):
            raise ValueError("feature schema")
        return tuple((row[i] - self.mean[i]) / self.scale[i] for i in range(6)) + row[6:]


class Moments:
    """Streaming population moments. Feed each unwindowed training row exactly once."""

    def __init__(self) -> None:
        self.n = 0
        self.mean = [0.0] * 6
        self.m2 = [0.0] * 6

    def add(self, partition: str, row: Vector) -> None:
        if partition != "train" or len(row) != len(CHANNELS) or not all(map(isfinite, row)):
            raise ValueError("training rows only")
        self.n += 1
        for i in range(6):
            delta = row[i] - self.mean[i]
            self.mean[i] += delta / self.n
            self.m2[i] += delta * (row[i] - self.mean[i])

    def finish(self) -> Scale:
        if not self.n:
            raise ValueError("empty training split")
        return Scale(
            self.n,
            tuple(self.mean),
            tuple(sqrt(v / self.n) if v else 1.0 for v in self.m2),
            tuple(v == 0 for v in self.m2),
        )
