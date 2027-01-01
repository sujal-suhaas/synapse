"""Open the prescribed layout panels once, or verify the sealed rerun."""

import argparse
import re
import runpy
from dataclasses import asdict
from pathlib import Path
from time import perf_counter

from synapse.core.resources import Request
from synapse.datasets.artifacts import checksum, encode, inventory, verify_inventory
from synapse.evaluation.layouts import BASES, evaluate, layout
from synapse.evaluation.squad import LIMIT
from synapse.monitoring.qualification import Device
from synapse.monitoring.telemetry import Telemetry, guard
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory, gate, write_new
from synapse.storage.policy import read

ROOT = Path(__file__).resolve().parents[2]
SQUAD = runpy.run_path(str(ROOT / "scripts/bench/squad.py"))["FILES"]
FILES = (*SQUAD, "src/synapse/evaluation/layouts.py", "scripts/bench/layouts.py")
OUTPUTS = ("manifest.json", "panel-0.json", "panel-1.json", "summary.json")


def eligible() -> str:
    base = directory(ROOT, "storage", "simulation", "squad", create=False)
    folders = [
        directory(base, p.name, create=False)
        for p in base.iterdir()
        if re.fullmatch("[a-f0-9]{32}", p.name)
    ]
    parent = max(folders, key=lambda p: (p / "manifest.json").stat().st_mtime_ns)
    names = (
        "capacity.json",
        "panel-944000.json",
        "panel-944100.json",
        "history-941000.json",
        "history-942000.json",
    )
    verify_inventory(
        parent, ("manifest.json", "summary.json", *names), read(parent / "complete.json")
    )
    source = read(parent / "manifest.json")
    verify_inventory(ROOT, SQUAD, source["files"])
    status = read(parent / "summary.json")
    if (
        source["candidate"] != "objective"
        or not status["level10"]
        or not status["level11"]
        or not all(read(parent / n)["passed"] for n in names)
    ):
        raise ValueError("missing prerequisites")
    return checksum(parent / "complete.json")


def run(book: Catalog, sensor: Telemetry, repeat: bool) -> None:
    begin = perf_counter()
    samples = []

    def check():
        elapsed = perf_counter() - begin
        if elapsed > 240:
            raise TimeoutError("layout deadline")
        sample = sensor.sample(elapsed)
        guard(sample, book.profile, gpu=False, stop_c=78)
        samples.append(sample.rss_bytes)

    check()
    parent = eligible()
    pins = inventory(ROOT, FILES)
    plan = dict(
        parent=parent,
        files=pins,
        bases=BASES,
        layouts=[
            [asdict(layout(base + i, k)) for i in range(25)]
            for base, k in zip(BASES, (-1, 1), strict=True)
        ],
    )
    folder = directory(ROOT, "storage", "simulation", "layouts", "probe-3")
    if repeat:
        verify_inventory(folder, OUTPUTS, read(folder / "complete.json"))
        if encode(plan) != encode(read(folder / "manifest.json")):
            raise ValueError("changed manifest")
    else:
        write_new(folder / "manifest.json", encode(plan))
    results = []
    for i, base in enumerate(BASES):
        record = evaluate(base, 2 * i - 1, check)
        check()
        output = folder / OUTPUTS[i + 1]
        if repeat:
            saved = read(output)
            for item in (saved, record):
                if item["summary"].pop("max_ns") > LIMIT:
                    raise ValueError("timing exceeded")
            if encode(record) != encode(saved):
                raise ValueError("non-reproducible panel")
        else:
            write_new(output, encode(record))
        results.append(record["summary"]["passed"])
    verify_inventory(ROOT, FILES, pins)
    if parent != eligible():
        raise ValueError("changed parent")
    check()
    if not repeat:
        write_new(
            folder / "summary.json",
            encode(
                dict(passed=all(results), peak_bytes=max(samples), seconds=perf_counter() - begin)
            ),
        )
        write_new(folder / "complete.json", encode(inventory(folder, OUTPUTS)))
    for name in OUTPUTS[1:3]:
        print(name, read(folder / name)["summary"])
    print("Repeat" if repeat else "Initial", results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeat", action="store_true")
    args = parser.parse_args()
    book = Catalog(ROOT)
    with gate(ROOT, "worker"), Telemetry(ROOT, None, Device("cpu")) as sensor:
        token, _ = book.budget.reserve(
            Request("simulation", 3000000, 1000000, 1000000), exclusive=True
        )
        try:
            run(book, sensor, args.repeat)
        finally:
            book.budget.release(token)
