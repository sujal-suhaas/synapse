"""Bounded, read-only projections. No client path, arbitrary label or output channel."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import Field

from .models import Strict, Versioned

Count = Annotated[int, Field(ge=0)]
Positive = Annotated[int, Field(gt=0)]
Ratio = Annotated[float, Field(ge=0, le=100)]
Number = Annotated[float, Field(ge=0)]
RevisionID = Annotated[str, Field(pattern=r"^[a-f0-9]{40}$")]
Counter = Literal[
    "cpu_percent",
    "cpu_temperature_c",
    "ram_total_bytes",
    "ram_available_bytes",
    "plugged",
    "disk_free_bytes",
    "disk_total_bytes",
    "read_bytes_s",
    "write_bytes_s",
    "gpu_percent",
    "gpu_temperature_c",
    "gpu_power_w",
    "vram_total_bytes",
    "vram_used_bytes",
    "vram_free_bytes",
    "thermal_throttle",
    "power_brake",
]
Missing = Literal[
    "selection_missing",
    "cpu_selected",
    "driver_unavailable",
    "device_mismatch",
    "first_sample",
    "sensor_unavailable",
    "counter_reset",
    "no_cpu_thermometer",
]


class Frame(Strict):
    sequence: Positive
    recorded_at: str
    interval_s: Literal[1, 2, 5]
    cpu_percent: Ratio | None
    cpu_temperature_c: Number | None
    gpu_percent: Ratio | None
    gpu_temperature_c: Number | None
    gpu_power_w: Number | None
    ram_total_bytes: Count | None
    ram_available_bytes: Count | None
    vram_total_bytes: Count | None
    vram_used_bytes: Count | None
    vram_free_bytes: Count | None
    disk_free_bytes: Count | None
    disk_total_bytes: Count | None
    read_bytes_s: Number | None
    write_bytes_s: Number | None
    plugged: bool | None
    thermal_throttle: bool | None
    power_brake: bool | None
    missing: dict[Counter, Missing]


class Hardware(Versioned):
    observed_at: str
    dispatch_hold: (
        Literal[
            "monitor_starting",
            "monitor_unavailable",
            "thermal_throttle",
            "power_brake",
            "system_memory",
        ]
        | None
    )
    adapter: Annotated[str, Field(pattern=r"^gpu-[0-9]{1,3}$")] | None
    sample_seconds: Literal[1, 2, 5]
    capacity: Literal[300]
    sequence: Count
    age_s: Number | None
    stale: bool
    reset: bool
    last_valid_at: dict[Counter, str]
    items: list[Frame] = Field(max_length=300)


class Category(Strict):
    category: Literal[
        "demos", "datasets", "recordings", "checkpoints", "simulation", "dependencies", "temporary"
    ]
    limit_bytes: Positive
    used_bytes: Count | None
    held_bytes: Count | None
    issue: Literal["scan_limit", "unavailable", "pending"] | None


class Storage(Versioned):
    volume: Literal["project"]
    observed_at: str
    free_bytes: Count | None
    total_bytes: Positive | None
    held_bytes: Count | None
    projected_free_bytes: int | None
    reserve_bytes: Positive
    floor_bytes: Positive
    envelope_bytes: Positive
    measured_at: str | None
    scanning: bool
    stale: bool
    categories: list[Category] = Field(min_length=7, max_length=7)


class Task(Strict):
    id: str = Field(pattern=r"^P[0-9]{1,2}-M[0-9]{2}-T[0-9]{3}$")
    title: str = Field(max_length=96)
    status: Literal[
        "NOT_STARTED",
        "READY",
        "IN_PROGRESS",
        "PAUSED",
        "TESTING",
        "BLOCKED",
        "DEFERRED",
        "COMPLETED",
    ]


class Project(Versioned):
    observed_at: str
    revisions: list[RevisionID] = Field(max_length=6)
    last_verified: RevisionID
    source: Literal["matched", "local_edits", "unavailable"]
    tasks: list[Task] = Field(max_length=100)
    issues: list[Literal["K01", "K05", "K07", "K14"]] = Field(max_length=4)
    ledger_complete: bool
