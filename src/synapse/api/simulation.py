"""Finite paired requests. No user paths, server-side recordings or clock-driven world."""

from pathlib import Path
from threading import BoundedSemaphore
from typing import Annotated, Literal

from fastapi import APIRouter
from pydantic import Field

from synapse.api.models import Strict
from synapse.api.policy import Study, study
from synapse.core.jobs.domain import Fault, Object
from synapse.simulation.trace import Mismatch, episode
from synapse.simulation.world.geometry import Box, Point
from synapse.simulation.world.scenario import scenario

type Digest = Annotated[str, Field(pattern="^[a-f0-9]{64}$")]
type Controls = Annotated[
    list[Annotated[int, Field(ge=-1, le=1)]], Field(min_length=4, max_length=4)
]


class Setup(Strict):
    layout: Literal["switchyard", "foundry"] = "switchyard"
    mode: Literal["escort", "courier", "direct", "hold"] = "escort"
    seed: int = Field(default=17, ge=0, le=999999)
    mirrored: bool = False
    cap: int = Field(default=288, ge=1, le=288)


class Recording(Setup):
    version: str = Field(min_length=1, max_length=32)
    binding: Digest
    actions: list[Controls] = Field(min_length=1, max_length=288)
    hashes: list[Digest] = Field(min_length=2, max_length=289)


class Request(Strict):
    view: Literal["headless", "spectator", "runner"] = "runner"
    source: Recording | Setup


class Course(Strict):
    width: float
    height: float
    walls: tuple[Box, ...]
    goal: Point | None
    dt: float
    radius: float
    sight: float
    half_fov: float
    hold: int
    goal_radius: float
    timeout: int


class Marker(Strict):
    pos: Point
    velocity: Point
    heading: float
    hp: int
    ammo: int
    cooldown: int


class RelayEvent(Strict):
    id: str
    kind: str
    reward: int


class RelayFrame(Marker):
    progress: int
    rays: tuple[float, ...] = Field(min_length=13, max_length=13)
    goal: tuple[float, float, float]
    contact: tuple[float, float, float]
    events: list[RelayEvent]
    sentry: Marker | None


class RelayEpisode(Strict):
    course: Course
    outcome: Literal["defeat", "captured", "timeout", "truncated"]
    steps: int = Field(ge=1, le=288)
    reward: int
    frames: list[RelayFrame] = Field(max_length=289)
    view: Literal["headless", "runner", "spectator"]
    trace: Recording


class ReplayMismatch(Strict):
    mismatch: int
    version: str


def router(root: Path) -> APIRouter:
    api = APIRouter()
    slot = BoundedSemaphore(1)

    @api.get("/simulation/study")
    def policy_study() -> Study | None:
        return study(root)

    @api.post("/simulation/episodes", response_model=RelayEpisode | ReplayMismatch)
    def preview(body: Request) -> Object:
        if not slot.acquire(blocking=False):
            raise Fault("worker_busy", 429)
        try:
            src = body.source
            cfg = scenario(root, src.layout, src.seed, src.mirrored, src.cap)
            record = src.model_dump() if isinstance(src, Recording) else None
            result = episode(cfg, src.mode, view=body.view, record=record)
            trace = result["trace"]
            trace["actions"] = [list(action) for action in trace["actions"]]
            return result
        except Mismatch as exc:
            return {"mismatch": exc.step, "version": cfg.version}
        except (ValueError, KeyError):
            raise Fault("invalid_parameter", 422) from None
        finally:
            slot.release()

    return api
