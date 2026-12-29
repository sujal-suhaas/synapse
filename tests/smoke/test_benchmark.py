"""Synthetic measurements and refusal paths only. No physical device or torch needed."""

import io
import json
import sqlite3
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

from synapse.core.resources import Profile
from synapse.monitoring import benchmark as bench
from synapse.monitoring.review import choose, read_report, review, validate_trial
from synapse.monitoring.telemetry import Halt, Sample, guard, summarize
from synapse.monitoring.workload import (
    Protocol,
    SimulatedPressure,
    compare,
    percentiles_ns,
    recovery,
)

LIMITS = Profile.load(Path("configs/hardware/laptop.json"))
PLAN = Protocol.load(Path.cwd())
G = 10**9
SAFE = Sample(0, True, G, 6 * G, 100 * G, None, 100, 200, G, 4 * G, 0, 56, False, False, 5.1)


@pytest.mark.parametrize(
    ("field", "value", "reason"),
    [
        ("plugged", None, "power"),
        ("plugged", False, "power"),
        ("rss_bytes", 16 * G, "process_memory"),
        ("rss_bytes", None, "process_memory"),
        ("ram_available_bytes", 4 * G - 1, "system_memory"),
        ("disk_free_bytes", 75 * G - 1, "disk_reserve"),
        ("reserved_bytes", 4_500_000_000, "allocator_limit"),
        ("gpu_free_bytes", None, "device_memory"),
        ("gpu_free_bytes", G, "device_memory"),
        ("thermal_warning", True, "vendor_warning"),
        ("power_brake", True, "vendor_warning"),
        ("temperature_c", 80, "temperature"),
        ("thermal_warning", None, "missing_thermal"),
        ("temperature_c", None, "missing_thermal"),
    ],
)
def test_pressure_guards(field: str, value: object, reason: str) -> None:
    reading = replace(SAFE, **{field: value})
    with pytest.raises(Halt, match=reason):
        guard(reading, LIMITS, gpu=True, stop_c=80)
    guard(SAFE, LIMITS, gpu=True, stop_c=80)


def test_unknown_optional_sensor_and_zero_load() -> None:
    samples = [replace(SAFE, power_w=None), replace(SAFE, elapsed_s=1.2, power_w=None)]
    results = summarize(samples, gpu=True)
    assert results["power_w"] == {"count": 0, "reason": "unavailable"}
    assert results["gpu_utilization_percent"]["maximum"] == 0
    assert results["max_sample_gap_s"] == pytest.approx(1.2)
    assert "gpu_used_bytes" not in summarize(samples, gpu=False)
    assert summarize([], gpu=True)["samples"] == 0


def test_pressure_simulation_caps_retries() -> None:
    step = Mock(side_effect=[SimulatedPressure, SimulatedPressure, None])
    trace = recovery(step)
    assert [s["batch"] for s in trace] == [32, 16, 8]
    assert trace[-1]["status"] == "finite"
    fail = Mock(side_effect=SimulatedPressure)
    with pytest.raises(Halt, match="retry_limit"):
        recovery(fail)
    assert fail.call_count == 3
    real_oom = Mock(side_effect=MemoryError)
    with pytest.raises(MemoryError):
        recovery(real_oom)
    assert real_oom.call_count == 1


def test_quantiles_and_numerics() -> None:
    result = percentiles_ns([3_000_000, 1_000_000, 2_000_000])
    assert result["p50_ms"] == 2.0
    assert result["p95_ms"] == pytest.approx(2.9)
    assert percentiles_ns([100])["p95_ms"] == pytest.approx(0.0001)
    with pytest.raises(Halt):
        percentiles_ns([])
    compare([1.0, 2.0], [1.00001, 2.0001])
    for bad in ([0.0, 0.1], [1.0, float("nan")], [1.0, float("inf")], []):
        with pytest.raises(Halt):
            compare([1.0, 2.0], bad)


def test_protocol_and_duration(tmp_path: Path) -> None:
    folder = tmp_path / "configs/hardware"
    folder.mkdir(parents=True)
    config = folder / "diagnostic.json"
    values = json.loads(Path("configs/hardware/diagnostic.json").read_text())
    for field, value in [
        ("sustained_seconds", 1),
        ("temperature_stop_c", 95),
        ("batches", [1024]),
        ("recovery_attempts", 4),
    ]:
        config.write_text(json.dumps({**values, field: value}))
        with pytest.raises(Halt):
            Protocol.load(tmp_path)
    session = bench.Session(LIMITS, PLAN, Mock(), io.StringIO(), -1)
    with pytest.raises(Halt, match="duration"):
        session.check()


