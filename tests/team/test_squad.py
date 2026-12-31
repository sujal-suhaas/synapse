from dataclasses import replace

import pytest

from synapse.agents.team import IDLE
from synapse.evaluation.squad import game, summarize
from synapse.simulation.squad import start, step, view
from synapse.simulation.team import arena


def test_hidden_actors_and_synchronous_roster():
    cfg = arena(312)
    state = start(cfg)
    local = view(cfg, state, 2)
    assert not any(c[0] for c in local.enemies)
    altered = replace(
        state, players=(*state.players[:5], *(a._replace(hp=0) for a in state.players[5:]))
    )
    assert view(cfg, altered, 2) == local
    with pytest.raises(ValueError):
        view(cfg, altered, 9)
    with pytest.raises(ValueError):
        step(cfg, state, {0: IDLE})
    end, events = step(cfg, altered, dict.fromkeys(altered.active, IDLE))
    assert end.result == 1 and not end.active
    assert sum(events.reward) == pytest.approx(0.75)
    with pytest.raises(ValueError):
        step(cfg, end, {})


def test_order_and_reproducibility():
    for side in (0, 1):
        assert game(313, side, False, []) == game(313, side, True, [])


def test_role_is_required_in_each_panel():
    games = [
        dict(
            seed=i // 2,
            side=i % 2,
            first=[1] * 4 + [1 if i < 23 else None],
            outcome=int(i < 28),
            damage=3,
            friendly=0,
            cause="capture",
        )
        for i in range(50)
    ]
    assert summarize(games, [1], 0)["passed"]
    games[22]["first"][4] = None
    assert not summarize(games, [1], 0)["passed"]
    with pytest.raises(ValueError):
        summarize(games[:-1], [1], 0)


def test_lane_reset_and_local_observations():
    from synapse.agents.lanes import Lane
    from synapse.agents.rally import pair

    cfg = arena(315)
    local = view(cfg, start(cfg), 2)
    a, b = Lane(0), Lane(0)
    assert Lane(0, "shared").decide(local) == pair(local)
    assert a.decide(local) == b.decide(local)
    with pytest.raises(ValueError, match="stale"):
        a.decide(local)
    with pytest.raises(ValueError):
        Lane(-3)


@pytest.mark.parametrize(
    ("wins", "passed"), [([20, 30, 33], True), ([19, 35, 35], False), ([25, 25, 32], False)]
)
def test_history_strata_and_score_limits(monkeypatch, wins, passed):
    from synapse.evaluation import squad

    def panel(base, check, version):
        n = wins[squad.HISTORY.index(version)]
        return dict(
            wins=n,
            draws=0,
            games=[dict(outcome=1 if i < n else -1) for i in range(50)],
            max_ns=20,
            passed=False,
        )

    monkeypatch.setattr(squad, "panel", panel)
    assert squad.historical(100, lambda: None)["passed"] is passed
