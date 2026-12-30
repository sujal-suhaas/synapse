from dataclasses import FrozenInstanceError, replace
from pathlib import Path

import pytest

from synapse.reinforcement.rewards import Ledger, Weights, damage
from synapse.simulation.env.relay import WAIT, Event, Relay
from synapse.simulation.env.scripts import Script
from synapse.simulation.world.scenario import scenario

ROOT = Path(__file__).resolve().parents[2]


def run(mode, profile="full"):
    cfg = scenario(ROOT, "switchyard", 17)
    env = Relay(cfg)
    obs = env.reset()
    book = Ledger(Weights.read(ROOT, profile), env.state)
    script = Script(mode, cfg.route) if mode not in ("idle", "spin") else None
    total = 0
    while env.state.outcome == "running":
        action = script.choose(obs) if script else WAIT if mode == "idle" else (0, 0, 1, 1)
        obs, _, _, _, events = env.step(action)
        total += book.record(env.state, events)
    assert total == sum(c.cents for c in book.entries)
    assert len({(c.event, c.kind) for c in book.entries}) == len(book.entries)
    with pytest.raises(ValueError):
        book.record(env.state, events)
    return total, env.state


def test_capture_and_defeat():
    total, end = run("escort")
    assert end.outcome == "captured"
    assert total == 13000 + 1000 * int(not end.guard.hp) + 5 * (end.runner.hp - end.guard.hp)
    assert run("courier")[0] == -11015
    assert run("escort", "outcome")[0] == 10000
    assert run("courier", "no_damage")[0] == -11000


@pytest.mark.parametrize("mode", ["idle", "spin", "direct", "hold"])
def test_abandonment(mode):
    assert run(mode)[0] <= 0


def test_no_farming_or_team_credit():
    assert damage(3, 0, True) == {"friendly": 3}
    assert damage(0, 0) == damage(2, 2) == {}
    assert damage(1, 0) == {"dealt": 1, "elimination": 1}
    with pytest.raises(ValueError):
        damage(1, -1)
    start = Relay(scenario(ROOT, "switchyard", 17)).state
    weights = Weights.read(ROOT)
    with pytest.raises(FrozenInstanceError):
        weights.values = ()
    with pytest.raises(ValueError):
        Weights((1,) * 9)
    book = Ledger(weights, start)
    event = Event("1.0", "sentry hit", 0)
    step = replace(start, step=1)
    for events in ((event,), (event, event), (Event("1.0", "captured", 1),)):
        with pytest.raises(ValueError):
            book.record(step, events)
    assert not book.entries
    assert book.record(step, ()) == 0
    with pytest.raises(ValueError):
        book.record(step, ())