def test_interruption_keeps_evidence_and_releases_hold(tmp_path: Path) -> None:
    for name in (
        "configs/hardware/diagnostic.json",
        "configs/hardware/laptop.json",
        "uv.lock",
        "src/synapse/monitoring/workload.py",
    ):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(Path(name).read_bytes())

    def interrupt(*args: object) -> None:
        raise KeyboardInterrupt

    with (
        patch.object(bench.Reservations, "_free", return_value=150 * G),
        patch.object(bench, "_execute", side_effect=interrupt),
    ):
        code, result = bench.benchmark(tmp_path, "cpu", "sweep")
    assert code == 2 and result["reason"] == "interrupted"
    trace = (tmp_path / ".runtime/diagnostics" / f"{result['run_id']}.jsonl").read_text()
    assert "interrupted" in trace and str(tmp_path) not in trace
    db = sqlite3.connect(tmp_path / ".runtime/reservations/holds.sqlite3")
    try:
        assert db.execute("SELECT COUNT(*) FROM holds").fetchone()[0] == 0
    finally:
        db.close()


def test_invalid_batch_writes_no_trace() -> None:
    code, result = bench.benchmark(Path.cwd(), "cuda", "sustained", 1024)
    assert code == 2 and result["reason"] == "invalid_batch_or_mode"


def test_session_checks_pressure_before_step() -> None:
    sensors = Mock()
    sensors.device = SimpleNamespace(index=0)
    sensors.sample.return_value = replace(SAFE, thermal_warning=True)
    session = bench.Session(LIMITS, PLAN, sensors, io.StringIO(), 1)
    job = Mock()
    with pytest.raises(Halt, match="vendor_warning"):
        session.step(job)
    job.step.assert_not_called()
    assert session.completed == 0


def test_trial_reports_measured_counts_and_pressure_without_wait() -> None:
    sensors = Mock()
    sensors.device = SimpleNamespace(index=None)
    sensors.sample.return_value = SAFE
    session = bench.Session(
        LIMITS, replace(PLAN, minimum_block_seconds=0), sensors, io.StringIO(), 10
    )
    job = Mock(reference=(1, 2))
    job.prepare.return_value = None
    job.step.return_value = (1000, 2000)
    job.peaks.return_value = {}
    result = session.trial(job, 1, sustained=False)
    assert result["iterations"] == 150
    assert session.completed == 161
    assert result["forward"]["count"] == 150
    assert len(result["blocks"]) == 5
    assert result["timed_s"] > 0
    assert session.pressure(job)[-1]["batch"] == 8
    # Very short blocks are useful for the unit test but cannot pass review.
    with pytest.raises(Halt, match="invalid_block"):
        validate_trial(result, sustained=False)


def test_candidate_ties_and_variation() -> None:
    assert choose({8: (95.0, 95.0), 16: (100.0, 105.0)}) == 8
    assert choose({8: (78.0, 101.0), 16: (100.0, 105.0)}) == 8
    assert choose({8: (78.0, 94.0), 16: (100.0, 105.0)}) == 16
    with pytest.raises(Halt):
        choose({1: (0, 0)})


def test_reject_malformed_and_duplicate_traces(tmp_path: Path) -> None:
    with pytest.raises(Halt, match="invalid_run_id"):
        read_report(tmp_path, "../outside")
    with pytest.raises(Halt, match="distinct"):
        review(tmp_path, ["a" * 32] * 4)
    run_id = "d" * 32
    folder = tmp_path / ".runtime/diagnostics"
    folder.mkdir(parents=True)
    (folder / f"{run_id}.jsonl").write_text('{"event":"sample"}\n', encoding="utf8")
    with pytest.raises(Halt, match="incomplete_trace"):
        read_report(tmp_path, run_id)


def test_inconsistent_time_and_count() -> None:
    row = {
        "batch": 8,
        "iterations": 150,
        "timed_s": 5,
        "examples_per_second": 240,
        "forward": {"count": 150},
        "backward": {"count": 150},
        "blocks": [
            {"block": i, "seconds": 1.0, "iterations": 30, "examples_per_second": 240}
            for i in range(1, 6)
        ],
    }
    assert validate_trial(row, sustained=False) == 240
    with pytest.raises(Halt, match="inconsistent_totals"):
        validate_trial({**row, "iterations": 149}, sustained=False)
    with pytest.raises(Halt, match="incomplete_blocks"):
        validate_trial(row, sustained=True)
    row["blocks"][1]["block"] = 1
    with pytest.raises(Halt, match="invalid_block"):
        validate_trial(row, sustained=False)
