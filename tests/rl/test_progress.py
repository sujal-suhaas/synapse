from dataclasses import replace

import pytest

import synapse.reinforcement.curriculum as curriculum
from synapse.reinforcement.curriculum import Progress, Trial, score, seeds


def panel(k, wins, **data):
    return [Trial(seed, i < wins, 64, **data) for i, seed in enumerate(seeds(k, 0))]


def test_thresholds():
    assert not score(1, 0, panel(1, 45)).reasons
    assert score(1, 0, panel(1, 44)).reasons
    assert not score(2, 0, panel(2, 43, path_ratio=1.5)).reasons
    assert "path" in score(2, 0, panel(2, 50)).reasons
    assert "visibility" in score(4, 0, panel(4, 50)).reasons
    assert not score(4, 0, panel(4, 35, visible_steps=40, aligned=28)).reasons
    assert "exposure" in score(6, 0, panel(6, 50)).reasons
    assert not score(6, 0, panel(6, 33, reference=10, exposed=8)).reasons
    assert "resources" in score(7, 0, panel(7, 50, exhausted=True)).reasons
    rows = panel(8, 50)
    rows[0:24:2] = [replace(r, success=False) for r in rows[0:24:2]]
    assert "side" in score(8, 0, rows).reasons
    for invalid in (rows[:-1], rows[::-1]):
        with pytest.raises(ValueError):
            score(8, 0, invalid)


def test_order_override_retention_and_reset(monkeypatch):
    progression = Progress("test")

    def assess(level):
        return progression.assess(level, None, lambda: None)["reasons"]

    drop = 0

    def play(level, seed, policy):
        return Trial(seed, level != 1 or seed % 100 >= drop, 64, 1.2)

    monkeypatch.setattr(curriculum, "play", play)
    assert assess(2) == ["prerequisite"]
    with pytest.raises(ValueError):
        progression.override(2, "", "")
    progression.override(2, "owner", "diagnostic")
    assert "manual" in assess(1)
    progression.override(None, "owner", "restart")
    assert not assess(1)
    drop = 6
    assert assess(2) == ["retention"]
    drop = 5
    assert not assess(2)
    assert progression.references == [100, 100]
    progression.override(None, "owner", "rehearse")
    assert not progression.references and len(progression.history) == 8
