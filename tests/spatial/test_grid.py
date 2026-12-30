"""Synthetic landmark, clock and local-only API checks."""

from dataclasses import replace
from math import dist
from pathlib import Path

import pytest

from synapse.spatial.calibration import GRID, calibration
from synapse.spatial.grid import Point, View, intervals
from tests.api.test_service import service


def test_corners_cardinals_distance_and_zoom() -> None:
    view = View(GRID, 0.5, 14, 26)
    for xy, uv in [
        ((-800, 450), (14, 26)),
        ((800, 450), (814, 26)),
        ((-800, -450), (14, 476)),
        ((800, -450), (814, 476)),
        ((0, 0), (414, 251)),
    ]:
        assert view.screen(*xy) == uv
        assert view.world(*uv) == xy
    assert dist(view.screen(1, 2), view.screen(4, 6)) == 2.5
    pivot = (135.2, 200.75)
    zoomed = view.zoom(*pivot, 2.4)
    assert zoomed.screen(*view.world(*pivot)) == pytest.approx(pivot)
    for x in range(-800, 801, 37):
        for y in range(-450, 451, 31):
            screen = zoomed.screen(x, y)
            assert dist(screen, zoomed.screen(*zoomed.world(*screen))) < 0.5


def test_cells_and_floors() -> None:
    assert GRID.cell_at(800, 450) == (31, 17)
    assert GRID.cell_at(-750, -400) == (1, 1)
    assert [GRID.level(z) for z in (63, 64, None)] == ["lower", "upper", "unknown"]
    with pytest.raises(ValueError):
        GRID.cell_at(801, 0)
    with pytest.raises(ValueError):
        GRID.cell_at(float("nan"), 0)
    with pytest.raises(ValueError):
        GRID.level(float("inf"))
    with pytest.raises(ValueError):
        replace(GRID, cell=0)
    with pytest.raises(ValueError):
        View(GRID, 0, 0, 0)


def test_interval_reasons() -> None:
    a = Point(0, 0, 0, 0, 90, 1)
    b = replace(a, us=100000, x=1)

    def reason(p: Point) -> str | None:
        return intervals(GRID, [a, p], max_us=150000, max_speed=200)[0].reason

    assert reason(b) is None
    assert reason(replace(b, us=200000)) == "gap"
    assert reason(replace(b, x=100)) == "jump"
    assert reason(replace(b, round_no=2)) == "round"
    assert reason(replace(b, alive=False)) == "life"
    assert reason(replace(b, life=2)) == "life"
    with pytest.raises(ValueError, match="invalid_clock"):
        reason(a)


def test_conservation_and_reproducibility() -> None:
    fixture = calibration()
    assert fixture == calibration()
    for t, valid in zip(fixture.tracks, [12000000, 11900000], strict=True):
        assert len(t.points) == 121 and len(t.spans) == 120
        assert sum(s.us for s in t.spans) == t.points[-1].us - t.points[0].us
        assert sum(s.us for s in t.spans if not s.reason) == valid
    assert sum(s.us for s in fixture.tracks[1].spans if s.level == "unknown") == 900000


def test_private_route(tmp_path: Path) -> None:
    with service(tmp_path) as c:
        path = "/maps/calibration"
        c.call(path, expected=401)
        c.pair()
        page = c.call(path)
        assert set(page) == {"kind", "profile", "tracks", "step_us", "schema"}
        assert page["kind"] == "generated" and page["profile"]["map_id"] == "calibration"
        assert len(page["tracks"]) == 2
        assert c.call("/demos")["total"] == 0
