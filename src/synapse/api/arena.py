"""Read pinned evidence. No fitting or checkpoint deserialization during replay."""

import re
import sqlite3
from pathlib import Path
from typing import Annotated, Literal

from fastapi import APIRouter
from pydantic import Field

from synapse.api.models import Strict
from synapse.core.jobs.domain import Fault
from synapse.selfplay.duel import MOVES, field
from synapse.selfplay.league import NAMES, replay, retained, schedule
from synapse.selfplay.population import digest
from synapse.selfplay.records import Data, history, load_matches, validate_files
from synapse.storage.files import directory

type Player = Literal["G1", "G2", "Sprinter", "Anchor", "Flanker"]
type Tag = Annotated[str, Field(pattern="^[a-f0-9]{16}$")]
type Rate = Annotated[float, Field(ge=0, le=1)]
type Bucket = Literal["recent", "older", "script", "random"]


class DuelPair(Strict):
    a: Player
    b: Player
    wins: int
    draws: int
    losses: int
    low: Rate
    high: Rate
    left: Rate
    right: Rate


class Standing(Strict):
    name: Player
    rating: float
    entropy: float
    lanes: int
    captures: int


class Contribution(Strict):
    draws: dict[Bucket, int]
    steps: dict[Bucket, int]
    mass: list[int]


class League(Strict):
    tag: Tag
    decisions: list[Literal["promote", "retain", "rollback"]]
    reasons: list[Literal["confidence", "retention", "regression"]]
    stats: list[Standing]
    matrix: list[DuelPair]
    retention: dict[Literal["G1", "G2"], list[int]]
    cycles: list[list[Player]]
    training: list[Contribution]


class Archive(Strict):
    studies: list[League]
    incomplete: int


class Position(Strict):
    x: float
    y: float
    angle: float
    hp: int
    ammo: int
    hold: int
    move: str
    fired: bool


class DuelReplay(Strict):
    left: Player
    right: Player
    seed: int
    outcome: int
    cause: Literal["capture", "elimination", "timeout"]
    walls: tuple[tuple[float, float, float, float], ...]
    frames: list[list[Position]]


def project(folder: Path, record: Data) -> League:
    binding = digest(record)
    actions = history(folder.absolute(), binding)
    study = League.model_validate(
        dict(
            tag=binding[:16],
            decisions=actions,
            **{
                k: record[k]
                for k in ("reasons", "stats", "matrix", "retention", "cycles", "training")
            },
        )
    )
    scores = {}
    if (
        len(study.matrix) != 10
        or len(study.training) != 3
        or tuple(r.name for r in study.stats) != NAMES
    ):
        raise ValueError("incomplete standings")
    for row, (a, b, _) in zip(study.matrix, schedule()[::100], strict=True):
        if (
            (row.a, row.b) != (a, b)
            or min(row.wins, row.draws, row.losses) < 0
            or row.wins + row.losses + row.draws != 100
            or row.low > row.high
            or abs(row.left + row.right - (2 * row.wins + row.draws) / 100) > 1e-9
        ):
            raise ValueError("inconsistent support")
        scores[a, b] = (row.wins + 0.5 * row.draws) / 100
    reasons = []
    if study.matrix[0].high >= 0.5:
        reasons.append("confidence")
    if any(scores["G1", name] - scores["G2", name] > 0.1 + 1e-9 for name in NAMES[2:]):
        reasons.append("regression")
    if not retained({str(k): v for k, v in study.retention.items()}):
        reasons.append("retention")
    if reasons != study.reasons or bool(reasons) != (actions[0] == "retain"):
        raise ValueError("inconsistent gate")
    return study


def folders(root: Path) -> list[Path]:
    try:
        base = directory(root, "storage", "simulation", "league", create=False)
    except FileNotFoundError:
        return []
    rows = [
        directory(base, p.name, create=False)
        for p in base.iterdir()
        if re.fullmatch("[a-f0-9]{32}", p.name)
    ]
    if len(rows) > 8:
        raise Fault("output_mismatch", 409)
    return sorted(rows, key=lambda p: p.stat().st_mtime_ns, reverse=True)


def playback(folder: Path, index: int) -> DuelReplay:
    game = load_matches(folder)[index]
    frames = replay(game)
    result = []
    for tick, frame in enumerate(frames):
        result.append(
            [
                Position(
                    x=actor.pos[0],
                    y=actor.pos[1],
                    angle=actor.heading,
                    hp=actor.hp,
                    ammo=actor.ammo,
                    hold=frame.progress[side],
                    move=MOVES[game.moves[tick - 1][side]] if tick else "ready",
                    fired=tick > 0 and actor.ammo < frames[tick - 1].actors[side].ammo,
                )
                for side, actor in enumerate(frame.actors)
            ]
        )
    return DuelReplay.model_validate(
        dict(
            left=game.left,
            right=game.right,
            seed=game.seed,
            outcome=game.result,
            cause=game.cause,
            walls=field(game.seed).walls,
            frames=result,
        )
    )


ERRORS = (
    OSError,
    sqlite3.Error,
    ValueError,
    TypeError,
    IndexError,
    KeyError,
    Fault,
    RuntimeError,
    OverflowError,
)


def router(root: Path) -> APIRouter:
    api = APIRouter()

    @api.get("/arena")
    def archive() -> Archive:
        studies = []
        paths = folders(root)
        for folder in paths:
            try:
                studies.append(project(folder, validate_files(folder)))
            except ERRORS:
                continue
        return Archive(studies=studies, incomplete=len(paths) - len(studies))

    @api.get("/arena/{tag}/{index}")
    def match(tag: Tag, index: Annotated[int, Field(ge=0, lt=1000)]) -> DuelReplay:
        for folder in folders(root):
            try:
                record = validate_files(folder)
                if digest(record)[:16] == tag:
                    project(folder, record)
                    return playback(folder, index)
            except ERRORS:
                continue
        raise Fault("output_mismatch", 409)

    return api
