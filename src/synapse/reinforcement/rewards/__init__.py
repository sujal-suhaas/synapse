"""Integer hundredths of one point. A ledger belongs to exactly one episode."""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import NamedTuple

from synapse.simulation.env.relay import Event, State

POSITIVE = ("victory", "objective", "elimination", "assist", "dealt")
NEGATIVE = ("defeat", "death", "received", "friendly")
NAMES = POSITIVE + NEGATIVE


@dataclass(frozen=True)
class Weights:
    values: tuple[int, ...]

    def __post_init__(self) -> None:
        if type(self.values) is not tuple or len(self.values) != len(NAMES):
            raise ValueError("component count")
        for name, value in zip(NAMES, self.values, strict=True):
            if (
                type(value) is not int
                or abs(value) > 100000
                or (value < 0 if name in POSITIVE else value > 0)
            ):
                raise ValueError("invalid weight")

    @classmethod
    def read(cls, root: Path, mode: str = "full") -> "Weights":
        data = json.loads((root / "configs/reinforcement/relay.json").read_bytes())
        if set(data) != set(NAMES):
            raise ValueError("unknown reward configuration")
        enabled = {
            "full": NAMES,
            "outcome": ("victory", "defeat"),
            "no_damage": tuple(k for k in NAMES if k not in ("dealt", "received")),
        }
        if mode not in enabled:
            raise ValueError("unknown reward mode")
        return cls(tuple(data[k] if k in enabled[mode] else 0 for k in NAMES))


class Credit(NamedTuple):
    event: str
    kind: str
    units: int
    cents: int


def damage(before: int, after: int, friendly: bool = False) -> dict[str, int]:
    if not 0 <= after <= before:
        raise ValueError("invalid health delta")
    if before == after:
        return {}
    if friendly:
        return {"friendly": before - after}
    return {"dealt": before - after, "elimination": int(after == 0)}


class Ledger:
    def __init__(self, weights: Weights, start: State):
        self._weights = weights
        self._last = start
        self.entries: list[Credit] = []

    def record(self, state: State, events: tuple[Event, ...]) -> int:
        prev = self._last
        if prev.outcome != "running" or state.step != prev.step + 1:
            raise ValueError("closed or out of order")
        by_kind = {e.kind: e.id for e in events}
        if len(by_kind) != len(events) or any(
            e.id != f"{state.step}.{i}" for i, e in enumerate(events)
        ):
            raise ValueError("duplicate or invalid event")
        credits: dict[str, dict[str, int]] = {}
        hit = damage(prev.guard.hp, state.guard.hp)
        if hit:
            credits["sentry hit"] = hit
        if not 0 <= state.runner.hp <= prev.runner.hp:
            raise ValueError("invalid runner health")
        if state.runner.hp < prev.runner.hp:
            credits["damage"] = {
                "received": prev.runner.hp - state.runner.hp,
                "death": int(not state.runner.hp),
            }
        terminal = {
            "captured": {"victory": 1, "objective": 1},
            "defeat": {"defeat": 1},
            "timeout": {},
            "truncated": {},
        }
        if state.outcome != "running":
            if state.outcome not in terminal:
                raise ValueError("unknown outcome")
            credits[state.outcome] = terminal[state.outcome]
        if (state.outcome == "defeat") != (state.runner.hp == 0) or set(credits) != set(by_kind) - {
            "contact",
            "pulse",
            "relay entered",
            "relay lost",
        }:
            raise ValueError("inconsistent attribution")
        weights = dict(zip(NAMES, self._weights.values, strict=True))
        rows = [
            Credit(by_kind[event], k, n, n * weights[k])
            for event, items in credits.items()
            for k, n in items.items()
            if n
        ]
        self.entries.extend(rows)
        self._last = state
        return sum(row.cents for row in rows)
