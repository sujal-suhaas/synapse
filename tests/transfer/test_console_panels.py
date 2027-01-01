"""Exercise the limited projection without using private artifacts."""

import pytest

from synapse.agents.lanes import Lane
from synapse.agents.team import UNKNOWN, View
from synapse.api.independent import independent_report, project
from synapse.api.layouts import layout_report
from synapse.core.jobs.domain import Fault
from synapse.evaluation.transfer import MODELS


def test_visible_threat_order_and_hidden_target():
    away = (True, 3.0, -0.5)
    near = (True, 5.0, 0.2)
    for contacts in ((away, near), (near, away)):
        obs = View(0, (True, 5.0, 0.0), UNKNOWN, contacts, True)
        assert Lane(0).decide(obs)[2] == 1
        assert Lane(0, "tracked").decide(obs)[2] == -1
    assert Lane(0).decide(View(0, UNKNOWN, UNKNOWN, (away, near), True))[2] == -1


def test_approach_uses_initial_local_bearing():
    lane = Lane(0)
    action = lane.decide(View(0, (True, 7.0, 0.1), UNKNOWN, (UNKNOWN, UNKNOWN), False))
    assert lane.offset and action[:2] == (1, 0)
    with pytest.raises(ValueError, match="stale"):
        lane.decide(View(0, UNKNOWN, UNKNOWN, (UNKNOWN, UNKNOWN), False))


def test_no_completion_and_damaged_evidence(tmp_path):
    for report, relative in (
        (independent_report, "checkpoints/independent/panel-1"),
        (layout_report, "storage/simulation/layouts/probe-3"),
    ):
        run = tmp_path / relative
        run.mkdir(parents=True)
        assert report(tmp_path) is None
        (run / "complete.json").write_bytes(b"{}")
        with pytest.raises(Fault) as err:
            report(tmp_path)
        assert err.value.status == 409


def test_equal_match_projection_excludes_private_fields():
    rates = ("hz8", "hz4")
    matches = []
    for i in range(1, 6):
        row = dict(rounds=1, windows=i, players_2v2=0, anchors="private")
        for rate in rates:
            row[rate] = dict(scores={m: dict(overall=dict(mean=i)) for m in MODELS})
        matches.append(row)
    overall = {m: {r: dict(mean=3) for r in rates} for m in MODELS}
    overall["team"]["gain_over_velocity"] = dict(interval=[-1, 1])
    scores = dict(matches=matches, summary=dict(rounds=5, overall=dict(windows=15, **overall)))
    names = [f"Match {i}" for i in range(5)]
    resources = dict(seconds=1, peak_bytes=32)
    result = project(scores, names, resources)
    assert result.hz8 == [3, 3, 3] and "private" not in result.model_dump_json()
    with pytest.raises(ValueError):
        project(scores, ["../private", *names[1:]], resources)
    with pytest.raises(ValueError):
        project(scores, names[:-1], resources)
    overall["team"]["hz8"]["mean"] = 4
    with pytest.raises(ValueError, match="weighting"):
        project(scores, names, resources)
