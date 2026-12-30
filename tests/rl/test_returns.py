import pytest

from synapse.reinforcement.ppo.returns import Sample, advantages


def test_reset_and_bootstrap():
    a = Sample(1, 0, 2, False, False, True)
    b = Sample(4, 2, 123, True, False, False)
    c = Sample(1, 2, 3, False, True, True)
    assert advantages([a, b, c]) == pytest.approx(
        [1 + 0.99 * 2 + 0.99 * 0.95 * 2, 2, 1 - 2 + 0.99 * 3]
    )
    for rows in (
        [a],
        [b],
        [a, b, c._replace(start=False)],
        [c._replace(terminal=True)],
        [c._replace(value=float("nan"))],
    ):
        with pytest.raises(ValueError):
            advantages(rows)


def test_all_bounded_scenarios():
    from synapse.reinforcement.transfer import course

    for first in (85000, 145000, 215000, 400000, 500000):
        for seed in range(first, first + 4096):
            course(seed)
    from synapse.reinforcement.curriculum import seeds
    from synapse.reinforcement.curriculum.trials import setup

    for level in range(1, 9):
        for panel in (0, 1):
            for seed in seeds(level, panel):
                setup(level, seed)
