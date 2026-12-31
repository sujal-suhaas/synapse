import pytest

from synapse.evaluation.layouts import compare, layout, play
from synapse.evaluation.squad import game


@pytest.mark.parametrize(
    ("old", "new", "passed"), [(35, 30, True), (36, 30, False), (29, 29, False)]
)
def test_thresholds_and_side_pairing(old, new, passed):
    def rows(wins):
        return [dict(seed=i // 2, side=i % 2, outcome=int(i < wins)) for i in range(50)]

    assert compare(0, rows(old), rows(new), [1])["passed"] is passed
    with pytest.raises(ValueError):
        compare(0, rows(old), rows(new)[::-1], [1])


def test_matched_reference_has_identical_events():
    for side in (0, 1):
        assert (
            play(layout(314, 0), side, True, [])["digest"] == game(314, side, False, [])["digest"]
        )
    with pytest.raises(ValueError):
        layout(314, 2)
