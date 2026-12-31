"""Admission, resource checks and two fixed-team panels for Rally."""

from dataclasses import asdict
from hashlib import sha256
from math import dist
from pathlib import Path
from time import perf_counter_ns

from synapse.agents.rally import pair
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
BASES = (939000, 939100)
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


def game(seed: int, side: int, reverse: bool, times: list[int]) -> Report:
    if side not in (0, 1):
        raise ValueError("side")
    cfg = arena(seed)
    state = start(cfg)
    locked = {i: Controller(LOCKED[i % 5], False) for i in state.active if i // 5 != side}
    first: list[int | None] = [None] * 5
    reward = [0.0] * 5
    audit = sha256()
    damage = friendly = shots = 0
    while state.result is None:
        before = perf_counter_ns()
        commands = {}
        for i in state.active[::-1] if reverse else state.active:
            obs = view(cfg, state, i)
            commands[i] = pair(obs) if i // 5 == side else accept(locked[i].decide(obs), state.tick)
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


def summarize(games: list[Report], times: list[int], base: int) -> Report:
    if [(g["seed"], g["side"]) for g in games] != [
        (base + i, s) for i in range(25) for s in (0, 1)
    ]:
        raise ValueError("incomplete schedule")
    counts = [sum(g["first"][i] is not None for g in games) for i in range(5)]
    wins = sum(g["outcome"] == 1 for g in games)
    return dict(
        games=games,
        participation=counts,
        participation_bounds=[interval(n, 50) for n in counts],
        wins=wins,
        bounds=interval(wins, 50),
        draws=sum(g["outcome"] == 0 for g in games),
        by_side=[sum(g["outcome"] == 1 for g in games[i::2]) for i in (0, 1)],
        damage=sum(g["damage"] for g in games),
        friendly=sum(g["friendly"] for g in games),
        captures=sum(g["outcome"] == 1 and g["cause"] == "capture" for g in games),
        ticks=len(times),
        max_ns=max(times),
        passed=wins >= 28 and min(counts) >= 23 and max(times) <= LIMIT,
    )


def panel(base: int, check: Check) -> Report:
    games = []
    times: list[int] = []
    for seed in range(base, base + 25):
        for side in (0, 1):
            check()
            row = game(seed, side, False, times)
            if row != game(seed, side, True, []):
                raise ValueError("order changed replay")
            games.append(row)
    return summarize(games, times, base)
