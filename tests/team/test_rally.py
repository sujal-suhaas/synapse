from dataclasses import replace

import pytest

from synapse.agents.rally import pair
from synapse.agents.team import UNKNOWN, View
from synapse.evaluation import rally


def test_hidden_inputs_and_fire_mask():
    local = View(0, (True, 3.0, 0.0), UNKNOWN, ((True, 4.0, 0.0), UNKNOWN), True)
    assert pair(local)[-1] == 1
    assert pair(replace(local, partner=(True, 2.0, 0.0)))[-1] == 0
    hidden = replace(local, goal=UNKNOWN, enemies=(UNKNOWN, UNKNOWN))
    ignored = (False, 99.0, 1.0)
    assert pair(hidden) == pair(
        replace(hidden, goal=ignored, partner=ignored, enemies=(ignored, ignored))
    )


def test_development_replays():
    for seed in (312, 313):
        for level in range(1, 9):
            assert rally.single(level, seed).success
        a = rally.duel(seed, seed % 2, False, [])
        assert a == rally.duel(seed, seed % 2, True, [])
    with pytest.raises(ValueError):
        rally.mission(9)


def test_failed_retention_prevents_team_trial(monkeypatch):
    calls = []

    def panel(level, check):
        calls.append(level)
        return dict(level=level, passed=len(calls) <= 8)

    monkeypatch.setattr(rally, "solo_panel", panel)
    monkeypatch.setattr(rally, "team_panel", lambda *args: pytest.fail("premature team trial"))
    with pytest.raises(ValueError, match="retention"):
        rally.assess(lambda: None, lambda key, row: None)
    assert calls == [*range(1, 9), 1]


def test_no_skips_or_pooled_pass(monkeypatch):
    monkeypatch.setattr(
        rally, "solo_panel", lambda level, check: dict(level=level, passed=level < 3)
    )
    assert rally.assess(lambda: None, lambda key, row: None) == 2
    monkeypatch.setattr(rally, "solo_panel", lambda level, check: dict(level=level, passed=True))
    monkeypatch.setattr(rally, "team_panel", lambda base, check: dict(passed=base == 937100))
    assert rally.assess(lambda: None, lambda key, row: None) == 8


@pytest.mark.parametrize(
    ("wins", "friendly", "damage", "elapsed", "expected"),
    [
        (28, 1, 20, 62500000, True),
        (27, 0, 20, 1, False),
        (30, 1, 19, 1, False),
        (30, 0, 0, 1, False),
        (30, 0, 20, 62500001, False),
    ],
)
def test_panel_boundary_and_replay(monkeypatch, wins, friendly, damage, elapsed, expected):
    def duel(seed, side, reverse, durations):
        durations.append(elapsed)
        i = (seed - 500) * 2 + side
        return dict(outcome=int(i < wins), damage=damage, friendly=friendly, cause="capture")

    monkeypatch.setattr(rally, "duel", duel)
    output = rally.team_panel(500, lambda: None)
    assert output["passed"] is expected
    assert output["objective_wins"] == wins
    assert output["draws"] == 50 - wins
    assert output["calls"] == 50


def test_replay_disagreement_halts_panel(monkeypatch):
    monkeypatch.setattr(
        rally, "duel", lambda seed, side, reverse, durations: dict(digest=str(reverse))
    )
    with pytest.raises(ValueError, match="actor order"):
        rally.team_panel(500, lambda: None)
