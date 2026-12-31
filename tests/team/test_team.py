import subprocess
import sys
from dataclasses import replace
from itertools import permutations
from pathlib import Path

import pytest

from synapse.agents import team
from synapse.agents.team import IDLE, UNKNOWN, Controller, Decision, View, accept
from synapse.agents.team.study import comparison, panel, reasons, schedule
from synapse.agents.team.trials import ARMS, Episode, play
from synapse.simulation.team import Hit, World, arena, disconnect, start, step, view

CFG = arena(311)


def test_hidden_and_isolated():
    world = start(CFG)
    local = view(CFG, world, 0)
    assert local.enemies == (UNKNOWN, UNKNOWN)
    assert local.partner == UNKNOWN
    own, partner, a, b = world.players
    altered = replace(
        world, players=(own, partner._replace(pos=(2.0, 6.0)), b, a._replace(hp=0)), holds=(0, 7)
    )
    assert local == view(CFG, altered, 0)
    episode = Episode(ARMS[1], 0)
    episode.actors[1].last_turn = 1
    assert episode.actors[0].decide(local) == Controller("shared", False).decide(
        view(CFG, altered, 0)
    )
    assert episode.actors[0].last_turn == 0
    with pytest.raises(ValueError):
        episode.actors[0].decide(local)
    assert Episode(ARMS[1], 0).actors[0].last_tick == -1


def test_export_without_critic(tmp_path):
    source = tmp_path / "controller.py"
    source.write_bytes(Path(team.__file__).read_bytes())
    with source.open("a", encoding="utf8") as f:
        f.write(
            "\nassert Controller('shared',False).decide(View(0,UNKNOWN,UNKNOWN,(UNKNOWN,UNKNOWN),False)).tick == 0\n"
        )
    subprocess.run([sys.executable, "-I", "-S", "-B", str(source)], check=True, timeout=8)


def test_order_and_loss():
    world = start(CFG)
    expected = None
    for order in permutations(world.active):
        commands = Episode(ARMS[2], 0).decide(CFG, world, order)
        result = step(CFG, world, {k: c.action for k, c in commands.items()})
        if expected is not None:
            assert result == expected
        expected = result
    session = Episode(ARMS[2], 0)
    reduced = disconnect(world, 0)
    assert reduced.active == (1, 2, 3)
    session.queue.add((0, 1))
    session.decide(CFG, reduced, reduced.active)
    assert 0 not in session.actors and not session.queue
    assert disconnect(reduced, 1).result == -1
    with pytest.raises(ValueError):
        view(CFG, reduced, 0)
    with pytest.raises(ValueError):
        step(CFG, reduced, dict.fromkeys(world.active, IDLE))
    with pytest.raises(ValueError):
        session.decide(CFG, reduced, (1, 1, 2))


def test_contacts_and_friendly_fire():
    a, b, c, d = start(CFG).players
    f = World(
        (
            a._replace(pos=(9.0, 8.0)),
            b._replace(pos=(10.0, 8.0), hp=1),
            c._replace(pos=(14.0, 8.0)),
            d,
        )
    )
    commands = dict.fromkeys(f.active, IDLE)
    commands[0] = (0, 0, 0, 1)
    result, events = step(CFG, f, commands)
    assert events.hits == (Hit(0, 1),) and events.lost == (1,) and events.personal[0] == -1
    assert events.reward[0] == -0.125 and result.active == (0, 2, 3)
    assert result.players[2].hp == c.hp
    first = a._replace(pos=(10.0, 8.0), velocity=(4.0, 0.0))
    second = c._replace(pos=(10.88, 8.0), velocity=(-4.0, 0.0))
    result, _ = step(CFG, World((first, b, second, d)), dict.fromkeys(f.active, IDLE))
    assert result.players[0].pos == first.pos and result.players[2].pos == second.pos


def test_double_elimination_and_outcome_credit():
    a, b, c, d = start(CFG).players
    f = World(
        (
            a._replace(pos=(9.0, 8.0), hp=1),
            b._replace(hp=0),
            c._replace(pos=(14.0, 8.0), hp=1),
            d._replace(hp=0),
        )
    )
    shot = (0, 0, 0, 1)
    result, events = step(CFG, f, {0: shot, 2: shot})
    assert result.result == 0 and result.active == () and events.lost == (0, 2)
    with pytest.raises(ValueError):
        step(CFG, result, {})
    _, events = step(CFG, f, {0: shot, 2: IDLE})
    assert events.team == (1, -1) and events.reward == (1, 0, -0.75, 0)
    full = replace(f, players=(f.players[0], b, f.players[2], f.players[3]))
    _, events = step(CFG, full, {0: shot, 1: IDLE, 2: IDLE})
    assert sum(events.reward[:2]) == pytest.approx(0.75 + 0.25 / 2)


def test_timing_message_and_expiry():
    assert accept(Decision(1, (1, 0, 1, 1), True), 2) == IDLE
    assert accept(Decision(3, (1, 0, 1, 1), True), 2) == IDLE
    world = start(CFG)
    a, b, c, d = world.players
    world = replace(world, players=(a._replace(pos=(12.0, 8.0)), b, c, d))
    for index, delay in ((4, 1), (5, 0), (6, 4)):
        session = Episode(ARMS[index], 0)
        sent = session.decide(CFG, world, world.active)
        assert sent[0].send
        assert session.queue == ({(delay, 1)} if delay else set())
    actor = Controller("shared", False)
    obs = View(0, UNKNOWN, UNKNOWN, ((True, 2.0, 0.4), UNKNOWN), True)
    actor.decide(obs)
    for t in range(1, 5):
        cmd = actor.decide(replace(obs, tick=t, enemies=(UNKNOWN, UNKNOWN)))
        assert cmd.action[2] == (1 if t <= 3 else 0)


def test_boundaries_and_replay():
    pairs = schedule(Path.cwd())
    assert len(set(pairs)) == 100
    assert all((seed, 1 - side) in pairs for seed, side in pairs)
    row = play(ARMS[2], 512, 0)
    assert play(ARMS[2], 512, 0, reverse=True) == row
    assert play(ARMS[5], 512, 0).digest == row.digest
    win = replace(row, outcome=1, damage=20, friendly=1)
    draw = replace(win, outcome=0)
    assert panel([win] * 28 + [draw] * 22)["passed"]
    assert not panel([win] * 27 + [draw] * 23)["passed"]
    assert not panel([replace(win, damage=0, friendly=0)] * 50)["passed"]
    assert not panel([replace(win, friendly=2)] * 50)["passed"]
    with pytest.raises(ValueError):
        comparison([win] * 100, [replace(draw, side=1)] * 100)
    assert len(reasons([1], [panel([draw] * 50)] * 2, 1)) == 4
