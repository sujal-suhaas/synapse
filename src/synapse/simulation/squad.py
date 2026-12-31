"""Ten-seat Relay with the same local interface as two-seat teams."""

from dataclasses import dataclass
from itertools import combinations
from math import dist, pi
from random import Random

from synapse.agents.team import UNKNOWN, Action, Contact, View
from synapse.simulation.env.relay import Actor, advance, bearing, pulse, validate, visible
from synapse.simulation.team import Events, Hit
from synapse.simulation.world.geometry import Point, circle_hit
from synapse.simulation.world.scenario import Scenario

SEATS = tuple(range(10))


@dataclass(frozen=True)
class Squad:
    players: tuple[Actor, ...]
    tick: int = 0
    holds: tuple[int, int] = (0, 0)
    result: int | None = None
    cause: str = "running"

    @property
    def active(self) -> tuple[int, ...]:
        return tuple(i for i in SEATS if self.result is None and self.players[i].hp)


def start(cfg: Scenario) -> Squad:
    rng = Random(cfg.seed)

    def actor(i: int) -> Actor:
        x = (7.5 if i < 5 else 19.5) + rng.uniform(-0.4, 0.4)
        y = 8 + (i % 5 - 2) * 1.2 + rng.uniform(-0.12, 0.12)
        return Actor((x, y), (0.0, 0.0), (i // 5) * pi, cfg.health, cfg.ammo, 0)

    return Squad(tuple(actor(i) for i in SEATS))


def view(cfg: Scenario, state: Squad, seat: int) -> View:
    if seat not in state.active:
        raise ValueError("inactive actor")
    a = state.players[seat]

    def contact(point: Point) -> Contact:
        if not visible(cfg, a, point):
            return UNKNOWN
        return True, dist(a.pos, point), bearing(a, point)

    nearby: list[Contact] = []
    other: list[Contact] = []
    for j in state.active:
        if j == seat:
            continue
        c = contact(state.players[j].pos)
        if c[0]:
            (nearby if j // 5 == seat // 5 else other).append(c)
    enemies = sorted(other) + [UNKNOWN, UNKNOWN]
    return View(
        state.tick,
        contact(cfg.goal),
        min(nearby, default=UNKNOWN),
        (enemies[0], enemies[1]),
        a.ammo > 0 and a.cooldown <= 1,
    )


def move(cfg: Scenario, state: Squad, commands: dict[int, Action]) -> list[Actor]:
    moved = list(state.players)
    for i, command in commands.items():
        validate(command)
        moved[i] = advance(cfg, state.players[i], command, None)[0]
    stopped: set[int] = set()
    pairs = tuple(combinations(state.active, 2))
    while True:
        blocked: set[int] = set()
        for i, j in pairs:
            p, q = state.players[i].pos, state.players[j].pos
            a, b = moved[i].pos, moved[j].pos
            if dist(p, q) < 2 * cfg.radius - 1e-9:
                raise ValueError("overlap")
            delta = (a[0] - p[0] - b[0] + q[0], a[1] - p[1] - b[1] + q[1])
            if circle_hit(p, delta, q, 2 * cfg.radius) or dist(a, b) < 2 * cfg.radius - 1e-9:
                blocked.update((i, j))
        if not blocked:
            return moved
        if blocked <= stopped:
            raise ValueError("unresolved contact")
        for i in blocked:
            moved[i] = moved[i]._replace(pos=state.players[i].pos, velocity=(0.0, 0.0))
        stopped.update(blocked)


def step(cfg: Scenario, state: Squad, commands: dict[int, Action]) -> tuple[Squad, Events]:
    active = state.active
    if not active or set(active) != set(commands) or any(type(i) is not int for i in commands):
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
    for i in active:
        actors[i] = actors[i]._replace(hp=max(0, actors[i].hp - sum(h.target == i for h in hits)))
    lost = tuple(i for i in active if not actors[i].hp)
    zone = tuple(
        i for i in active if actors[i].hp and dist(actors[i].pos, cfg.goal) <= cfg.goal_radius
    )

    def held(side: int) -> int:
        return state.holds[side] + 1 if any(i // 5 == side for i in zone) else 0

    holds = held(0), held(1)
    tick = state.tick + 1
    alive = [any(a.hp for a in actors[k : k + 5]) for k in (0, 5)]
    result = None
    cause = "running"
    if not all(alive):
        result = int(alive[0]) - int(alive[1])
        cause = "elimination"
    elif max(holds) >= cfg.hold:
        result = int(holds[0] >= cfg.hold) - int(holds[1] >= cfg.hold)
        cause = "capture"
    elif tick >= cfg.timeout:
        result = 0
        cause = "timeout"
    team = (result or 0, -(result or 0))
    personal = [0.0] * 10
    reward = [0.0] * 10
    for hit in hits:
        personal[hit.source] += 1 if hit.source // 5 != hit.target // 5 else -1
    for i in zone:
        personal[i] += 0.1
    for i in active:
        n = sum(j // 5 == i // 5 for j in active)
        reward[i] = (0.75 * team[i // 5] + 0.25 * personal[i]) / n
    return Squad(tuple(actors), tick, holds, result, cause), Events(
        tuple(shots), tuple(hits), zone, lost, tuple(personal), team, tuple(reward)
    )
