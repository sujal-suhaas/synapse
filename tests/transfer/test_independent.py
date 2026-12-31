from copy import deepcopy

import pytest

from synapse.evaluation.independent import separate
from synapse.parsing.round_review import review


def test_restart_omission_requires_exact_reference():
    accepted = [[1, 10, 20], [37, 40, 50]]
    args = ([1, 21, 32, 37], [10, 30, 40], [0, 20, 32, 37, 50])
    assert review(accepted, *args) == ([10, 40], [20, 50], 1)
    with pytest.raises(ValueError):
        review([[1, 10, 20], [37, 40, 51]], *args)
    with pytest.raises(ValueError):
        review(accepted, [1, 15, 21, 32, 37], args[1], args[2])
    with pytest.raises(ValueError):
        review(accepted, args[0], [10, 10, 40], args[2])


def test_match_overlap_and_unknown_build():
    rows = [
        dict(
            match=f"m{i}",
            archive=f"a{i}",
            demo_sha=f"d{i}",
            demo=f"i{i}",
            build=10772,
            protocol=14165,
        )
        for i in range(5)
    ]
    used = {f"x{i}" for i in range(5)}
    separate(rows, used, used)
    for key, value in (
        ("match", "x0"),
        ("demo_sha", "x1"),
        ("match", "m1"),
        ("archive", "a1"),
        ("demo", "i2"),
        ("protocol", 1),
        ("build", 1),
    ):
        bad = deepcopy(rows)
        bad[0][key] = value
        with pytest.raises(ValueError):
            separate(bad, used, used)
    with pytest.raises(ValueError):
        separate(rows[:-1], used, used)
