"""Validate a private full console trial and print only its aggregate results."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from datetime import datetime
from pathlib import Path
from statistics import median
from typing import Any

from synapse.core.jobs.domain import PRESETS, WINDOWS, Fault, Object, segment
from synapse.core.resources import Refused
from synapse.storage.files import directory, inspect_file

SIZES = ((1366, 768), (1920, 1080))
ACTIONS = ("filter", "focus", "snapshot", "timeline")


def require(check: bool) -> None:
    if not check:
        raise ValueError("Invalid timing evidence")


def series(values: object, n: int) -> list[float]:
    if type(n) is not int or not isinstance(values, list) or len(values) != n or n < 1:
        raise ValueError("Unexpected sample count")
    result = []
    for value in values:
        require(type(value) in {int, float} and 0 <= value < 2**63 and math.isfinite(value))
        result.append(float(value))
    return result


def percentile(values: list[float]) -> float:
    return sorted(values)[math.ceil(0.95 * len(values)) - 1]


def summary(values: list[float]) -> Object:
    return {
        "n": len(values),
        "p50": round(median(values), 3),
        "p95": round(percentile(values), 3),
        "max": round(max(values), 3),
    }


def summarize(data: Object) -> Object:
    meta = data["meta"]
    totals = data["summary"]
    require(meta["passed"] is True and meta["smoke"] is False and meta["stage"] == "complete")
    require(datetime.fromisoformat(meta["started"]).tzinfo is not None)
    require(re.fullmatch("[a-f0-9]{40}", meta["base_revision"]) is not None)
    elapsed, cold = series([totals["elapsed_s"], meta["cold_ms"]], 2)
    require(0 < elapsed <= 1500 and 0 < cold < 120000)
    require(len(data["blocks"]) == 40 and totals["quick_jobs"] == 50)
    for key in ("misses", "event_gaps", "event_duplicates", "dropped_readings"):
        require(type(totals[key]) is int and totals[key] == 0)
    count = PRESETS["quick"]
    expected = sum(segment(i) for i in range(count)) / (count * WINDOWS)
    require(meta["mean_error_mm"] == [expected])
    runs = series(data["completion_s"], 50)
    require(min(runs) > 0 and max(runs) <= 40 and sum(runs) <= elapsed)
    events = series(data["event_ms"], totals["event_ms"]["n"])
    require(len(events) == totals["last_event"] == meta["event_cursor"])
    require(len(events) >= 50 * (count + 4) and summary(events) == totals["event_ms"])
    results = []
    for (width, height), history in zip(SIZES, data["histories"], strict=True):
        require((history["width"], history["height"]) == (width, height))
        require(history["jobs"] == 50 and 286 <= history["points"] <= 300)
        for kind in ACTIONS:
            group = [
                b
                for b in data["blocks"]
                if b["width"] == width and b["height"] == height and b["kind"] == kind
            ]
            require([b["block"] for b in group] == [1, 2, 3, 4, 5])
            blocks = [series(b["ms"], 30) for b in group]
            all_times = [v for block in blocks for v in block]
            require(min(all_times) > 0)
            p95s = [percentile(b) for b in blocks]
            results.append(
                {
                    "size": f"{width}x{height}",
                    "kind": kind,
                    **summary(all_times),
                    "block_low": round(min(p95s), 3),
                    "block_high": round(max(p95s), 3),
                    "met": None if kind == "snapshot" else percentile(all_times) < 100,
                }
            )
    frames = data["frames"]
    require(300 <= len(frames) == totals["samples"] <= 2000)
    require(any(row["runner_tree_rss"] is not None for row in frames))
    last = None
    for i, row in enumerate(frames, 1):
        require(row["sequence"] == i and row["plugged"] is True)
        observed = datetime.fromisoformat(row["recorded_at"])
        require(observed.tzinfo is not None and (last is None or observed > last))
        last = observed
        require(
            row["ram_available_bytes"] >= 4_000_000_000 and row["disk_free_bytes"] >= 75_000_000_000
        )
        require(row["runner_tree_rss"] is None or row["runner_tree_rss"] < 16_000_000_000)
        if row["missing"].get("gpu_temperature_c") != "cpu_selected":
            require(
                row["thermal_throttle"] is False
                and row["power_brake"] is False
                and row["gpu_temperature_c"] is not None
                and 0 <= row["gpu_temperature_c"] < 75
            )
    counters = {}
    for key in (
        "ram_available_bytes",
        "disk_free_bytes",
        "runner_tree_rss",
        "cpu_percent",
        "gpu_percent",
        "gpu_temperature_c",
        "cpu_temperature_c",
        "gpu_power_w",
        "vram_free_bytes",
    ):
        actual = [row[key] for row in frames if row[key] is not None]
        if not actual:
            counters[key] = {"n": 0}
            continue
        points = series(actual, len(actual))
        counters[key] = {
            "n": len(points),
            "min": min(points),
            "max": max(points),
            "median": median(points),
        }
    return {
        "actions": results,
        "completion_s": summary(runs),
        "mean_error_mm": expected,
        "events_ms": summary(events),
        "elapsed_s": elapsed,
        "cold_ms": cold,
        "points": [h["points"] for h in data["histories"]],
        "samples": len(frames),
        "counters": counters,
    }


def load_report(root: Path, run: str) -> Object:
    require(re.fullmatch("[a-f0-9]{32}", run) is not None)
    folder = directory(root, ".runtime", "diagnostics", "console", create=False)
    path = folder / ("latency-" + run + ".json")
    inspect_file(path, limit=12 * 1024**2)
    data = json.loads(path.read_bytes())
    meta = data["meta"]
    require(meta["id"] == run)

    def digest(file: Path) -> str:
        return hashlib.sha256(file.read_bytes()).hexdigest()

    require(
        meta["locks"] == [digest(root / name) for name in ("uv.lock", "frontend/package-lock.json")]
    )
    require(meta["driver_sha256"] == digest(root / "tests/ui/measure_console.py"))
    assets = directory(root, "frontend", "dist", "assets", create=False)
    builds = [p for p in assets.glob("index-*") if p.suffix in (".css", ".js")]
    require(len(builds) == 2 and {p.suffix for p in builds} == {".css", ".js"})
    for asset in builds:
        inspect_file(asset, limit=4 * 1024**2)
    require(meta["client"] == {p.suffix: digest(p) for p in builds})
    return summarize(data)


def chart(rows: list[dict[str, Any]]) -> str:
    """Generate a static, text-labelled comparison from verified p95 measurements."""
    selected = [r for r in rows if r["kind"] != "snapshot"]
    top = max(120, math.ceil(max(r["p95"] for r in selected) / 20) * 20 + 20)

    def x(v: float) -> float:
        return 210 + 495 * v / top

    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 366" role="img" aria-labelledby="title desc">',
        '<title id="title">Local feedback, 95th percentile</title>',
        '<desc id="desc">Two laptop sizes, 150 keyboard actions per row. Shorter bars mean faster feedback. The dashed target is 100 milliseconds.</desc>',
        '<rect width="820" height="366" rx="14" fill="#101417"/>',
        '<g font-family="Segoe UI, sans-serif" fill="#f0f4f6">',
        '<text x="24" y="36" font-size="20" font-weight="600">Time to visible feedback</text>',
        '<text x="24" y="62" font-size="14" fill="#aebcc5">p95 in milliseconds · 150 keyboard actions per row · one CPU worker active</text>',
        f'<path d="M{x(100):.2f} 102V340" stroke="#f4bf68" stroke-dasharray="5 4"/>',
        f'<text x="{x(100):.2f}" y="92" font-size="14" text-anchor="middle" fill="#f4bf68">100 ms target</text>',
    ]
    for i, row in enumerate(selected):
        y = 112 + 36 * i + (18 if i > 2 else 0)
        value = row["p95"]
        color = "#62d8f4" if i < 3 else "#b7a8ff"
        label = row["size"].replace("x", "×") + "   " + row["kind"].capitalize()
        parts.extend(
            [
                f'<text x="24" y="{y + 15}" font-size="15">{label}</text>',
                f'<rect x="210" y="{y}" width="{x(value) - 210:.2f}" height="19" rx="3" fill="{color}"/>',
                f'<text x="784" y="{y + 15}" text-anchor="end" font-size="15">{value:.2f} ms</text>',
            ]
        )
    return "\n".join([*parts, "</g>", "</svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run")
    parser.add_argument("--svg", action="store_true")
    args = parser.parse_args()
    try:
        result = load_report(Path.cwd(), args.run)
        if args.svg:
            sys.stdout.buffer.write(chart(result["actions"]).encode("utf8"))
        else:
            print(json.dumps(result, indent=2, allow_nan=False))
    except (
        Refused,
        Fault,
        OSError,
        TypeError,
        KeyError,
        ValueError,
        AttributeError,
        ArithmeticError,
    ):
        parser.exit(
            2, "Incomplete or inconsistent evidence. Check the full trial, build and lock files.\n"
        )
