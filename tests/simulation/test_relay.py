import json
import math
from dataclasses import replace
from pathlib import Path
from random import Random

import pytest

from synapse.simulation.env.relay import WAIT, Relay, observe, visible
from synapse.simulation.trace import Mismatch, episode
from synapse.simulation.world.geometry import clear, sweep
from synapse.simulation.world.scenario import WIDTH, scenario


def course(**kwargs):
    return scenario(Path.cwd(), "switchyard", 17, **kwargs)


def test_fast_motion_and_slide():
    wall = ((3, 0, 3.05, 10),)
    p, v, touched = sweep((1, 1), (500, 2), 0.5, 0.4, wall)
    assert touched and p == pytest.approx((2.6, 2)) and v == (0, 2)
    p, v, touched = sweep((1, 1), (50, 50), 1, 0.4, ((3, 3, 5, 5),))
    assert touched and math.dist(p, (3, 3)) == pytest.approx(0.4)
    assert clear(p, 0.4, ((3, 3, 5, 5),))
    p, v, touched = sweep((1, 2), (100, 0), 1, 0.4, (), (4, 2))
    assert touched and p == pytest.approx((3.2, 2))


@pytest.mark.parametrize(("opening", "passes"), [(0.79, False), (0.81, True)])
def test_gap(opening, passes):
    walls = ((4, 0, 5, 2 - opening / 2), (4, 2 + opening / 2, 5, 6))
    p, _, _ = sweep((1, 2), (8, 0), 1, 0.4, walls)
    assert (p[0] > 5) == passes
    assert clear(p, 0.4, walls)


@pytest.mark.parametrize("position", [(0, 0), (-1, 5), (math.nan, 5), (12, 8)])
def test_spawn(position):
    with pytest.raises(ValueError):
        replace(course(), start=position)
    with pytest.raises(ValueError):
        replace(course(), start=course().sentry)


def test_seeded_reset_cap_and_action_bounds():
    cfg = course(cap=1)
    assert cfg.walls != scenario(Path.cwd(), "switchyard", 18, cap=1).walls
    env = Relay(cfg)
    initial = env.reset()
    for bad in ((0, 0, 3, 1), (0, 0, 0, -1), (True, 0, 0, 1), (0, 0), (0, 0, 0.5, 0)):
        with pytest.raises(ValueError):
            env.step(bad)
        assert env.state.step == 0
    _, r, end, truncated, events = env.step(WAIT)
    assert truncated and not end and r == 0 and events[-1].kind == "truncated"
    with pytest.raises(RuntimeError):
        env.step(WAIT)
    assert env.reset() == initial


def test_hidden_contact_is_invariant():
    env = Relay(course())
    state = env.state
    a = state.runner._replace(pos=(8, 8))
    state = replace(state, runner=a, guard=state.guard._replace(pos=(16, 8)))
    obs = observe(env.cfg, state)
    changed = replace(state, guard=state.guard._replace(pos=(16.5, 8.2), ammo=0, hp=1))
    assert obs == observe(env.cfg, changed)
    assert obs.contact == obs.goal == (0, 0, 0)
    assert visible(env.cfg, a, (9, 8)) and not visible(env.cfg, a, (6, 8))
    assert not visible(env.cfg, a, (16, 8))
    assert not visible(env.cfg, a, (25, 8))


def test_ammo_cooldown_and_rewards():
    env = Relay(course())
    for _ in range(100):
        _, score, _, _, events = env.step((0, 0, 0, 1))
        assert sum(e.reward for e in events) == score == 0
        assert env.state.runner.ammo >= 0
    assert env.state.runner.ammo == 0
    assert env.state.guard.ammo == env.cfg.ammo


@pytest.mark.parametrize(
    ("mode", "outcome", "reward"),
    [("escort", "captured", 1), ("courier", "defeat", -1), ("direct", "timeout", 0)],
)
def test_sides_serialization_and_outcomes(mode, outcome, reward):
    cfg = course()
    headless = episode(cfg, mode)
    assert headless["frames"] == []
    trace = json.loads(json.dumps(headless["trace"]))
    runner = episode(cfg, mode, view="runner", record=trace)
    full = episode(cfg, mode, view="spectator", record=trace)
    mirrored = episode(course(mirrored=True), mode, view="spectator")
    assert full["trace"] == runner["trace"] == headless["trace"]
    assert full["outcome"] == mirrored["outcome"] == outcome and full["reward"] == reward
    assert full["steps"] == mirrored["steps"]
    assert all(f["sentry"] is None for f in runner["frames"])
    assert runner["course"]["goal"] is None
    events = [e for f in full["frames"] for e in f["events"]]
    assert sum(e["reward"] for e in events) == reward
    assert len({e["id"] for e in events}) == len(events)
    for f, g in zip(full["frames"], mirrored["frames"], strict=True):
        assert f["pos"][0] + g["pos"][0] == pytest.approx(WIDTH)
        assert f["pos"][1] == pytest.approx(g["pos"][1])


def test_replay_mismatch_stops_at_first_frame():
    cfg = course()
    trace = episode(cfg, "escort")["trace"]
    trace["hashes"][9] = "0" * 64
    trace["hashes"][40] = "0" * 64
    with pytest.raises(Mismatch, match="frame 9 under relay-1"):
        episode(cfg, "escort", record=trace)
    trace["version"] = "old"
    with pytest.raises(Mismatch, match="frame 0"):
        episode(cfg, "escort", record=trace)


def test_random_motion_invariants():
    rng = Random(17)
    for seed in range(12):
        cfg = scenario(Path.cwd(), ("switchyard", "foundry")[seed % 2], seed)
        env = Relay(cfg)
        for _ in range(cfg.cap):
            obs, _, end, cap, _ = env.step(
                (rng.randrange(-1, 2), rng.randrange(-1, 2), rng.randrange(-1, 2), rng.randrange(2))
            )
            a = env.state.runner
            assert len(obs.vector()) == 30 and max(map(abs, obs.vector())) <= 1 + 1e-7
            assert clear(a.pos, cfg.radius, cfg.barriers)
            assert math.hypot(*a.velocity) <= cfg.speed + 1e-9
            assert 0 <= a.hp <= cfg.health and 0 <= a.ammo <= cfg.ammo
            if end or cap:
                break
        assert end or cap
        assert episode(cfg, "escort")["outcome"] == "captured"
