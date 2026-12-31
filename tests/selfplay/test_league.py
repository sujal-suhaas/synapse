from collections import Counter
from dataclasses import replace
from random import Random

import pytest

from synapse.selfplay.league import (
    Match,
    bounds,
    cycles,
    ordered,
    play,
    rate,
    replay,
    retained,
    schedule,
)
from synapse.selfplay.population import PANEL, Frozen, Pool, digest, training
from synapse.selfplay.training import Round


def test_pool():
    recent = Frozen("a", "recent", "track")
    pool = training((recent, replace(recent, name="b", bucket="older")))
    draws = [pool.draw(1, i) for i in range(5000)]
    assert draws == [pool.draw(1, i) for i in range(5000)]
    counts = Counter(m.bucket for m, _, _ in draws)
    for key, target in zip(
        ("recent", "older", "script", "random"), (0.4, 0.3, 0.2, 0.1), strict=True
    ):
        assert abs(counts[key] / 5000 - target) < 0.025
    assert training(()).mass() == (0, 0, 20, 10)
    for policies in ((), PANEL, (recent, recent)):
        with pytest.raises(ValueError):
            Pool(policies)
    with pytest.raises(ValueError):
        replace(recent, contract=("unknown",))


def test_restart():
    pool = training(())
    binding = pool.version()
    a = Round(0, pool)
    for _ in range(5):
        a.episode()
    data = a.snapshot()
    signature = digest(data)
    b = Round.restore(pool, data, signature)
    for _ in range(5):
        a.episode()
        b.episode()
    assert a.snapshot() == b.snapshot()
    assert binding == pool.version()
    with pytest.raises(ValueError):
        b.freeze()
    with pytest.raises(ValueError):
        Round.restore(pool, {**data, "cursor": 7}, signature)
    with pytest.raises(ValueError):
        Round.restore(training((Frozen("b", "older", "rush"),)), data, signature)


def test_rating_and_pairs():
    assert rate(1500, 1500, 0.5) == (1500, 1500)
    assert rate(1500, 1500, 1) == (1508, 1492)
    assert bounds([0.5] * 50) == (0.5, 0.5)
    assert cycles({("a", "b"): 1, ("b", "c"): 1, ("c", "a"): 1}) == [["a", "b", "c"]]
    records = [Match(a, b, s, 0, "timeout", (), "") for a, b, s in schedule()]
    shuffled = records.copy()
    Random(9).shuffle(shuffled)
    assert ordered(shuffled + shuffled[:5]) == records
    with pytest.raises(ValueError):
        ordered(records[:-1])
    with pytest.raises(ValueError):
        ordered(records + [records[0]._replace(result=1)])
    assert retained({"G1": [50, 50], "G2": [45, 45]})
    for counts in ({}, {"G1": [1, 1], "G2": [50]}, {"G1": [50, 50], "G2": [44, 45]}):
        assert not retained(counts)


def test_saved_actions():
    match = play(PANEL[0], PANEL[2], 700013)
    assert replay(match)[-1].result == match.result
    with pytest.raises(ValueError):
        replay(match._replace(binding="bad"))
