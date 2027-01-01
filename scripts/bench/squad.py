"""Run one capacity probe, then two locked 5v5 panels only on admission."""

import re
import runpy
from pathlib import Path
from time import perf_counter

from synapse.agents.lanes import HISTORY
from synapse.core.jobs.domain import uid
from synapse.core.resources import Request
from synapse.datasets.artifacts import encode, inventory, verify_inventory
from synapse.evaluation.squad import (
    BASES,
    LOCKED,
    ZONES,
    capacity,
    historical,
    panel,
    prerequisite,
)
from synapse.monitoring.qualification import Device
from synapse.monitoring.telemetry import Telemetry, guard
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory, gate, write_new

ROOT = Path(__file__).resolve().parents[2]
PRIOR = runpy.run_path(str(ROOT / "scripts/bench/rally.py"))["FILES"]
FILES = (
    *PRIOR,
    "src/synapse/agents/lanes.py",
    "src/synapse/simulation/squad.py",
    "src/synapse/evaluation/squad.py",
    "scripts/bench/squad.py",
)


def run(book: Catalog, sensor: Telemetry) -> None:
    begin = perf_counter()
    samples = []

    def check():
        elapsed = perf_counter() - begin
        if elapsed > 240:
            raise TimeoutError("panel deadline")
        sample = sensor.sample(elapsed)
        guard(sample, book.profile, gpu=False, stop_c=78)
        samples.append(sample.rss_bytes)

    check()
    base = directory(ROOT, "storage", "simulation", "rally", create=False)
    candidates = [
        directory(base, p.name, create=False)
        for p in base.iterdir()
        if re.fullmatch("[a-f0-9]{32}", p.name)
    ]
    parent = max(candidates, key=lambda p: (p / "manifest.json").stat().st_mtime_ns)
    prior = prerequisite(ROOT, parent, PRIOR)
    pins = inventory(ROOT, FILES)
    folder = directory(ROOT, "storage", "simulation", "squad", uid())
    names = ["manifest.json", "capacity.json"]
    write_new(
        folder / names[0],
        encode(
            dict(
                parent=prior,
                files=pins,
                roles=ZONES,
                styles=LOCKED,
                bases=BASES,
                fixed_pairs=100,
                history_pairs=25,
                history=HISTORY,
                historical_bases=[941000, 942000],
                candidate="objective",
            )
        ),
    )
    probe = capacity(check)
    check()
    write_new(folder / names[1], encode(probe))
    print("capacity", {k: v for k, v in probe.items() if k != "games"}, flush=True)
    passed = []
    if probe["passed"]:
        for seed in BASES:
            row = panel(seed, check)
            check()
            names.append(f"panel-{seed}.json")
            write_new(folder / names[-1], encode(row))
            passed.append(row["passed"])
            print(seed, {k: v for k, v in row.items() if k != "games"}, flush=True)
    history = []
    if passed == [True, True]:
        for seed in (941000, 942000):
            row = historical(seed, check)
            check()
            names.append(f"history-{seed}.json")
            write_new(folder / names[-1], encode(row))
            history.append(row["passed"])
            print(seed, row["score"], [p["score"] for p in row["opponents"].values()], flush=True)
    verify_inventory(ROOT, FILES, pins)
    if prerequisite(ROOT, parent, PRIOR) != prior:
        raise ValueError("changed parent")
    check()
    names.append("summary.json")
    write_new(
        folder / names[-1],
        encode(
            dict(
                level10=passed == [True, True],
                level11=history == [True, True],
                seconds=perf_counter() - begin,
                peak_bytes=max(samples),
            )
        ),
    )
    write_new(folder / "complete.json", encode(inventory(folder, tuple(names))))


if __name__ == "__main__":
    book = Catalog(ROOT)
    with gate(ROOT, "worker"), Telemetry(ROOT, None, Device("cpu")) as sensor:
        token, _ = book.budget.reserve(
            Request("simulation", 3000000, 1000000, 1000000), exclusive=True
        )
        try:
            run(book, sensor)
        finally:
            book.budget.release(token)
