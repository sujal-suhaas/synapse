"""Separate private recorded forecasts from the Crosswind simulation archive."""

from dataclasses import asdict
from pathlib import Path
from typing import Annotated, Literal

from fastapi import APIRouter
from fastapi import Path as Parameter
from pydantic import Field

from synapse.agents.team.receipts import current_folder
from synapse.agents.team.study import find, reasons, schedule
from synapse.agents.team.trials import ARMS, play
from synapse.api.models import Strict
from synapse.core.jobs.domain import Fault
from synapse.datasets.artifacts import checksum, encode
from synapse.simulation.team import World, arena
from synapse.storage.policy import read

type TeamCount = Annotated[int, Field(ge=0)]
type SeatCounts = Annotated[list[TeamCount], Field(min_length=2, max_length=2)]
type Tag = Annotated[str, Field(pattern="^[a-f0-9]{16}$")]


type Distance = Annotated[float, Field(ge=0)]


class MovementErrors(Strict):
    velocity: Distance
    independent: Distance
    shared: Distance
    team: Distance
    delayed: Distance
    dropped: Distance


class RecordedSlice(Strict):
    windows: TeamCount
    rounds: TeamCount
    improved: TeamCount
    mean: MovementErrors | None
    round_delta: float | None


class TeamPosition(Strict):
    x: float
    y: float
    dx: float
    dy: float
    tx: float
    ty: float


type RecordedFrame = Annotated[list[TeamPosition], Field(min_length=4, max_length=4)]


class RecordedStudy(Strict):
    train_windows: TeamCount
    train_pairs: TeamCount
    candidates: TeamCount
    folds: Annotated[list[RecordedSlice], Field(min_length=3, max_length=3)]
    overall: RecordedSlice
    pairs: RecordedSlice
    specialist: RecordedSlice
    sides: Annotated[list[RecordedSlice], Field(min_length=2, max_length=2)]
    frames: Annotated[list[RecordedFrame], Field(max_length=96)]
    peak_bytes: TeamCount
    forecast_seconds: Distance
    seconds: Distance


def recorded(root: Path) -> RecordedStudy | None:
    folder = current_folder(root)
    if folder is None:
        return None
    study = RecordedStudy.model_validate(read(folder / "report.json"))
    if (
        not 0 < study.train_pairs <= study.train_windows
        or not 0 < study.overall.windows <= study.candidates
        or study.pairs.windows != study.specialist.windows
        or study.pairs.windows > study.overall.windows
        or sum(s.windows for s in study.sides) != study.overall.windows
    ):
        raise ValueError("team support mismatch")
    for row in [study.overall, study.pairs, study.specialist, *study.sides, *study.folds]:
        if (
            not row.improved <= row.rounds <= row.windows
            or bool(row.windows) != bool(row.rounds)
            or bool(row.windows) != (row.mean is not None)
            or bool(row.windows) != (row.round_delta is not None)
        ):
            raise ValueError("invalid comparison")
    return study


class TeamPanel(Strict):
    wins: TeamCount
    damage: TeamCount
    friendly: TeamCount
    passed: bool


class TeamComparison(Strict):
    name: str
    baseline: str
    wins: TeamCount
    draws: TeamCount
    captures: TeamCount
    west: TeamCount
    shots: TeamCount
    hits: TeamCount
    friendly: TeamCount
    sends: TeamCount
    entries: SeatCounts
    deaths: SeatCounts
    credit: Annotated[list[float], Field(min_length=2, max_length=2)]
    together: TeamCount
    delay: float | None
    delta: float
    low: float
    high: float
    seconds: float
    calls: TeamCount
    p95_us: float
    median_us: float
    misses: TeamCount


class TeamStudy(Strict):
    tag: Tag
    rows: list[TeamComparison]
    panels: Annotated[list[TeamPanel], Field(min_length=2, max_length=2)]
    blocked: list[int]
    reasons: list[str]
    seconds: float
    peak_bytes: TeamCount


class TeamRunner(Strict):
    x: float
    y: float
    heading: float
    hp: TeamCount
    ammo: TeamCount


class TeamSnapshot(Strict):
    players: list[TeamRunner]
    holds: SeatCounts


class TeamGame(Strict):
    seed: int
    side: int
    outcome: Literal[-1, 0, 1]
    cause: Literal["elimination", "capture", "timeout"]
    walls: list[list[float]]
    frames: list[TeamSnapshot]


def tag_for(folder: Path) -> str:
    return checksum(folder / "complete.json")[:16]


def current(root: Path) -> TeamStudy | None:
    folder = find(root)
    if folder is None:
        return None
    data = read(folder / "report.json")
    result = TeamStudy.model_validate(dict(tag=tag_for(folder), **data))
    if [r.name for r in result.rows] != [arm.name for arm in ARMS]:
        raise ValueError("unknown lineup")
    for p in result.panels:
        if (
            p.wins > 50
            or p.friendly > p.damage
            or p.passed != (p.wins >= 28 and p.damage > 0 and p.friendly * 20 <= p.damage)
        ):
            raise ValueError("invalid gate")
    candidate = result.rows[1]
    if (
        sum(p.wins for p in result.panels) != candidate.wins
        or sum(p.damage for p in result.panels) != candidate.hits
        or sum(p.friendly for p in result.panels) != candidate.friendly
        or result.reasons != reasons(result.blocked, data["panels"], candidate.misses)
    ):
        raise ValueError("invalid summary")
    return result


def game(root: Path, tag: str, arm: int, index: int) -> TeamGame:
    folder = find(root)
    if folder is None or tag_for(folder) != tag or not 0 <= arm < len(ARMS) or not 0 <= index < 100:
        raise ValueError("unknown replay")
    lineup = ARMS[arm]
    seed, side = schedule(root)[index]
    saved = read(folder / (lineup.name + ".json"))["matches"][index]
    trace: list[World] = []
    played = play(lineup, seed, side, trace=trace)
    if encode(saved) != encode(asdict(played)):
        raise ValueError("replay mismatch")
    return TeamGame.model_validate(
        dict(
            seed=seed,
            side=side,
            outcome=played.outcome,
            cause=played.cause,
            walls=[list(box) for box in arena(seed).walls],
            frames=[
                dict(
                    holds=list(frame.holds),
                    players=[
                        dict(x=a.pos[0], y=a.pos[1], heading=a.heading, hp=a.hp, ammo=a.ammo)
                        for a in frame.players
                    ],
                )
                for frame in trace
            ],
        )
    )


ERRORS = (Fault, ValueError, KeyError, TypeError, OSError, IndexError, OverflowError, RuntimeError)


def router(root: Path) -> APIRouter:
    api = APIRouter()

    @api.get("/teams/recorded")
    def recorded_study() -> RecordedStudy | None:
        try:
            return recorded(root)
        except ERRORS:
            raise Fault("output_mismatch", 409) from None

    @api.get("/teams")
    def study() -> TeamStudy | None:
        try:
            return current(root)
        except ERRORS:
            raise Fault("output_mismatch", 409) from None

    @api.get("/teams/{tag}/{arm}/{index}")
    def replay(
        tag: Tag,
        arm: Annotated[int, Parameter(ge=0, le=8)],
        index: Annotated[int, Parameter(ge=0, le=99)],
    ) -> TeamGame:
        try:
            return game(root, tag, arm, index)
        except ERRORS:
            raise Fault("output_mismatch", 409) from None

    return api
