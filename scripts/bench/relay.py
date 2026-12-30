"""Bounded headless relay sweep with a fixed total decision budget per repetition."""

import argparse
import json
import math
import multiprocessing as mp
import os
import platform
import statistics
import subprocess
import sys
import time
from pathlib import Path

from synapse.core.jobs.domain import stamp, uid
from synapse.core.resources import Request
from synapse.datasets.artifacts import encode, inventory
from synapse.monitoring.qualification import Device
from synapse.monitoring.telemetry import Telemetry, guard
from synapse.simulation.env.relay import Relay
from synapse.simulation.env.scripts import Script
from synapse.simulation.trace import digest
from synapse.simulation.world.scenario import scenario
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory, gate, write_new

ROOT = Path(__file__).resolve().parents[2]
BUDGET = 16384
REPEATS = 5


def chunk(args):
    index, n = args
    cfg = scenario(ROOT, ("switchyard", "foundry")[index % 2], 17 + index)
    env = Relay(cfg)
    script = Script("escort", cfg.route)
    obs = env.reset()
    samples = []
    finished = 0
    for i in range(n):
        if i % 64 == 0:
            start = time.perf_counter_ns()
        obs, _, end, truncated, _ = env.step(script.choose(obs))
        if i % 64 == 0:
            samples.append((time.perf_counter_ns() - start) / 1000)
        if end or truncated:
            finished += 1
            obs = env.reset()
            script = Script("escort", cfg.route)
    return os.getpid(), samples, digest(obs), finished


def sweep(book, sensor, folder):
    start = time.monotonic()
    peak = 0
    readings = []

    def check():
        nonlocal peak
        elapsed = time.monotonic() - start
        reading = sensor.sample(elapsed)
        guard(reading, book.profile, gpu=False, stop_c=80)
        readings.append(
            (
                round(elapsed, 3),
                reading.rss_bytes,
                reading.ram_available_bytes,
                reading.cpu_utilization_percent,
            )
        )
        if elapsed > 960 or reading.rss_bytes > 2_000_000_000:
            raise RuntimeError("benchmark limit")
        peak = max(peak, reading.rss_bytes)

    check()
    check()
    counts = [1, 2, 4, 8]
    if (os.cpu_count() or 0) >= 16:
        counts.append(16)
    reference = None
    rows = []
    for count in counts:
        peak = 0
        rates = []
        latency = []
        setup = time.perf_counter()
        with mp.get_context("spawn").Pool(count) as pool:

            def batch(size, workers=pool):
                job = workers.map_async(chunk, [(i, size // 16) for i in range(16)], chunksize=1)
                while not job.ready():
                    check()
                    job.wait(0.12)
                return job.get()

            batch(4096)
            startup = time.perf_counter() - setup
            for _ in range(REPEATS):
                begin = time.perf_counter()
                outputs = batch(BUDGET)
                rates.append(BUDGET / (time.perf_counter() - begin))
                signatures = [(s, n) for _, _, s, n in outputs]
                if reference is None:
                    reference = signatures
                if signatures != reference or len({pid for pid, _, _, _ in outputs}) != count:
                    raise RuntimeError("mismatched work")
                for _, values, _, _ in outputs:
                    latency.extend(values)
        latency.sort()
        cv = statistics.pstdev(rates) / statistics.mean(rates)
        row = dict(
            workers=count,
            rates=[round(r, 1) for r in rates],
            median=round(statistics.median(rates), 1),
            episodes=sum(n for _, n in signatures),
            episodes_s=round(statistics.median(rates) * sum(n for _, n in signatures) / BUDGET, 2),
            cv=round(cv, 4),
            p50_us=round(statistics.median(latency), 2),
            p95_us=round(latency[math.ceil(len(latency) * 0.95) - 1], 2),
            rss_bytes=peak,
            warmup_s=round(startup, 3),
            stable=cv <= 0.15 and latency[math.ceil(len(latency) * 0.95) - 1] < 2000,
        )
        print(json.dumps(row), flush=True)
        rows.append(row)
    good = [r for r in rows if r["stable"]]
    if not good:
        raise RuntimeError("no stable count")
    best = max(r["median"] for r in good)
    chosen = min(r["workers"] for r in good if r["median"] >= best * 0.97)
    print("Selected", chosen, flush=True)
    if not folder:
        return
    write_new(folder / "sweep.json", encode(rows))
    peak = 0
    times = []
    latency = []
    with mp.get_context("spawn").Pool(chosen) as pool:

        def repeat():
            begin = time.perf_counter()
            job = pool.map_async(chunk, [(i, BUDGET // 16) for i in range(16)], chunksize=1)
            while not job.ready():
                check()
                job.wait(0.25)
            result = job.get()
            if [(s, n) for _, _, s, n in result] != reference:
                raise RuntimeError("state drift")
            return time.perf_counter() - begin, result

        repeat()
        began = time.perf_counter()
        while time.perf_counter() - began < 600:
            duration, out = repeat()
            times.append(duration)
            latency.extend(v for _, values, _, _ in out for v in values)
            if len(times) % 60 == 0:
                print("Sustained seconds", round(time.perf_counter() - began, 1), flush=True)
    seconds = time.perf_counter() - began
    latency.sort()
    span = max(1, len(times) // 5)
    summary = dict(
        workers=chosen,
        blocks=len(times),
        seconds=round(seconds, 3),
        first=round(span * BUDGET / sum(times[:span]), 1),
        last=round(span * BUDGET / sum(times[-span:]), 1),
        decisions_s=round(len(times) * BUDGET / seconds, 1),
        episodes_s=round(len(times) * sum(n for _, n in reference) / seconds, 2),
        p95_us=round(latency[math.ceil(len(latency) * 0.95) - 1], 2),
        peak_bytes=peak,
    )
    write_new(folder / "timing.json", encode(dict(times=times, readings=readings, summary=summary)))
    print(json.dumps(summary), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sustain", action="store_true")
    args = parser.parse_args()
    book = Catalog(ROOT)
    with gate(ROOT, "worker"), Telemetry(ROOT, None, Device("cpu")) as sensor:
        token, _ = book.budget.reserve(Request("simulation", 10_000_000), exclusive=True)
        try:
            folder = None
            if args.sustain:
                folder = directory(ROOT, "storage", "simulation", "bench", uid())
                names = tuple(
                    str(f.relative_to(ROOT).as_posix())
                    for f in sorted((ROOT / "src/synapse/simulation").rglob("*.py"))
                ) + ("configs/simulation/layouts.json", "scripts/bench/relay.py", "uv.lock")
                commit = (
                    subprocess.check_output(["rtk", "proxy", "git", "rev-parse", "HEAD"], cwd=ROOT)
                    .decode()
                    .strip()
                )
                write_new(
                    folder / "run.json",
                    encode(
                        dict(
                            start=stamp(),
                            commit=commit,
                            python=platform.python_version(),
                            cores=os.cpu_count(),
                            files=inventory(ROOT, names),
                            budget=BUDGET,
                            repeats=REPEATS,
                        )
                    ),
                )
            sweep(book, sensor, folder)
        finally:
            book.budget.release(token)


if __name__ == "__main__":
    sys.exit(main())
