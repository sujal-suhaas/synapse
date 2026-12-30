"""Read the most recent complete Phase 8 comparison, without opening a tensor runtime."""

import json
import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from synapse.core.jobs.domain import Fault
from synapse.core.resources import Refused
from synapse.datasets.artifacts import checksum
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory, inspect_file
from synapse.training.store import permission


class ErrorSlice(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False, extra="forbid")
    n: int = Field(ge=0)
    mae: float | None = Field(ge=0)
    bias: float | None


class BehaviorScore(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False, extra="forbid")
    windows: int = Field(gt=0)
    movement_n: int = Field(gt=0)
    distance: float = Field(ge=0)
    speed: ErrorSlice
    slow: ErrorSlice
    moving: ErrorSlice


class Trial(BehaviorScore):
    arm: Literal["separate", "shared", "specialist"]
    seed: Literal[17, 41, 73]
    steps: int = Field(gt=0)
    seconds: float = Field(gt=0)
    p95_ms: float = Field(gt=0)
    rss: int = Field(gt=0)
    parameters: int = Field(gt=0)


class BehaviorFold(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)
    held: Literal[0, 1, 2, 3]
    controls: dict[Literal["median", "persistence"], BehaviorScore]
    scores: list[Trial] = Field(min_length=9, max_length=9)
    passed: bool
    speed_delta: float
    movement_delta: float
    sharing_speed_delta: float
    sharing_movement_delta: float


class BehaviorStudy(BaseModel):
    version: str = Field(pattern="^[0-9a-f]{12}$")
    folds: list[BehaviorFold] = Field(min_length=4, max_length=4)
    retain: bool
    bounded: bool


def behavior(book: Catalog) -> BehaviorStudy | None:
    try:
        root = directory(book.root, "checkpoints", "behavior-v1", create=False)
        files = [p for p in root.iterdir() if re.fullmatch("[0-9a-f]{64}\\.json", p.name)]
        if not files:
            return None
        bound = permission(book, "mirage")
        file = max(files, key=lambda p: p.lstat().st_mtime_ns)
        inspect_file(file, limit=512_000)
        if checksum(file) != file.stem:
            return None
        doc = json.loads(file.read_bytes())
        if (
            doc["schema"] != 1
            or doc["permit"] != bound
            or not re.fullmatch("[0-9a-f]{32}", doc["id"])
        ):
            return None
        folder = directory(root, doc["id"], create=False)
        for name in ("audit", "manifest"):
            path = folder / (name + ".json")
            inspect_file(path, limit=512_000)
            if checksum(path) != doc[name]:
                return None
        decision = doc["decision"]
        folds = []
        for expected, fold, delta in zip(
            (3, 0, 1, 2), doc["folds"], decision["deltas"], strict=True
        ):
            if expected != fold["held"] or expected != delta["held"]:
                return None
            item = BehaviorFold.model_validate({**fold, **delta})
            if (
                set(item.controls) != {"median", "persistence"}
                or len({(s.arm, s.seed) for s in item.scores}) != 9
            ):
                return None
            scores = [*item.scores, *item.controls.values()]
            if len(
                {(s.windows, s.speed.n, s.movement_n, s.moving.n, s.slow.n) for s in scores}
            ) != 1 or any(
                s.speed.n != s.moving.n + s.slow.n
                or not 0 < s.speed.n <= s.windows
                or s.movement_n > s.windows
                for s in scores
            ):
                return None
            folds.append(item)
        if permission(book, "mirage") != bound:
            return None
        return BehaviorStudy(
            version=file.stem[:12],
            folds=folds,
            retain=decision["retain"],
            bounded=decision["bounded"],
        )
    except (
        Fault,
        Refused,
        OSError,
        KeyError,
        ValueError,
        TypeError,
        OverflowError,
        RecursionError,
    ):
        return None
