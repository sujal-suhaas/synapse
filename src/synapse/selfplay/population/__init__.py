"""Immutable tables and deterministic selection within an explicit cohort."""

from dataclasses import dataclass
from hashlib import sha256
from random import Random
from typing import Any

from synapse.datasets.artifacts import encode
from synapse.selfplay.duel import MOVES, RULES, key
from synapse.simulation.env.relay import Observation

BUCKETS = ("recent", "older", "script", "random")
WEIGHTS = (40, 30, 20, 10)
CONTRACT = (RULES, "relay-observation-30-v1", "contact-goal-resources-v1", *MOVES, "outcome-v1")


def digest(value: object) -> str:
    return sha256(encode(value)).hexdigest()


@dataclass(frozen=True)
class Frozen:
    name: str
    bucket: str
    strategy: str
    choices: tuple[tuple[str, int], ...] = ()
    contract: tuple[str, ...] = CONTRACT
    evaluation: bool = False

    def __post_init__(self) -> None:
        if (
            self.contract != CONTRACT
            or self.bucket not in BUCKETS
            or not self.name
            or self.strategy not in ("table", "rush", "escort", "track", "left", "random")
            or self.strategy == "table"
            and not self.choices
            or len(dict(self.choices)) != len(self.choices)
            or any(
                len(k) != 10 or set(k) - set("01") or type(i) is not int or not 0 <= i < len(MOVES)
                for k, i in self.choices
            )
        ):
            raise ValueError("incompatible policy")

    def spec(self) -> dict[str, Any]:
        return dict(
            name=self.name,
            bucket=self.bucket,
            strategy=self.strategy,
            choices=self.choices,
            contract=self.contract,
            evaluation=self.evaluation,
        )

    def choose(self, o: Observation, rng: Random) -> int:
        if self.strategy == "random":
            return rng.randrange(len(MOVES))
        if self.strategy == "table":
            return dict(self.choices).get(key(o), 1)
        return MOVES.index(self.strategy)


@dataclass(frozen=True)
class Pool:
    members: tuple[Frozen, ...]
    weights: tuple[int, ...] = WEIGHTS

    def __post_init__(self) -> None:
        if (
            not self.members
            or len({m.name for m in self.members}) != len(self.members)
            or any(m.evaluation for m in self.members)
            or len(self.weights) != 4
            or any(type(n) is not int or n < 0 for n in self.weights)
            or not sum(self.mass())
        ):
            raise ValueError("no valid training mixture")

    def mass(self) -> tuple[int, ...]:
        return tuple(
            n if any(m.bucket == b for m in self.members) else 0
            for b, n in zip(BUCKETS, self.weights, strict=True)
        )

    def version(self) -> str:
        return digest([self.mass(), [p.spec() for p in self.members]])

    def draw(self, seed: int, cursor: int) -> tuple[Frozen, int, int]:
        if not 0 <= cursor < 10000 or not 0 <= seed < 10:
            raise ValueError("draw range")
        rng = Random(seed * 10000 + cursor)
        bucket = rng.choices(BUCKETS, weights=self.mass())[0]
        member = rng.choice([m for m in self.members if m.bucket == bucket])
        return member, rng.randrange(2), seed * 10000 + cursor


def training(history: tuple[Frozen, ...]) -> Pool:
    return Pool(
        (*history, Frozen("coach", "script", "escort"), Frozen("noise", "random", "random"))
    )


PANEL = (
    Frozen("Sprinter", "script", "rush", evaluation=True),
    Frozen("Anchor", "script", "track", evaluation=True),
    Frozen("Flanker", "script", "left", evaluation=True),
)
