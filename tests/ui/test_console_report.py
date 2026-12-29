"""Reader-only fixtures. No browser, hardware, diagnostics or private traces required."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from scripts.bench.console_report import ACTIONS, SIZES, load_report, summarize, summary
from synapse.core.jobs.domain import PRESETS, WINDOWS, segment

RUN = "a" * 32


@pytest.fixture()
def evidence():
    # All data below are synthetic boundary cases for the parser only.
    start = datetime(2020, 1, 1, tzinfo=UTC)
    events = [1.0] * 1450
    n = PRESETS["quick"]
    frame = {
        "plugged": True,
        "ram_available_bytes": 4_000_000_000,
        "disk_free_bytes": 75_000_000_000,
        "cpu_percent": 10,
        "gpu_percent": 5,
        "gpu_temperature_c": 62,
        "cpu_temperature_c": None,
        "gpu_power_w": None,
        "runner_tree_rss": 128000000,
        "vram_free_bytes": 2048000000,
        "missing": {"gpu_power_w": "sensor_unavailable", "cpu_temperature_c": "no_cpu_thermometer"},
        "thermal_throttle": False,
        "power_brake": False,
    }
    return {
        "meta": {
            "passed": True,
            "smoke": False,
            "stage": "complete",
            "started": start.isoformat(),
            "base_revision": "a" * 40,
            "cold_ms": 1000,
            "event_cursor": len(events),
            "id": RUN,
            "mean_error_mm": [sum(segment(i) for i in range(n)) / (n * WINDOWS)],
        },
        "summary": {
            "quick_jobs": 50,
            "event_gaps": 0,
            "event_duplicates": 0,
            "misses": 0,
            "dropped_readings": 0,
            "samples": 700,
            "elapsed_s": 700,
            "event_ms": summary(events),
            "last_event": len(events),
        },
        "event_ms": events,
        "completion_s": [13] * 50,
        "frames": [
            {**frame, "recorded_at": (start + timedelta(seconds=i)).isoformat(), "sequence": i + 1}
            for i in range(700)
        ],
        "histories": [{"width": w, "height": h, "jobs": 50, "points": 286} for w, h in SIZES],
        "blocks": [
            {"width": w, "height": h, "kind": kind, "block": block, "ms": list(range(1, 31))}
            for w, h in SIZES
            for kind in ACTIONS
            for block in range(1, 6)
        ],
    }


def test_aggregate_boundaries(evidence):
    # Equality with the target fails the strict under-100-ms test.
    for block in evidence["blocks"][:5]:
        block["ms"][-2:] = [100, 101]
    result = summarize(evidence)
    assert result["counters"]["cpu_temperature_c"] == {"n": 0}
    assert result["events_ms"]["n"] == 1450
    assert len(result["actions"]) == 8
    first, second, http = result["actions"][:3]
    assert first["p95"] == 100 and first["met"] is False
    assert (
        second["n"] == 150
        and second["p50"] == 15.5
        and second["p95"] == 29
        and second["met"] is True
    )
    assert http["met"] is None


@pytest.mark.parametrize(
    ("path", "bad"),
    [
        (("meta", "smoke"), True),
        (("meta", "stage"), "history"),
        (("meta", "mean_error_mm"), [0.0]),
        (("meta", "event_cursor"), 1451),
        (("summary", "event_duplicates"), 1),
        (("summary", "misses"), None),
        (("summary", "samples"), 699),
        (("frames", 25, "sequence"), 25),
        (("frames", 26, "plugged"), False),
        (("frames", 40, "thermal_throttle"), True),
        (("frames", 41, "gpu_temperature_c"), 75),
        (("frames", 42, "ram_available_bytes"), 3_999_999_999),
        (("histories", 0, "points"), 285),
        (("histories", 1, "jobs"), 49),
        (("completion_s", 5), 40.01),
        (("blocks", 1, "block"), 1),
        (("blocks", 3, "ms"), [1] * 29),
        (("blocks", 9, "ms", 2), float("nan")),
        (("blocks", 14, "ms", 10), True),
        (("event_ms", 1), -1),
    ],
)
def test_inconsistent_evidence_is_refused(evidence, path, bad):
    target = evidence
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = bad
    with pytest.raises(ValueError):
        summarize(evidence)


def test_review_checks_the_actual_build_locks_and_driver(tmp_path: Path, evidence):
    for run in ("../console", "2" * 31, "?" * 32, "A" * 32):
        with pytest.raises(ValueError):
            load_report(tmp_path, run)
    files = (
        "uv.lock",
        "frontend/package-lock.json",
        "tests/ui/measure_console.py",
        "frontend/dist/assets/index-a.js",
        "frontend/dist/assets/index-b.css",
    )
    digests = []
    for name in files:
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(name.encode())
        digests.append(hashlib.sha256(target.read_bytes()).hexdigest())
    evidence["meta"].update(
        locks=digests[:2], driver_sha256=digests[2], client={".js": digests[3], ".css": digests[4]}
    )
    trace = tmp_path / ".runtime/diagnostics/console" / f"latency-{RUN}.json"
    trace.parent.mkdir(parents=True)
    trace.write_text(json.dumps(evidence), encoding="utf8")
    assert load_report(tmp_path, RUN) == summarize(evidence)
    for name in files:
        (tmp_path / name).write_bytes(b"drift")
        with pytest.raises(ValueError):
            load_report(tmp_path, RUN)
        (tmp_path / name).write_bytes(name.encode())
