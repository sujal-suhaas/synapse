"""Fresh mirrored scenarios for each fixed gate. Score only from the audit state."""

from dataclasses import dataclass, replace
from math import asin, atan2, dist, radians, sin, sqrt

from synapse.reinforcement.transfer import Policy, course
from synapse.simulation.env.relay import Relay, bearing, observe, visible
from synapse.simulation.env.scripts import Script
from synapse.simulation.world.geometry import clear
from synapse.simulation.world.scenario import Scenario


@dataclass(frozen=True)
class Trial:
    seed: int
    success: bool
    steps: int
    path_ratio: float | None = None
    exposed: int = 0
    reference: int = 0
    exhausted: bool = False
    visible_steps: int = 0
    aligned: int = 0


def setup(level: int, seed: int) -> Scenario:
    base = course(seed)
    if level == 1:
        return replace(base, hold=1, sentry=(13.5, 1))
    y = base.start[1]

    def point(x: float, dy: float = 0) -> tuple[float, float]:
        return (27 - x if base.mirrored else x, y + dy)

    goal = point(14)
    walls: tuple[tuple[float, float, float, float], ...] = ()
    sentry = point(11, 1.2)
    if level == 2:
        left = 17 if base.mirrored else 8
        walls = ((left, y - 1, left + 2, y + 1),)
        sentry = point(24, 0)
    if level == 6:
        left = 18 if base.mirrored else 8
        walls = ((left, y + 0.65, left + 1, y + 3.5),)
        sentry = point(12, 3)
    if level == 8:
        goal = base.goal
        sentry = point(13, 1.8)
    return replace(
        base,
        layout=f"gate-{level}",
        walls=walls,
        sentry=sentry,
        goal=goal,
        route=(goal,),
        hold=1 if level == 2 else 12,
    )


def play(level: int, seed: int, policy: Policy, *, control: bool = False) -> Trial:
    if not 1 <= level <= 8:
        raise ValueError("level")
    cfg = setup(level, seed)
    env = Relay(cfg)
    if level in (1, 2):
        env.state = replace(env.state, guard=env.state.guard._replace(hp=0))
    if level in (3, 4):
        env.state = replace(env.state, guard=env.state.guard._replace(ammo=0, hp=100))
    guard = env.state.guard
    run = best = seen = aligned = exposure = kills = 0
    length = 0.0
    won = False
    while env.state.outcome == "running":
        prev = env.state
        obs = observe(cfg, prev)
        a = policy(obs)
        _, _, _, _, events = env.step(a)
        s = env.state
        runner = s.runner
        if (
            not clear(runner.pos, cfg.radius, cfg.barriers)
            or (s.guard.hp and dist(s.guard.pos, runner.pos) < 2 * cfg.radius - 1e-7)
            or len({e.id for e in events}) != len(events)
        ):
            raise ValueError("simulation integrity")
        length += dist(prev.runner.pos, runner.pos)
        exposure += int(visible(cfg, s.guard, runner.pos))
        if level in (3, 4):
            contact = visible(cfg, runner, s.guard.pos)
            aim = contact and abs(bearing(runner, s.guard.pos)) <= radians(10 if level == 3 else 15)
            seen += int(contact)
            aligned += int(aim)
            run = run + 1 if aim else 0
            best = max(run, best)
            if level == 4:
                pos = (guard.pos[0], guard.pos[1] + 2 * sin(s.step * 0.16))
                if dist(pos, runner.pos) >= 2 * cfg.radius:
                    env.state = replace(s, guard=s.guard._replace(pos=pos))
        elif level in (5, 7):
            kills += int(not s.guard.hp)
            if kills == (1 if level == 5 else 2):
                won = bool(runner.hp)
                break
            if not s.guard.hp and s.outcome == "running":
                # Two consecutive opponents share the runner's health and ammunition.
                pos = (guard.pos[0], guard.pos[1] - 3)
                if dist(pos, runner.pos) < 2 * cfg.radius:
                    pos = (guard.pos[0], guard.pos[1] + 3)
                env.state = replace(s, guard=guard._replace(pos=pos))
        else:
            won = s.outcome == "captured"
    ratio = None
    if level == 2 and won:
        # Two tangent segments, two arcs about the upper corners and the top edge.
        r = cfg.radius
        arc = atan2(1, 4) + asin(r / sqrt(17))
        ratio = length / (2 * (sqrt(17 - r * r) + arc * r) + 2 - cfg.goal_radius)
    if level == 3:
        won = best >= 16
    if level == 4:
        won = seen >= 32 and 10 * aligned >= 7 * seen
    reference = 0
    if level == 6 and not control:
        reference = play(level, seed, Script("direct", cfg.route).choose, control=True).exposed
    exhausted = level == 7 and not won and not runner.ammo and cfg.ammo >= 2 * cfg.health
    return Trial(seed, won, s.step, ratio, exposure, reference, exhausted, seen, aligned)
