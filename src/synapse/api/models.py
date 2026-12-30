"""Version one public representations. All writes forbid unknown fields."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

Preset = Literal["quick", "standard", "extended"]
Action = Literal["pause", "stop", "resume", "retry"]
Revision = Annotated[int, Field(ge=1)]
State = Literal[
    "QUEUED",
    "PREPARING",
    "RUNNING",
    "PAUSING",
    "PAUSED",
    "STOPPING",
    "STOPPED",
    "COMPLETED",
    "FAILED",
    "INTERRUPTED",
]
Id = Annotated[str, Field(pattern="^[0-9a-f]{32}$")]
Cursor = Annotated[str, Field(pattern=r"^[0-9a-f]{32}\.[0-9]{1,18}$")]


class Strict(BaseModel):
    model_config = ConfigDict(
        extra="forbid", strict=True, allow_inf_nan=False, populate_by_name=False
    )


class Versioned(Strict):
    schema_version: Literal[1] = Field(alias="schema")


class Pair(Strict):
    code: str = Field(pattern="^[a-f0-9]{12}$")


class SessionView(Strict):
    csrf: str
    expires_at: str


class Settings(Versioned):
    revision: Revision
    default_preset: Preset
    sample_seconds: Literal[1, 2, 5]
    temperature_alert_c: int = Field(ge=60, le=80)
    free_space_alert_gb: int = Field(ge=75, le=500)
    compact: bool
    educational: bool


class Change(Strict):
    default_preset: Preset | None = None
    sample_seconds: Literal[1, 2, 5] | None = None
    temperature_alert_c: int | None = Field(None, ge=60, le=80)
    free_space_alert_gb: int | None = Field(None, ge=75, le=500)
    compact: bool | None = None
    educational: bool | None = None


class Start(Strict):
    preset: Preset


class Command(Strict):
    action: Action


class Receipt(Versioned):
    job_id: Id | None
    action: Literal["create", "settings", "pause", "stop", "resume", "retry"]
    accepted_revision: Revision


class Progress(Strict):
    completed: int
    total: int
    unit: Literal["blocks"]


class Artifact(Strict):
    id: Id
    status: Literal["ready", "missing", "corrupt"]
    bytes: int
    digest: str
    windows: int
    mean_error_mm: float | None


class Job(Strict):
    id: Id
    kind: Literal["synthetic_motion"]
    parent_id: Id | None
    preset: Preset
    state: State
    revision: Revision
    attempt_id: Id | None
    generation: int
    created_at: str
    updated_at: str
    heartbeat: str | None
    allowed_actions: list[Action]
    progress: Progress
    queue_position: int | None
    blocked: str | None
    fault: str | None
    warnings: list[str]
    artifact: Artifact | None


class Event(Versioned):
    cursor: Cursor
    previous_cursor: Cursor
    kind: str
    job_id: Id | None
    revision: int
    state: State | None
    completed: int | None
    code: str | None
    created_at: str


class Events(Strict):
    items: list[Event]
    event_cursor: Cursor
    has_more: bool


class Jobs(Strict):
    items: list[Job]
    next_cursor: Cursor | None


class Logs(Strict):
    items: list[Event]
    next_cursor: Cursor | None


class System(Versioned):
    status: Literal["ready", "degraded"]
    version: str
    database_version: int
    cpu_slots: int
    issue: str | None
    observed_at: str
    capabilities: dict[str, str | None]


class Snapshot(Versioned):
    jobs: list[Job]
    total: int
    active: int
    active_imports: int
    registered_demos: int
    counts: dict[str, int]
    settings: Settings
    event_cursor: Cursor
    logs: list[Event]
    system: System


class Subscribe(Strict):
    after: Cursor
