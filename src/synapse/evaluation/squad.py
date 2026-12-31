"""Admission, resource checks and two fixed-team panels for Rally."""

from dataclasses import asdict
from hashlib import sha256
from math import dist
from pathlib import Path
from random import Random
from time import perf_counter_ns

from synapse.agents.lanes import HISTORY, Lane
from synapse.agents.team import Controller, accept
from synapse.datasets.artifacts import checksum, encode, verify_inventory
from synapse.evaluation.rally import Check, Report
from synapse.reinforcement.curriculum import interval, score
from synapse.reinforcement.curriculum.trials import Trial
from synapse.simulation.squad import start, step, view
from synapse.simulation.team import arena
from synapse.storage.policy import read

ZONES = (3.0, 2.0, 1.15, 2.0, 3.0)
LOCKED = ("press", "guard", "press", "guard", "press")
BASES = (944000, 944100)
LIMIT = 62500000


def prerequisite(root: Path, folder: Path, files: tuple[str, ...]) -> str:
    names = ("manifest.json", "summary.json", *(f"level-{i}.json" for i in range(1, 10)))
    verify_inventory(folder, names, read(folder / "complete.json"))
    manifest = read(folder / "manifest.json")
    verify_inventory(root, files, manifest["files"])
    if (
        manifest["profile"] != "rally-1"
        or manifest["panels"] != [937000, 937100]
        or read(folder / "summary.json")["level"] != 9
    ):
        raise ValueError("missing qualification")
    for level in range(1, 9):
        record = read(folder / f"level-{level}.json")
        if record["level"] != level or len(record["panels"]) != 2 or not record["passed"]:
            raise ValueError("invalid retention")
        for i, p in enumerate(record["panels"]):
            actual = score(level, i, [Trial(**t) for t in p["trials"]])
            if actual.reasons or encode(asdict(actual)) != encode(p["summary"]):
                raise ValueError("failed individual gate")
    team = read(folder / "level-9.json")
    if team["retained"] != list(range(1, 9)):
        raise ValueError("missing retention")
    for base, p in zip(manifest["panels"], team["panels"], strict=True):
        games = p["games"]
        expected = [(base + i, s) for i in range(25) for s in (0, 1)]
        if [(g["seed"], g["side"]) for g in games] != expected:
            raise ValueError("invalid team schedule")
        wins = sum(g["outcome"] == 1 for g in games)
        damage = sum(g["damage"] for g in games)
        friendly = sum(g["friendly"] for g in games)
        if (
            not p["passed"]
            or wins < 28
            or damage <= 0
            or 20 * friendly > damage
            or p["max_ns"] > LIMIT
        ):
            raise ValueError("failed team gate")
    return checksum(folder / "complete.json")


