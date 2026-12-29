"""Validate private reports and compare repeated sweeps without rerunning a workload."""

from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

from .telemetry import Halt
from .workload import compare

KEYS = (
    "config",
    "config_sha256",
    "limits_sha256",
    "lock_sha256",
    "workload_sha256",
    "dtype",
    "threads",
    "loader_workers",
)


def read_report(root: Path, run_id: str) -> dict[str, Any]:
    if re.fullmatch("[a-f0-9]{32}", run_id) is None:
        raise Halt("invalid_run_id")
    folder = root / ".runtime/diagnostics"
    path = folder / f"{run_id}.jsonl"
    if (
        path.resolve(strict=True) != root.resolve() / ".runtime/diagnostics" / path.name
        or not path.is_file()
        or path.stat().st_size > 9 * 2**20
    ):
        raise Halt("invalid_trace")
    with path.open(encoding="utf-8") as stream:
        record = None
        for line in stream:
            record = json.loads(line)
            if not isinstance(record, dict):
                raise Halt("invalid_trace")
    if not record or record.get("event") != "result" or not isinstance(record.get("report"), dict):
        raise Halt("incomplete_trace")
    report: dict[str, Any] = record["report"]
    if (
        report["run_id"] != run_id
        or report["schema"] != 1
        or report["status"] != "passed"
        or report["stage"] != "complete"
        or report["mode"] not in ("sweep", "sustained")
    ):
        raise Halt("unverified_trace")
    # Each shape also performs one cold step and the configured number of warm-ups.
    if report["completed_steps"] != sum(
        1 + row["warmup"] + row["iterations"] for row in report["trials"]
    ):
        raise Halt("inconsistent_step_count")
    return report


def choose(rates: dict[int, tuple[float, float]]) -> int:
    if not rates or any(not math.isfinite(v) or v <= 0 for run in rates.values() for v in run):
        raise Halt("invalid_rate")
    best = max(rates, key=lambda b: (min(rates[b]), -b))
    lower = min(rates[best])
    return min(
        batch for batch, pair in rates.items() if min(pair) >= 0.95 * lower or max(pair) >= lower
    )


def validate_trial(
    row: dict[str, Any], *, sustained: bool, config: dict[str, Any] | None = None
) -> float:
    warmup, count, steps, seconds = 10, 5, 30, 0.5
    if config is not None:
        warmup = config["warmup"]
        count = config["blocks"]
        steps = config["minimum_steps"]
        seconds = config["minimum_block_seconds"]
        if not (
            10 <= warmup <= 50
            and row["warmup"] == warmup
            and 5 <= count <= 10
            and 30 <= steps <= 500
            and 0.5 <= seconds <= 3
            and config["sustained_seconds"] == 600
        ):
            raise Halt("invalid_protocol")
    blocks = row["blocks"]
    if len(blocks) != (10 if sustained else count):
        raise Halt("incomplete_blocks")
    for index, block in enumerate(blocks, 1):
        if (
            block["block"] != index
            or type(block["iterations"]) is not int
            or block["iterations"] < steps
            or not math.isfinite(block["seconds"])
            or block["seconds"] < (60 if sustained else seconds)
            or not math.isclose(
                block["examples_per_second"], row["batch"] * block["iterations"] / block["seconds"]
            )
        ):
            raise Halt("invalid_block")
    n = sum(b["iterations"] for b in blocks)
    elapsed = sum(b["seconds"] for b in blocks)
    rate = float(row["examples_per_second"])
    if (
        n != row["iterations"]
        or n != row["forward"]["count"]
        or n != row["backward"]["count"]
        or not math.isclose(elapsed, row["timed_s"])
        or not math.isclose(rate, row["batch"] * n / elapsed)
    ):
        raise Halt("inconsistent_totals")
    return rate


def review(root: Path, ids: list[str], sustained: str | None = None) -> dict[str, Any]:
    if len(ids) != 4 or len(set(ids)) != 4:
        raise Halt("four_distinct_sweeps_required")
    runs = [read_report(root, key) for key in ids]
    cpu, gpu = runs[:2], runs[2:]
    for name, pair in (("cpu", cpu), ("cuda", gpu)):
        for run in pair:
            if (
                run["requested_device"] != name
                or run["mode"] != "sweep"
                or run["device"] != pair[0]["device"]
                or run["torch"] != pair[0]["torch"]
                or any(run[k] != runs[0][k] for k in KEYS)
                or [r["batch"] for r in run["trials"]] != [1, 8, 16, 32]
            ):
                raise Halt("incomparable_reports")
    rates: dict[str, dict[int, tuple[float, float]]] = {"cpu": {}, "cuda": {}}
    for rows in zip(*(run["trials"] for run in runs), strict=True):
        for row in rows:
            compare(rows[0]["checksum"], row["checksum"])
        a, b, c, d = [
            validate_trial(row, sustained=False, config=runs[0]["config"]) for row in rows
        ]
        batch = rows[0]["batch"]
        rates["cpu"][batch] = (a, b)
        rates["cuda"][batch] = (c, d)
    chosen = {name: choose(series) for name, series in rates.items()}
    summary: dict[str, Any] = {
        "rates_examples_per_second": rates,
        "selected_batches": chosen,
        "checksums": "within_tolerance",
        "sustained": None,
    }
    if sustained:
        long = read_report(root, sustained)
        if (
            long["mode"] != "sustained"
            or long["requested_device"] != "cuda"
            or long["device"] != gpu[0]["device"]
            or long["torch"] != gpu[0]["torch"]
            or any(long[k] != runs[0][k] for k in KEYS)
            or len(long["trials"]) != 1
        ):
            raise Halt("incomparable_stability_run")
        row = long["trials"][0]
        if row["batch"] != chosen["cuda"]:
            raise Halt("unexpected_stability_batch")
        reference = next(x for x in cpu[0]["trials"] if x["batch"] == row["batch"])
        compare(reference["checksum"], row["checksum"])
        speed = validate_trial(row, sustained=True, config=long["config"])
        first = row["blocks"][0]["examples_per_second"]
        last = row["blocks"][-1]["examples_per_second"]
        change = 100 * (last / first - 1)
        summary["sustained"] = {
            "seconds": row["timed_s"],
            "examples_per_second": speed,
            "change_percent": change,
            "investigate": change < -10,
        }
    return summary
