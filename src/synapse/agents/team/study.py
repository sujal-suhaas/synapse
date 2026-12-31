"""Deterministic schedule, paired estimates, and immutable study reader."""

import re
from pathlib import Path
from random import Random
from statistics import mean
from typing import Any

from synapse.agents.team import VERSION
from synapse.agents.team.trials import ARMS, Result
from synapse.datasets.artifacts import verify_inventory
from synapse.storage.files import directory
from synapse.storage.policy import latest, read

CONFIG = "configs/reinforcement/crosswind.json"
FILES = (
    "src/synapse/agents/team/__init__.py",
    "src/synapse/agents/team/trials.py",
    "src/synapse/agents/team/study.py",
    "src/synapse/simulation/team/__init__.py",
    "src/synapse/simulation/env/relay.py",
    "src/synapse/simulation/world/geometry.py",
    "src/synapse/simulation/world/scenario.py",
    "scripts/bench/teams.py",
    CONFIG,
    "uv.lock",
)
OUTPUTS = ("manifest.json", "report.json", *(arm.name + ".json" for arm in ARMS))
type Record = dict[str, Any]


def schedule(root: Path) -> list[tuple[int, int]]:
    spec = read(root / CONFIG)
    if spec != dict(
        version=VERSION,
        panels=[913000, 913100],
        pairs=25,
        candidate="shared",
        win_percent=55,
        friendly_percent=5,
        deadline_ms=62.5,
        budget_seconds=240,
    ):
        raise ValueError("unsupported protocol")
    return [
        (base + i, side) for base in spec["panels"] for i in range(spec["pairs"]) for side in (0, 1)
    ]


def retention(root: Path) -> list[int]:
    folder = latest(root, complete=True)
    names = tuple(f"level-{i}.json" for i in range(1, 9))
    verify_inventory(folder, names, read(folder / "gates.json"))
    blocked = []
    candidate = None
    for i, name in enumerate(names, 1):
        entry = read(folder / name)
        if entry["level"] != i or (i > 1 and entry["candidate"] != candidate):
            raise ValueError("inconsistent curriculum")
        candidate = entry["candidate"]
        if entry["reasons"] or entry["action"] != "evaluate":
            blocked.append(i)
    return blocked


def panel(rows: list[Result]) -> Record:
    wins = sum(r.outcome == 1 for r in rows)
    damage = sum(r.damage for r in rows)
    friendly = sum(r.friendly for r in rows)
    return dict(
        wins=wins,
        damage=damage,
        friendly=friendly,
        passed=len(rows) == 50 and wins >= 28 and damage > 0 and 20 * friendly <= damage,
    )


def comparison(rows: list[Result], base: list[Result]) -> tuple[float, float, float]:
    if len(rows) != 100 or [(r.seed, r.side) for r in rows] != [(r.seed, r.side) for r in base]:
        raise ValueError("unpaired lineup")
    changes = [int(r.outcome == 1) - int(b.outcome == 1) for r, b in zip(rows, base, strict=True)]
    pairs = [changes[i] + changes[i + 1] for i in range(0, 100, 2)]
    rng = Random(1301)
    draws = sorted(sum(rng.choices(pairs, k=50)) for _ in range(2000))
    return float(sum(pairs)), float(draws[49]), float(draws[1949])


def aggregate(name: str, rows: list[Result], base: list[Result]) -> Record:
    delta, low, high = comparison(rows, base)
    delays = [r.delay for r in rows if r.delay is not None]
    return dict(
        name=name,
        wins=sum(r.outcome == 1 for r in rows),
        draws=sum(r.outcome == 0 for r in rows),
        captures=sum(r.cause == "capture" and r.outcome == 1 for r in rows),
        west=sum(r.outcome == 1 and r.side == 0 for r in rows),
        shots=sum(r.shots for r in rows),
        hits=sum(r.damage for r in rows),
        friendly=sum(r.friendly for r in rows),
        sends=sum(r.sends for r in rows),
        entries=[sum(r.entered[i] for r in rows) for i in range(2)],
        deaths=[sum(r.deaths[i] for r in rows) for i in range(2)],
        credit=[round(mean(r.scores[i] for r in rows), 4) for i in range(2)],
        together=len(delays),
        delay=round(mean(delays), 2) if delays else None,
        delta=delta,
        low=low,
        high=high,
    )


def reasons(blocked: list[int], panels: list[Record], misses: int) -> list[str]:
    result = []
    if blocked:
        result.append("Earlier curriculum levels remain unqualified")
    if len(panels) != 2 or not all(p["passed"] for p in panels):
        result.append("Both 2v2 panels must meet win and friendly damage thresholds")
    if misses:
        result.append("Decision deadline exceeded")
    # This study cannot establish retention for another policy or larger-team capacity.
    result.append("Team policy retention and 5v5 capacity are unverified")
    return result


def find(root: Path) -> Path | None:
    try:
        base = directory(root, "storage", "simulation", "teams", create=False)
    except FileNotFoundError:
        return None
    folders = [
        directory(base, p.name, create=False)
        for p in base.iterdir()
        if re.fullmatch("[a-f0-9]{32}", p.name)
    ]
    complete = [p for p in folders if (p / "complete.json").is_file()]
    if not complete:
        return None
    folder = max(complete, key=lambda p: (p / "complete.json").stat().st_mtime_ns)
    verify_inventory(folder, OUTPUTS, read(folder / "complete.json"))
    verify_inventory(root, FILES, read(folder / "manifest.json")["files"])
    return folder
