"""Shared constraints for the local diagnostic. No web or tensor imports."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

Object = dict[str, Any]
PRESETS = {"quick": 24, "standard": 60, "extended": 120}
DEFAULTS: Object = {
    "default_preset": "quick",
    "sample_seconds": 2,
    "temperature_alert_c": 75,
    "free_space_alert_gb": 80,
    "compact": False,
    "educational": True,
}
TRANSITIONS = {
    "QUEUED": {"PREPARING", "STOPPED", "FAILED"},
    "PREPARING": {"RUNNING", "STOPPING", "FAILED", "INTERRUPTED"},
    "RUNNING": {"PAUSING", "STOPPING", "COMPLETED", "FAILED", "INTERRUPTED"},
    "PAUSING": {"PAUSED", "STOPPING", "FAILED", "INTERRUPTED"},
    "PAUSED": {"QUEUED", "STOPPED"},
    "STOPPING": {"STOPPED", "FAILED", "INTERRUPTED"},
    "INTERRUPTED": {"QUEUED", "STOPPED", "FAILED"},
    "COMPLETED": set(),
    "STOPPED": set(),
    "FAILED": set(),
}
ACTIONS = {
    "QUEUED": ["stop"],
    "PREPARING": ["stop"],
    "RUNNING": ["pause", "stop"],
    "PAUSING": ["stop"],
    "PAUSED": ["resume", "stop"],
    "INTERRUPTED": ["resume", "stop"],
    "FAILED": ["retry"],
    "STOPPED": ["retry"],
}
TERMINAL = ("COMPLETED", "STOPPED", "FAILED")
WINDOWS = 128
SEED = 17


class Fault(Exception):
    """Only stable codes and optional public revisions cross the service boundary."""

    def __init__(self, code: str, status: int = 409, revision: int | None = None):
        super().__init__(code)
        self.code = code
        self.status = status
        self.revision = revision


def uid() -> str:
    return uuid4().hex


def identifier(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch("[0-9a-f]{32}", value):
        raise Fault("invalid_id", 422)
    return value


def stamp() -> str:
    return datetime.now(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def encoded(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def settings(values: Object) -> Object:
    if set(values) != set(DEFAULTS) or any(
        type(v) is not type(DEFAULTS[k]) for k, v in values.items()
    ):
        raise Fault("invalid_settings", 422)
    if (
        values["default_preset"] not in PRESETS
        or values["sample_seconds"] not in (1, 2, 5)
        or not 60 <= values["temperature_alert_c"] <= 80
        or not 75 <= values["free_space_alert_gb"] <= 500
    ):
        raise Fault("invalid_settings", 422)
    return values


def segment(index: int) -> int:
    """Sum absolute endpoint errors in mm for one block of generated one-axis paths.

    The last observed displacement is extrapolated eight ticks. Future acceleration
    is generated separately for each path. Integer arithmetic makes restart exact.
    """
    from random import Random

    rng = Random(SEED + index)
    total = 0
    for _ in range(WINDOWS):
        velocity = rng.randrange(-60, 61)
        predicted = velocity * 8
        actual = 0
        for _ in range(8):
            velocity += rng.randrange(-4, 5)
            actual += velocity
        total += abs(actual - predicted)
    return total


def result_bytes(job: str, blocks: int, error_mm: int) -> bytes:
    return encoded(
        {
            "schema": 1,
            "kind": "synthetic_motion",
            "job_id": identifier(job),
            "seed": SEED,
            "horizon_ticks": 8,
            "hz": 16,
            "windows": blocks * WINDOWS,
            "absolute_error_mm": error_mm,
        }
    )
