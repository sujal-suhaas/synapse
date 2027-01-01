"""Single-use, matched layout probes for a frozen scripted squad."""

from dataclasses import asdict, replace
from hashlib import sha256
from random import Random
from time import perf_counter_ns

from synapse.agents.lanes import Lane
from synapse.agents.team import Controller, accept
from synapse.datasets.artifacts import encode
from synapse.evaluation.rally import Check, Report
from synapse.evaluation.squad import LIMIT, LOCKED
from synapse.reinforcement.curriculum import interval
from synapse.simulation.squad import start, step, view
from synapse.simulation.team import arena
from synapse.simulation.world.scenario import Scenario

BASES = (949000, 950000)


def layout(seed: int, family: int) -> Scenario:
    cfg = arena(seed)
    if family == 0:
        return cfg
    if family not in (-1, 1):
        raise ValueError("layout family")
    rng = Random(seed + 19001)
    # Vary cover depth, footprint and objective, keeping the two spawns fixed.
    y = 8 + family * rng.uniform(0.35, 0.95)
    goal = (13.5 + rng.uniform(-0.4, 0.4), y)
    x = 13.5 + rng.uniform(-1.0, 1.0)
    low = 5.3 + family * 0.4 + rng.uniform(-0.25, 0.25)
    high = 10.7 + family * 0.4 + rng.uniform(-0.25, 0.25)
    # Independent depths for each barrier and a longitudinal objective shift.
    near = rng.uniform(1.25, 1.75)
    far = rng.uniform(2.75, 3.25)
    # Shift the second barrier independently along the approach.
    opposite = 27.0 - x + rng.uniform(-0.5, 0.5)
    return replace(
        cfg,
        goal=goal,
        route=(goal,),
        walls=((x - near, 1.0, x + near, low), (opposite - far, high, opposite + far, 15.0)),
    )


def play(cfg: Scenario, side: int, reverse: bool, times: list[int]) -> Report:
    if side not in (0, 1):
        raise ValueError("side")
    state = start(cfg)
    own = {i: Lane((i % 5 - 2) * (1 - 2 * side)) for i in state.active if i // 5 == side}
    other = {i: Controller(LOCKED[i % 5], False) for i in state.active if i // 5 != side}
    audit = sha256()
    while state.result is None:
        before = perf_counter_ns()
        commands = {}
        for i in state.active[::-1] if reverse else state.active:
            obs = view(cfg, state, i)
            commands[i] = (
                own[i].decide(obs) if i in own else accept(other[i].decide(obs), state.tick)
            )
        state, events = step(cfg, state, commands)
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
        seed=cfg.seed,
        side=side,
        outcome=state.result * (1 - 2 * side),
        ticks=state.tick,
        cause=state.cause,
        digest=audit.hexdigest(),
    )


def compare(base: int, known: list[Report], fresh: list[Report], times: list[int]) -> Report:
    schedule = [(base + i, side) for i in range(25) for side in (0, 1)]
    for rows in (known, fresh):
        if [(r["seed"], r["side"]) for r in rows] != schedule or any(
            r["outcome"] not in (-1, 0, 1) for r in rows
        ):
            raise ValueError("invalid schedule")
    familiar = sum(g["outcome"] == 1 for g in known)
    wins = sum(g["outcome"] == 1 for g in fresh)
    changes = [
        int(b["outcome"] == 1) - int(a["outcome"] == 1) for a, b in zip(known, fresh, strict=True)
    ]
    pairs = [a + b for a, b in zip(changes[::2], changes[1::2], strict=True)]
    rng = Random(base)
    draws = sorted(sum(rng.choices(pairs, k=25)) / 50 for _ in range(2000))
    return dict(
        familiar=familiar,
        wins=wins,
        change=(wins - familiar) / 50,
        bounds=interval(wins, 50),
        change_bounds=[draws[49], draws[1949]],
        max_ns=max(times),
        ticks=len(times),
        passed=wins >= 30 and familiar - wins <= 5 and max(times) <= LIMIT,
    )


def evaluate(base: int, family: int, check: Check) -> Report:
    known: list[Report] = []
    fresh: list[Report] = []
    times: list[int] = []
    for seed in range(base, base + 25):
        for side in (0, 1):
            check()
            for k, rows in ((0, known), (family, fresh)):
                cfg = layout(seed, k)
                row = play(cfg, side, False, times)
                if row != play(cfg, side, True, []):
                    raise ValueError("changed trace")
                rows.append(row)
    return dict(known=known, fresh=fresh, summary=compare(base, known, fresh, times))
