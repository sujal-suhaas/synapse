"""One learner. Episode boundaries double as exact recovery points."""

from dataclasses import dataclass, field
from random import Random
from typing import Any

from synapse.selfplay.duel import MOVES, control, key, start, step
from synapse.selfplay.duel import field as arena
from synapse.selfplay.population import Frozen, Pool, digest

BLOCK = 32
ROUNDS = 128


@dataclass
class Round:
    generation: int
    pool: Pool
    q: dict[str, list[float]] = field(default_factory=dict)
    draws: list[dict[str, Any]] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.generation not in (0, 1, 2):
            raise ValueError("unknown generation")
        self.binding = self.pool.version()

    def episode(self) -> None:
        cursor = len(self.draws)
        if cursor >= ROUNDS or self.binding != self.pool.version():
            raise ValueError("budget or opponent changed")
        opponent, side, seed = self.pool.draw(self.generation + 1, cursor)
        cfg = arena(seed)
        state = start(cfg)
        rng = Random(seed + 100000)
        foe = Random(seed + 200000)
        epsilon = 0.35 - 0.25 * cursor / ROUNDS
        while state.result is None:
            o = state.view(cfg, side)
            rival = state.view(cfg, 1 - side)
            row = self.q.setdefault(key(o), [0.0] * len(MOVES))
            move = rng.randrange(len(MOVES)) if rng.random() < epsilon else row.index(max(row))
            own = control(o, move)
            other = control(rival, opponent.choose(rival, foe))
            state = step(cfg, state, (other, own) if side else (own, other))
            target = (
                state.result * (1 - 2 * side)
                if state.result is not None
                else 0.98 * max(self.q.get(key(state.view(cfg, side)), [0.0]))
            )
            row[move] += 0.25 * (target - row[move])
        self.draws.append(
            dict(
                seed=seed,
                side=side,
                opponent=opponent.name,
                bucket=opponent.bucket,
                result=state.result * (1 - 2 * side),
                steps=state.tick,
            )
        )

    def snapshot(self) -> dict[str, Any]:
        if self.binding != self.pool.version():
            raise ValueError("opponent changed")
        return dict(
            generation=self.generation,
            pool=self.binding,
            mass=self.pool.mass(),
            cursor=len(self.draws),
            draws=list(self.draws),
            q={k: list(v) for k, v in self.q.items()},
        )

    @classmethod
    def restore(cls, pool: Pool, data: dict[str, Any], expected: str) -> "Round":
        if (
            digest(data) != expected
            or pool.version() != data["pool"]
            or len(data["draws"]) != data["cursor"]
        ):
            raise ValueError("unverified round")
        restored = cls(
            data["generation"],
            pool,
            {k: list(v) for k, v in data["q"].items()},
            list(data["draws"]),
        )
        if digest(restored.snapshot()) != expected:
            raise ValueError("round mismatch")
        return restored

    def freeze(self, bucket: str = "recent") -> Frozen:
        if len(self.draws) != ROUNDS or self.pool.version() != self.binding:
            raise ValueError("unfinished round")
        return Frozen(
            f"G{self.generation}",
            bucket,
            "table",
            tuple(sorted((k, row.index(max(row))) for k, row in self.q.items())),
        )
