"""Four simultaneous actors. World state is restricted to simulation and scoring."""

from dataclasses import dataclass, replace
from itertools import combinations
from math import dist, pi
from random import Random
from typing import NamedTuple

from synapse.agents.team import UNKNOWN, VERSION, Action, Contact, View
from synapse.simulation.env.relay import Actor, advance, bearing, pulse, validate, visible
from synapse.simulation.world.geometry import Point, circle_hit
from synapse.simulation.world.scenario import Scenario

SEATS = range(4)
PAIRS = tuple(combinations(SEATS, 2))


def arena(seed: int) -> Scenario:
    return Scenario(
        "crosswind",
        seed,
        False,
        ((11, 2, 16, 5), (11, 11, 16, 14)),
        (7.5, 8),
        (13.5, 8),
        (19.5, 8),
        ((13.5, 8),),
        cap=56,
        timeout=56,
        hold=8,
        version=VERSION,
    )


class Hit(NamedTuple):
    source: int
    target: int


@dataclass(frozen=True)
class World:
    players: tuple[Actor, ...]
    tick: int = 0
    holds: tuple[int, int] = (0, 0)
    result: int | None = None
    cause: str = "running"

    @property
    def active(self) -> tuple[int, ...]:
        return tuple(i for i in SEATS if self.players[i].hp and self.result is None)


@dataclass(frozen=True)
class Events:
    shots: tuple[int, ...]
    hits: tuple[Hit, ...]
    zone: tuple[int, ...]
    lost: tuple[int, ...]
    personal: tuple[float, ...]
    team: tuple[int, int]
    reward: tuple[float, ...]


def start(cfg: Scenario) -> World:
    rng = Random(cfg.seed)
    players = tuple(
        Actor(
            (
                (7.5 if i < 2 else 19.5) + rng.uniform(-0.6, 0.6),
                (6.5 if i % 2 == 0 else 9.5) + rng.uniform(-0.6, 0.6),
            ),
            (0.0, 0.0),
            (i // 2) * pi,
            cfg.health,
            cfg.ammo,
            0,
        )
        for i in SEATS
    )
    return World(players)


def view(cfg: Scenario, state: World, seat: int, bit: bool = False) -> View:
    if seat not in state.active:
        raise ValueError("inactive actor")
    actor = state.players[seat]

    def contact(p: Point) -> Contact:
        if not visible(cfg, actor, p):
            return UNKNOWN
        return True, dist(actor.pos, p), bearing(actor, p)

    def slot(i: int) -> Contact:
        a = state.players[i]
        return contact(a.pos) if a.hp else UNKNOWN

    a, b = sorted(
        (slot(i) for i in SEATS if i // 2 != seat // 2), key=lambda c: (not c[0], c[1], c[2])
    )
    return View(
        state.tick,
        contact(cfg.goal),
        slot(seat ^ 1),
        (a, b),
        actor.ammo > 0 and actor.cooldown <= 1,
        bit,
    )


def move(cfg: Scenario, state: World, commands: dict[int, Action]) -> list[Actor]:
    before = state.players
    moved = list(before)
    for i, action in commands.items():
        validate(action)
        moved[i] = advance(cfg, before[i], action, None)[0]
    # Recheck after stopping both participants. A third disc can hit a stopped disc.
    stopped: set[int] = set()
    while True:
        blocked: set[int] = set()
        for i, j in PAIRS:
            if not before[i].hp or not before[j].hp:
                continue
            p, q = before[i].pos, before[j].pos
            a, b = moved[i].pos, moved[j].pos
            delta = (a[0] - p[0] - b[0] + q[0], a[1] - p[1] - b[1] + q[1])
            if dist(p, q) < 2 * cfg.radius - 1e-9:
                raise ValueError("invalid overlap")
            if circle_hit(p, delta, q, 2 * cfg.radius) or dist(a, b) < 2 * cfg.radius - 1e-9:
                blocked.update((i, j))
        if not blocked:
            return moved
        if not blocked - stopped:
            raise ValueError("unresolved contact")
        for i in blocked:
            moved[i] = moved[i]._replace(pos=before[i].pos, velocity=(0.0, 0.0))
        stopped.update(blocked)


def step(cfg: Scenario, state: World, commands: dict[int, Action]) -> tuple[World, Events]:
    active = state.active
    if not active or set(commands) != set(active) or any(type(k) is not int for k in commands):
        raise ValueError("incomplete or closed roster")
    actors = move(cfg, state, commands)
    shots = []
    hits = []
    for i in active:
        a, fired = pulse(actors[i], bool(commands[i][3]), cfg.cooldown)
        actors[i] = a
        if not fired:
            continue
        shots.append(i)
        targets = [
            (dist(a.pos, actors[j].pos), j)
            for j in active
            if i != j and visible(cfg, a, actors[j].pos) and abs(bearing(a, actors[j].pos)) <= 0.24
        ]
        if targets:
            hits.append(Hit(i, min(targets)[1]))
    lost = []
    for i in active:
        hp = max(0, actors[i].hp - sum(h.target == i for h in hits))
        if not hp:
            lost.append(i)
        actors[i] = actors[i]._replace(hp=hp)
    zone = tuple(
        i for i in active if actors[i].hp and dist(actors[i].pos, cfg.goal) <= cfg.goal_radius
    )

    def held(side: int) -> int:
        return state.holds[side] + 1 if any(i // 2 == side for i in zone) else 0

    holds = (held(0), held(1))
    tick = state.tick + 1
    alive = [any(a.hp for a in actors[k : k + 2]) for k in (0, 2)]
    outcome = None
    cause = "running"
    if not all(alive):
        outcome = int(alive[0]) - int(alive[1])
        cause = "elimination"
    elif max(holds) >= cfg.hold:
        outcome = int(holds[0] >= cfg.hold) - int(holds[1] >= cfg.hold)
        cause = "capture"
    elif tick >= cfg.timeout:
        outcome = 0
        cause = "timeout"
    game = World(tuple(actors), tick, holds, outcome, cause)
    team = (outcome or 0, -(outcome or 0))
    personal = [0.0] * 4
    reward = [0.0] * 4
    for h in hits:
        personal[h.source] += 1 if h.source // 2 != h.target // 2 else -1
    for i in zone:
        personal[i] += 0.1
    for i in active:
        n = sum(j // 2 == i // 2 for j in active)
        reward[i] = (0.75 * team[i // 2] + 0.25 * personal[i]) / n
    return game, Events(
        tuple(shots), tuple(hits), zone, tuple(lost), tuple(personal), team, tuple(reward)
    )


def disconnect(state: World, seat: int) -> World:
    if seat not in state.active:
        raise ValueError("inactive actor")
    players = list(state.players)
    players[seat] = players[seat]._replace(hp=0)
    over = not players[seat ^ 1].hp
    return replace(
        state,
        players=tuple(players),
        result=(1 if seat >= 2 else -1) if over else None,
        cause="disconnect" if over else "running",
    )
