"""Simultaneous decisions in a short symmetric relay drill."""

from dataclasses import dataclass
from math import atan2, cos, dist, pi, sin
from random import Random

from synapse.simulation.env.relay import (
    Action,
    Actor,
    Observation,
    State,
    advance,
    bearing,
    observe,
    pulse,
    visible,
)
from synapse.simulation.world.geometry import circle_hit
from synapse.simulation.world.scenario import Scenario

RULES = "meridian-1"
MOVES = ("rush", "escort", "track", "left", "right", "evade")
LIMIT = 64


def field(seed: int) -> Scenario:
    rng = Random(seed)
    y = rng.uniform(-1.7, 1.7)
    z = rng.uniform(-1.7, 1.7)
    goal = (13.5, 8.0)
    walls = ((11.5, 3.0, 15.5, 5.5), (11.5, 10.5, 15.5, 13.0))
    return Scenario(
        "meridian",
        seed,
        False,
        walls,
        (7.5, 8 + y),
        goal,
        (19.5, 8 + z),
        (goal,),
        LIMIT,
        version=RULES,
        timeout=LIMIT,
        hold=8,
    )


def key(o: Observation) -> str:
    seen, f, lateral = o.contact
    goal, x, y = o.goal
    return "".join(
        str(int(v))
        for v in (
            seen,
            abs(lateral) < 0.2 * f,
            f < 0.45,
            goal,
            x * x + y * y < 0.0133,
            o.motion[9] > 0,
            o.motion[6] < 0.5,
            o.motion[7] > 0,
            o.motion[8] <= 1 / 7,
            abs(y) > 0.1,
        )
    )


def control(o: Observation, move: int) -> Action:
    if type(move) is not int or not 0 <= move < len(MOVES):
        raise ValueError("unknown tactic")
    goal, x, y = o.goal
    seen, f, lateral = o.contact
    target = atan2(y, x) if goal else 0.0
    aim = atan2(lateral, f) if seen and move else target
    turn = 1 if aim > 0.09 else -1 if aim < -0.09 else 0
    fire = int(bool(seen and move and abs(aim) < 0.30))
    if (goal and x * x + y * y < 0.004) or (move == 2 and seen):
        return 0, 0, turn, fire
    travel = target
    if seen and move in (3, 4):
        travel += 0.8 if move == 3 else -0.8
    if seen and move == 5:
        travel = aim + pi
    sector = round((travel - turn * 0.18) / (pi / 4)) * pi / 4
    return round(cos(sector)), round(sin(sector)), turn, fire


@dataclass(frozen=True)
class Frame:
    actors: tuple[Actor, Actor]
    progress: tuple[int, int] = (0, 0)
    tick: int = 0
    result: int | None = None
    cause: str = "running"

    def view(self, cfg: Scenario, side: int) -> Observation:
        return observe(
            cfg, State(self.actors[side], self.actors[1 - side], self.tick, self.progress[side])
        )


def start(cfg: Scenario) -> Frame:
    def runner(side: int) -> Actor:
        return Actor(
            cfg.start if side == 0 else cfg.sentry, (0.0, 0.0), side * pi, cfg.health, cfg.ammo, 0
        )

    return Frame((runner(0), runner(1)))


def step(cfg: Scenario, frame: Frame, commands: tuple[Action, Action]) -> Frame:
    if frame.result is not None:
        raise ValueError("duel closed")
    moved = [advance(cfg, a, u, None)[0] for a, u in zip(frame.actors, commands, strict=True)]
    # Sweep relative displacement. Reject both translations on contact to avoid side priority.
    a, b = frame.actors
    delta = tuple((moved[0].pos[i] - a.pos[i]) - (moved[1].pos[i] - b.pos[i]) for i in (0, 1))
    if (
        circle_hit(a.pos, (delta[0], delta[1]), b.pos, 2 * cfg.radius)
        or dist(moved[0].pos, moved[1].pos) < 2 * cfg.radius
    ):
        moved = [
            new._replace(pos=old.pos, velocity=(0.0, 0.0))
            for new, old in zip(moved, frame.actors, strict=True)
        ]
    (a, shot), (b, reply) = [
        pulse(actor, bool(u[3]), cfg.cooldown) for actor, u in zip(moved, commands, strict=True)
    ]

    def hit(p: Actor, q: Actor) -> bool:
        return visible(cfg, p, q.pos) and abs(bearing(p, q.pos)) <= 0.24

    a, b = (
        a._replace(hp=a.hp - int(reply and hit(b, a))),
        b._replace(hp=b.hp - int(shot and hit(a, b))),
    )

    def hold(actor: Actor, index: int) -> int:
        return (
            frame.progress[index] + 1
            if actor.hp and dist(actor.pos, cfg.goal) <= cfg.goal_radius
            else 0
        )

    left, right = hold(a, 0), hold(b, 1)
    tick = frame.tick + 1
    outcome = None
    reason = "running"
    if not a.hp or not b.hp:
        outcome = int(bool(a.hp)) - int(bool(b.hp))
        reason = "elimination"
    elif max(left, right) >= cfg.hold:
        outcome = int(left >= cfg.hold) - int(right >= cfg.hold)
        reason = "capture"
    elif tick >= cfg.timeout:
        outcome = 0
        reason = "timeout"
    return Frame((a, b), (left, right), tick, outcome, reason)
