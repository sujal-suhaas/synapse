import math

import pytest

from synapse.evaluation.metrics import Estimate, measure, velocity


def test_straight_stationary_turn_and_shift():
    key = ("a", 1, 0)
    start = (200, -300)
    for dx, dy in [(0, 0), (3, -4)]:
        truth = Estimate(key, (start[0] + dx - 200, start[1] + dy + 300))
        assert measure([truth], [Estimate(key, velocity((dx * 2, dy * 2)))])["mean"] == 0
    truth = Estimate(key, (3, 0))
    scores = measure([truth], [Estimate(key, velocity((0, 8)))])
    assert scores["match_mean"] == scores["p90"] == scores["median"] == 5
    assert scores["mae"] == 3.5 and scores["rmse"] == math.sqrt(12.5)


def test_equal_match_weight_and_key_contract():
    a = Estimate(("a", 1, 0), (0, 0))
    b = Estimate(("b", 1, 0), (0, 0))
    c = Estimate(("b", 1, 1), (0, 0))
    scores = measure([a, b, c], [Estimate(a.key, (9, 0)), b, c])
    assert scores["match_mean"] == 4.5 and scores["mean"] == 3
    assert scores["p90"] == pytest.approx(7.2)
    for left, right in [
        ([], []),
        ([a], []),
        ([a], [b]),
        ([a, a], [a, a]),
        ([b, a], [b, a]),
        ([a], [Estimate(a.key, (math.nan, 1))]),
    ]:
        with pytest.raises(ValueError):
            measure(left, right)
