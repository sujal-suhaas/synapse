"""Sequential checks for a single frozen scripted controller. No inherited passes."""

from collections.abc import Callable
from dataclasses import asdict
from hashlib import sha256
from time import perf_counter_ns
from typing import Any

from synapse.agents.rally import Mission, pair, solo
from synapse.agents.team import Controller, accept
from synapse.datasets.artifacts import encode
from synapse.reinforcement.curriculum import interval, score, seeds
from synapse.reinforcement.curriculum.trials import Trial, play
from synapse.simulation.team import arena, start, step, view

type Report = dict[str, Any]
type Check = Callable[[], None]


def mission(level: int) -> Mission:
    if level in (3, 4):
        return "observe"
    if level in (5, 7):
        return "clear"
    if level in (1, 2, 6, 8):
        return "capture"
    raise ValueError("unknown gate")


def single(level: int, seed: int) -> Trial:
    task = mission(level)
    return play(level, seed, lambda obs: solo(obs, task))


def solo_panel(level: int, check: Check) -> Report:
    panels: list[Report] = []
    for index in range(2):
        rows = []
        for seed in seeds(level, index):
            check()
            rows.append(single(level, seed))
        panels.append(
            dict(summary=asdict(score(level, index, rows)), trials=[asdict(r) for r in rows])
        )
    return dict(level=level, panels=panels, passed=all(not p["summary"]["reasons"] for p in panels))


def duel(seed: int, side: int, reverse: bool, durations: list[int]) -> Report:
    if side not in (0, 1):
        raise ValueError("side")
    cfg = arena(seed)
    state = start(cfg)
    opponents = {
        i: Controller(("press", "guard")[i % 2], bool(i % 2))
        for i in state.active
        if i // 2 != side
    }
    audit = sha256()
    damage = friendly = 0
    first: list[int | None] = [None, None]
    reward = [0.0, 0.0]
    shots = 0
    while state.result is None:
        commands = {}
        for seat in state.active[::-1] if reverse else state.active:
            local = view(cfg, state, seat)
            if seat // 2 == side:
                before = perf_counter_ns()
                commands[seat] = pair(local)
                durations.append(perf_counter_ns() - before)
            else:
                commands[seat] = accept(opponents[seat].decide(local), state.tick)
        state, events = step(cfg, state, commands)
        for h in events.hits:
            if h.source // 2 == side:
                damage += 1
                friendly += int(h.target // 2 == side)
        shots += sum(i // 2 == side for i in events.shots)
        for index in (0, 1):
            actor = side * 2 + index
            reward[index] += events.reward[actor]
            if first[index] is None and actor in events.zone:
                first[index] = state.tick
        audit.update(
            encode(
                [
                    sorted(commands.items()),
                    state.players,
                    state.holds,
                    events.hits,
                    events.zone,
                    events.shots,
                    events.lost,
                    events.reward,
                    state.result,
                    state.cause,
                ]
            )
        )
    return dict(
        seed=seed,
        side=side,
        outcome=state.result * (1 - 2 * side),
        cause=state.cause,
        damage=damage,
        friendly=friendly,
        first_entry=first,
        reward=reward,
        ticks=state.tick,
        shots=shots,
        deaths=[not state.players[2 * side + i].hp for i in (0, 1)],
        digest=audit.hexdigest(),
    )


def team_panel(base: int, check: Check) -> Report:
    games = []
    times: list[int] = []
    for seed in range(base, base + 25):
        for side in (0, 1):
            check()
            game = duel(seed, side, False, times)
            if game != duel(seed, side, True, []):
                raise ValueError("actor order changed outcome")
            games.append(game)
    wins = sum(g["outcome"] == 1 for g in games)
    damage = sum(g["damage"] for g in games)
    friendly = sum(g["friendly"] for g in games)
    passed = wins >= 28 and damage > 0 and friendly * 20 <= damage and max(times) <= 62500000
    return dict(
        games=games,
        wins=wins,
        bounds=interval(wins, len(games)),
        draws=sum(g["outcome"] == 0 for g in games),
        objective_wins=sum(g["outcome"] == 1 and g["cause"] == "capture" for g in games),
        sides=[sum(g["outcome"] == 1 for g in games[i::2]) for i in (0, 1)],
        damage=damage,
        friendly=friendly,
        calls=len(times),
        max_ns=max(times),
        passed=passed,
    )


def assess(check: Check, save: Callable[[str, Report], None]) -> int:
    retained = []
    for level in range(1, 9):
        result = solo_panel(level, check)
        save(f"level-{level}", result)
        if not result["passed"]:
            return level - 1
        retained.append(result)
    # Fixed, stateless policy throughout. Repeat all earlier scenarios before scaling.
    for result in retained:
        if solo_panel(result["level"], check) != result:
            raise ValueError("retention mismatch")
    panels = [team_panel(base, check) for base in (937000, 937100)]
    save("level-9", dict(panels=panels, retained=list(range(1, 9))))
    return 9 if all(p["passed"] for p in panels) else 8
