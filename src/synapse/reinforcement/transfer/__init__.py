"""Only a relay demonstrator speaks this contract. No forecast checkpoint loader."""

from collections.abc import Callable
from math import dist
from random import Random
from typing import NamedTuple

from synapse.simulation.env.relay import Action, Observation, Relay
from synapse.simulation.env.scripts import Script
from synapse.simulation.world.scenario import Scenario

# Normalize in observe(). Never concatenate spectator fields or route cards.
SCHEMA = (
    "relay-1",
    "runner",
    "stateless",
    "arena xy, velocity/speed, cos sin, health ammo cooldown hold time fractions",
    "13 normalized ranges",
    "goal then contact: visible forward/sight lateral/sight",
    "forward lateral turn -1:1, pulse 0:1",
)
type Vector = tuple[float, ...]
type Policy = Callable[[Observation], Action]
type Check = Callable[[], None]


def vector(obs: Observation) -> Vector:
    return obs.motion + obs.rays + obs.goal + obs.contact


def course(seed: int, limit: int = 64, *, challenge: bool = False) -> Scenario:
    rng = Random(seed)
    side = bool(seed % 2)

    def point(x: float, y: float) -> tuple[float, float]:
        return (27 - x if side else x, y)

    y = rng.uniform(6, 10)
    goal = point(rng.uniform(9, 11), y + rng.uniform(-1.6, 1.6))
    active = bool((seed // 2) % 2)
    sentry = point(13.1, y + 1.2) if active else point(25, 2)
    return Scenario(
        "approach",
        seed,
        side,
        (),
        point(4, y),
        goal,
        sentry,
        (goal,),
        limit,
        sentry_cooldown=16 if challenge else 20,
        timeout=64,
    )


class Demo(NamedTuple):
    schema: tuple[str, ...]
    observations: list[Vector]
    actions: list[Action]


def demonstrations(check: Check) -> Demo:
    demo = Demo(SCHEMA, [], [])
    for seed in range(400000, 400032):
        check()
        cfg = course(seed)
        env = Relay(cfg)
        obs = env.reset()
        script = Script("escort", cfg.route)
        while env.state.outcome == "running":
            action = script.choose(obs)
            demo.observations.append(vector(obs))
            demo.actions.append(action)
            obs = env.step(action)[0]
    return demo


def paired(policy: Policy, check: Check) -> dict[str, int | list[float] | list[int]]:
    wins: list[int] = []
    deaths = steps = actual = 0
    excess: list[float] = []
    for seed in range(500000, 500032):
        check()
        cfg = course(seed, challenge=True)
        env = Relay(cfg)
        obs = env.reset()
        path = 0.0
        while env.state.outcome == "running":
            pos = env.state.runner.pos
            obs = env.step(policy(obs))[0]
            path += dist(pos, env.state.runner.pos)
        win = int(env.state.outcome == "captured")
        wins.append(win)
        if win:
            excess.append(path / (dist(cfg.start, cfg.goal) - cfg.goal_radius))
        deaths += int(env.state.outcome == "defeat")
        actual += cfg.health - env.state.runner.hp
        steps += env.state.step
    return dict(wins=wins, deaths=deaths, hp_lost=actual, steps=steps, success_path_ratios=excess)
