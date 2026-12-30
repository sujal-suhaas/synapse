"""One actor, one stationary sentry and a timed relay. No renderer or tensor library."""

from __future__ import annotations

from dataclasses import dataclass
from math import atan2, cos, dist, hypot, pi, sin
from typing import NamedTuple

from synapse.simulation.world.geometry import Point, ray, sweep, unit
from synapse.simulation.world.scenario import HEIGHT, WIDTH, Scenario

RAYS = 13
type Action = tuple[int, int, int, int]
type Vector = tuple[float, ...]
WAIT: Action = (0, 0, 0, 0)


class Actor(NamedTuple):
    pos: Point
    velocity: Point
    heading: float
    hp: int
    ammo: int
    cooldown: int


@dataclass(frozen=True)
class State:
    runner: Actor
    guard: Actor
    step: int = 0
    progress: int = 0
    outcome: str = "running"


class Event(NamedTuple):
    id: str
    kind: str
    reward: int


def angle(value: float) -> float:
    return atan2(sin(value), cos(value))


def bearing(actor: Actor, p: Point) -> float:
    return angle(atan2(p[1] - actor.pos[1], p[0] - actor.pos[0]) - actor.heading)


def visible(cfg: Scenario, actor: Actor, p: Point) -> bool:
    d = dist(actor.pos, p)
    if d <= 1e-9:
        return True
    if not actor.hp or d > cfg.sight or abs(bearing(actor, p)) > cfg.half_fov:
        return False
    direction = ((p[0] - actor.pos[0]) / d, (p[1] - actor.pos[1]) / d)
    return ray(actor.pos, direction, cfg.barriers, d) >= d


class Observation(NamedTuple):
    motion: Vector
    rays: Vector
    goal: Vector
    contact: Vector

    def vector(self) -> Vector:
        return self.motion + self.rays + self.goal + self.contact


def observe(cfg: Scenario, state: State) -> Observation:
    a, g = state.runner, state.guard
    x, y = a.pos
    c, s = unit(a.heading)

    def slot(p: Point, known: bool) -> Vector:
        if not known:
            return (0.0, 0.0, 0.0)
        dx, dy = p[0] - x, p[1] - y
        return (1.0, (dx * c + dy * s) / cfg.sight, (dy * c - dx * s) / cfg.sight)

    barriers = cfg.barriers
    rays = tuple(
        ray(a.pos, unit(a.heading + cfg.half_fov * (2 * i / (RAYS - 1) - 1)), barriers, cfg.sight)
        / cfg.sight
        for i in range(RAYS)
    )
    motion = (
        x / WIDTH,
        y / HEIGHT,
        a.velocity[0] / cfg.speed,
        a.velocity[1] / cfg.speed,
        c,
        s,
        a.hp / cfg.health,
        a.ammo / cfg.ammo,
        a.cooldown / cfg.cooldown,
        state.progress / cfg.hold,
        1 - state.step / cfg.timeout,
    )
    return Observation(
        motion,
        rays,
        slot(cfg.goal, visible(cfg, a, cfg.goal)),
        slot(g.pos, bool(g.hp) and visible(cfg, a, g.pos)),
    )


def validate(action: Action) -> None:
    if (
        not isinstance(action, tuple)
        or len(action) != 4
        or any(type(v) is not int or v not in (-1, 0, 1) for v in action)
        or action[-1] < 0
    ):
        raise ValueError("invalid local action")