def game(
    seed: int, side: int, reverse: bool, times: list[int], opponent: str | None = None
) -> Report:
    if side not in (0, 1):
        raise ValueError("side")
    cfg = arena(seed)
    state = start(cfg)
    locked = {i: Controller(LOCKED[i % 5], False) for i in state.active if i // 5 != side}
    lanes = {
        i: Lane(
            (i % 5 - 2) * (1 - 2 * (i // 5)), "distance" if i // 5 == side else opponent or "shared"
        )
        for i in state.active
    }
    first: list[int | None] = [None] * 5
    reward = [0.0] * 5
    audit = sha256()
    damage = friendly = shots = 0
    while state.result is None:
        before = perf_counter_ns()
        commands = {}
        for i in state.active[::-1] if reverse else state.active:
            obs = view(cfg, state, i)
            commands[i] = (
                lanes[i].decide(obs)
                if i // 5 == side or opponent is not None
                else accept(locked[i].decide(obs), state.tick)
            )
        state, events = step(cfg, state, commands)
        for j, radius in enumerate(ZONES):
            seat = side * 5 + j
            actor = state.players[seat]
            reward[j] += events.reward[seat]
            if first[j] is None and actor.hp and dist(actor.pos, cfg.goal) <= radius:
                first[j] = state.tick
        shots += sum(i // 5 == side for i in events.shots)
        for h in events.hits:
            if h.source // 5 == side:
                damage += 1
                friendly += int(h.target // 5 == side)
        audit.update(
            encode(
                [
                    sorted(commands.items()),
                    state.players,
                    state.holds,
                    asdict(events),
                    state.result,
                    state.cause,
                ]
            )
        )
        times.append(perf_counter_ns() - before)
    return dict(
        seed=seed,
        side=side,
        outcome=state.result * (1 - 2 * side),
        cause=state.cause,
        first=first,
        ticks=state.tick,
        reward=reward,
        shots=shots,
        damage=damage,
        friendly=friendly,
        deaths=[not state.players[side * 5 + j].hp for j in range(5)],
        digest=audit.hexdigest(),
    )


def capacity(check: Check) -> Report:
    check()
    game(938000, 0, False, [])
    times: list[int] = []
    games = []
    for seed in range(938001, 938004):
        check()
        games.append(game(seed, seed % 2, False, times))
    return dict(
        games=games,
        ticks=len(times),
        mean_ns=sum(times) / len(times),
        max_ns=max(times),
        passed=max(times) <= LIMIT,
    )


def summarize(games: list[Report], times: list[int], base: int, pairs: int = 25) -> Report:
    if pairs not in (25, 100):
        raise ValueError("panel size")
    size = 2 * pairs
    if [(g["seed"], g["side"]) for g in games] != [
        (base + i, s) for i in range(pairs) for s in (0, 1)
    ]:
        raise ValueError("incomplete schedule")
    counts = [sum(g["first"][i] is not None for g in games) for i in range(5)]
    wins = sum(g["outcome"] == 1 for g in games)
    return dict(
        games=games,
        participation=counts,
        participation_bounds=[interval(n, size) for n in counts],
        wins=wins,
        bounds=interval(wins, size),
        draws=sum(g["outcome"] == 0 for g in games),
        by_side=[sum(g["outcome"] == 1 for g in games[i::2]) for i in (0, 1)],
        damage=sum(g["damage"] for g in games),
        friendly=sum(g["friendly"] for g in games),
        captures=sum(g["outcome"] == 1 and g["cause"] == "capture" for g in games),
        ticks=len(times),
        max_ns=max(times),
        passed=wins * 100 >= 55 * size and min(counts) * 100 >= 45 * size and max(times) <= LIMIT,
    )


def panel(base: int, check: Check, opponent: str | None = None) -> Report:
    games = []
    times: list[int] = []
    pairs = 100 if opponent is None else 25
    for seed in range(base, base + pairs):
        for side in (0, 1):
            check()
            row = game(seed, side, False, times, opponent)
            if row != game(seed, side, True, [], opponent):
                raise ValueError("order changed replay")
            games.append(row)
    return summarize(games, times, base, pairs)


def historical(base: int, check: Check) -> Report:
    strata = {}
    for i, version in enumerate(HISTORY):
        row = panel(base + 100 * i, check, version)
        row.pop("passed")
        row["score"] = (row["wins"] + 0.5 * row["draws"]) / 50
        strata[version] = row
    scores = [row["score"] for row in strata.values()]
    overall = sum(row["wins"] + 0.5 * row["draws"] for row in strata.values()) / (50 * len(scores))
    rng = Random(base)
    paired = []
    for row in strata.values():
        values = [(1 + g["outcome"]) / 2 for g in row["games"]]
        paired.append([a + b for a, b in zip(values[::2], values[1::2], strict=True)])
    draws = sorted(
        sum(sum(rng.choices(v, k=25)) for v in paired) / (50 * len(scores)) for _ in range(2000)
    )
    return dict(
        opponents=strata,
        score_bounds=[draws[49], draws[1949]],
        score=overall,
        passed=overall >= 0.55
        and min(scores) >= 0.4
        and all(row["max_ns"] <= LIMIT for row in strata.values()),
    )
