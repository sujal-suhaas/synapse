"""One exclusive CPU environment. No fitting, game interaction or larger-team mode."""

from dataclasses import asdict
from math import ceil
from pathlib import Path
from time import perf_counter

from synapse.agents.team.study import FILES, OUTPUTS, aggregate, panel, reasons, retention, schedule
from synapse.agents.team.trials import ARMS, play
from synapse.core.jobs.domain import uid
from synapse.core.resources import Request
from synapse.datasets.artifacts import encode, inventory, verify_inventory
from synapse.monitoring.qualification import Device
from synapse.monitoring.telemetry import Telemetry, guard
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory, gate, write_new

ROOT = Path(__file__).resolve().parents[2]


def run(book: Catalog, sensor: Telemetry) -> None:
    begin = perf_counter()
    last = -1.0
    peak = 0

    def check():
        nonlocal last, peak
        elapsed = perf_counter() - begin
        if elapsed > 240:
            raise TimeoutError("team study deadline")
        if elapsed - last >= 0.35:
            sample = sensor.sample(elapsed)
            guard(sample, book.profile, gpu=False, stop_c=78)
            peak = max(peak, sample.rss_bytes)
            last = elapsed

    check()
    seeds = schedule(ROOT)
    blocked = retention(ROOT)
    pins = inventory(ROOT, FILES)
    folder = directory(ROOT, "storage", "simulation", "teams", uid())
    write_new(folder / "manifest.json", encode(dict(files=pins, schedule=seeds, blocked=blocked)))
    stats = {}
    times = {}
    for arm in ARMS:
        duration = []
        rows = []
        start = perf_counter()
        for seed, side in seeds:
            check()
            rows.append(play(arm, seed, side, timing=duration.append))
        elapsed = perf_counter() - start
        duration.sort()
        times[arm.name] = dict(
            seconds=round(elapsed, 4),
            calls=len(duration),
            p95_us=duration[ceil(0.95 * len(duration)) - 1] / 1000,
            median_us=duration[len(duration) // 2] / 1000,
            misses=sum(t > 62500000 for t in duration),
        )
        for row in rows:
            check()
            if play(arm, row.seed, row.side, reverse=True) != row:
                raise ValueError("replay mismatch")
        stats[arm.name] = rows
        write_new(folder / (arm.name + ".json"), encode(dict(matches=[asdict(r) for r in rows])))
        print(arm.name, sum(r.outcome == 1 for r in rows), times[arm.name], flush=True)
    for a, b in zip(stats["roles"], stats["drop"], strict=True):
        if a.digest != b.digest:
            raise ValueError("message drop mismatch")
    candidate = stats["shared"]
    panels = [panel(candidate[:50]), panel(candidate[50:])]
    comparisons = {
        "swap": "roles",
        "signal": "roles",
        "late": "signal",
        "drop": "signal",
        "partner": "roles",
        "partner-signal": "partner",
    }
    summary = []
    for key, results in stats.items():
        baseline = comparisons.get(key, "shared")
        summary.append(
            dict(**aggregate(key, results, stats[baseline]), baseline=baseline, **times[key])
        )
    check()
    report = dict(
        rows=summary,
        panels=panels,
        blocked=blocked,
        reasons=reasons(blocked, panels, times["shared"]["misses"]),
        seconds=round(perf_counter() - begin, 4),
        peak_bytes=peak,
    )
    verify_inventory(ROOT, FILES, pins)
    if retention(ROOT) != blocked:
        raise ValueError("retention changed")
    write_new(folder / "report.json", encode(report))
    write_new(folder / "complete.json", encode(inventory(folder, OUTPUTS)))
    print(panels, report["reasons"], report["seconds"], peak)


if __name__ == "__main__":
    book = Catalog(ROOT)
    with gate(ROOT, "worker"), Telemetry(ROOT, None, Device("cpu")) as sensor:
        token, _ = book.budget.reserve(
            Request("simulation", 5000000, 1000000, 2000000), exclusive=True
        )
        try:
            run(book, sensor)
        finally:
            book.budget.release(token)