def advance(cfg: Scenario, a: Actor, action: Action, block: Point | None) -> tuple[Actor, bool]:
    f, lateral, t, _ = action
    heading = angle(a.heading + cfg.turn * t)
    c, s = unit(heading)
    scale = cfg.acceleration / max(1.0, hypot(f, lateral))
    ax, ay = (c * f - s * lateral) * scale, (s * f + c * lateral) * scale
    vx, vy = a.velocity
    pos = a.pos
    collided = False
    for _ in range(cfg.substeps):
        vx += cfg.dt * (ax - cfg.drag * vx)
        vy += cfg.dt * (ay - cfg.drag * vy)
        m = max(1.0, hypot(vx, vy) / cfg.speed)
        pos, (vx, vy), hit = sweep(pos, (vx / m, vy / m), cfg.dt, cfg.radius, cfg.barriers, block)
        collided |= hit
    return a._replace(pos=pos, velocity=(vx, vy), heading=heading), collided


def pulse(actor: Actor, wants: bool, delay: int) -> tuple[Actor, bool]:
    ready = max(0, actor.cooldown - 1)
    fire = bool(wants and not ready and actor.hp and actor.ammo)
    return actor._replace(ammo=actor.ammo - int(fire), cooldown=delay if fire else ready), fire


def transition(cfg: Scenario, state: State, action: Action) -> tuple[State, tuple[Event, ...]]:
    if state.outcome != "running":
        raise RuntimeError("reset required")
    validate(action)
    a, g = state.runner, state.guard
    # Sentry decision uses only its pre-step visible contact.
    tracking = bool(g.hp) and visible(cfg, g, a.pos)
    turn = max(-cfg.turn, min(cfg.turn, bearing(g, a.pos))) if tracking else 0.0
    g = g._replace(heading=angle(g.heading + turn))
    a, collision = advance(cfg, a, action, g.pos if g.hp else None)
    a, shot = pulse(a, bool(action[3]), cfg.cooldown)
    g, reply = pulse(g, tracking, cfg.sentry_cooldown)
    hit = shot and bool(g.hp) and visible(cfg, a, g.pos) and abs(bearing(a, g.pos)) <= 0.24
    hurt = reply and visible(cfg, g, a.pos) and abs(bearing(g, a.pos)) <= 0.28
    a = a._replace(hp=a.hp - int(hurt))
    g = g._replace(hp=g.hp - int(hit))
    step = state.step + 1
    progress = state.progress + 1 if a.hp and dist(a.pos, cfg.goal) <= cfg.goal_radius else 0
    outcome = "running"
    if not a.hp:
        outcome = "defeat"
    elif progress >= cfg.hold:
        outcome = "captured"
    elif step >= cfg.timeout:
        outcome = "timeout"
    elif step >= cfg.cap:
        outcome = "truncated"
    events: list[Event] = []

    def emit(kind: str, reward: int = 0) -> None:
        events.append(Event(f"{step}.{len(events)}", kind, reward))

    for flag, name in (
        (collision, "contact"),
        (shot, "pulse"),
        (hit, "sentry hit"),
        (hurt, "damage"),
        (progress == 1, "relay entered"),
        (not progress and bool(state.progress), "relay lost"),
    ):
        if flag:
            emit(name)
    if outcome != "running":
        emit(outcome, 1 if outcome == "captured" else -1 if outcome == "defeat" else 0)
    return State(a, g, step, progress, outcome), tuple(events)


def initial(cfg: Scenario) -> State:
    heading = pi if cfg.mirrored else 0.0
    return State(
        Actor(cfg.start, (0.0, 0.0), heading, cfg.health, cfg.ammo, 0),
        Actor(cfg.sentry, (0.0, 0.0), pi - heading, cfg.health, cfg.ammo, 0),
    )


class Relay:
    def __init__(self, scenario: Scenario):
        self.cfg = scenario
        self.state = initial(scenario)

    def reset(self) -> Observation:
        self.state = initial(self.cfg)
        return observe(self.cfg, self.state)

    def step(self, action: Action) -> tuple[Observation, int, bool, bool, tuple[Event, ...]]:
        self.state, events = transition(self.cfg, self.state, action)
        end = self.state.outcome
        return (
            observe(self.cfg, self.state),
            sum(e.reward for e in events),
            end not in ("running", "truncated"),
            end == "truncated",
            events,
        )
