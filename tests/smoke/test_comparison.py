"""Review matched synthetic reports without a tensor dependency or a live device."""

from __future__ import annotations

import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import pytest

from synapse.monitoring.review import review
from synapse.monitoring.telemetry import Halt

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/bench/compare.py"
IDS = [f"{i:032x}" for i in range(1, 6)]


def _trial(batch: int, sustained: bool) -> dict[str, Any]:
    seconds = 60 if sustained else 1
    counts = [100] * 5 if not sustained else [100] * 9 + [85]
    total = sum(counts)
    return {
        "batch": batch,
        "warmup": 10,
        "iterations": total,
        "forward": {"count": total},
        "backward": {"count": total},
        "checksum": [0.5, 0.25],
        "timed_s": seconds * len(counts),
        "examples_per_second": batch * total / (seconds * len(counts)),
        "blocks": [
            {
                "block": i,
                "seconds": seconds,
                "iterations": n,
                "examples_per_second": batch * n / seconds,
            }
            for i, n in enumerate(counts, 1)
        ],
    }


@pytest.fixture
def reports(tmp_path: Path) -> Path:
    folder = tmp_path / ".runtime/diagnostics"
    folder.mkdir(parents=True)
    config = json.loads((ROOT / "configs/hardware/diagnostic.json").read_text(encoding="utf8"))
    for i, run_id in enumerate(IDS):
        sustained = i == 4
        device = "cpu" if i < 2 else "cuda"
        trials = [_trial(b, sustained) for b in ([32] if sustained else config["batches"])]
        report = {
            "schema": 1,
            "status": "passed",
            "stage": "complete",
            "run_id": run_id,
            "requested_device": device,
            "mode": "sustained" if sustained else "sweep",
            "device": {"target": device, "model": "local-label-should-stay-private"},
            "torch": "fixture",
            "config": config,
            "config_sha256": "a" * 64,
            "limits_sha256": "b" * 64,
            "lock_sha256": "c" * 64,
            "workload_sha256": "d" * 64,
            "dtype": "float32",
            "threads": 1,
            "loader_workers": 0,
            "trials": trials,
            "completed_steps": sum(1 + row["warmup"] + row["iterations"] for row in trials),
        }
        line = json.dumps({"event": "result", "report": report})
        (folder / f"{run_id}.jsonl").write_text(line + "\n", encoding="utf8")
    return tmp_path


def test_compare_with_slowdown_and_reviewed_svg(reports: Path) -> None:
    result = review(reports, IDS[:4], IDS[4])
    assert result["selected_batches"] == {"cpu": 32, "cuda": 32}
    assert result["sustained"]["investigate"] is True
    assert result["sustained"]["change_percent"] == pytest.approx(-15)
    run = subprocess.run(
        [sys.executable, str(SCRIPT), "--cpu", *IDS[:2], "--cuda", *IDS[2:4], "--svg"],
        cwd=reports,
        capture_output=True,
        check=True,
        timeout=15,
    )
    svg = ET.fromstring(run.stdout)
    assert svg.attrib["role"] == "img"
    assert len(svg.findall(".//{*}rect")) == 9
    assert "3,200.0" in "".join(svg.itertext())
    assert b"local-label" not in run.stdout
    assert not any(key.encode() in run.stdout for key in IDS)


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("lock_sha256", "f" * 64),
        ("stage", "control"),
        ("completed_steps", 1),
        ("threads", 2),
        ("loader_workers", 1),
        ("status", "stopped"),
    ],
)
def test_reject_inconsistent_report(reports: Path, key: str, value: object) -> None:
    file = reports / ".runtime/diagnostics" / f"{IDS[2]}.jsonl"
    record = json.loads(file.read_text(encoding="utf8"))
    record["report"][key] = value
    file.write_text(json.dumps(record) + "\n", encoding="utf8")
    with pytest.raises(Halt):
        review(reports, IDS[:4])
