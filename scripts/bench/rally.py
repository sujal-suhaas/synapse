"""Earn retention and a fresh paired 2v2 result with a single immutable controller."""

from pathlib import Path
from time import perf_counter

from synapse.agents.team.study import FILES as CROSSWIND
from synapse.core.jobs.domain import uid
from synapse.core.resources import Request
from synapse.datasets.artifacts import encode, inventory, verify_inventory
from synapse.evaluation.rally import Report, assess
from synapse.monitoring.qualification import Device
from synapse.monitoring.telemetry import Telemetry, guard
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory, gate, write_new

ROOT = Path(__file__).resolve().parents[2]
FILES = (
    *CROSSWIND,
    "scripts/bench/rally.py",
    "src/synapse/agents/rally.py",
    "src/synapse/evaluation/rally.py",
    "src/synapse/reinforcement/curriculum/__init__.py",
    "src/synapse/reinforcement/curriculum/trials.py",
    "src/synapse/reinforcement/transfer/__init__.py",
    "src/synapse/simulation/env/scripts.py",
)


def run(book: Catalog, sensor: Telemetry) -> None:
    begin = perf_counter()
    samples = []
    last = -1.0

    def check(force: bool = False) -> None:
        nonlocal last
        elapsed = perf_counter() - begin
        if elapsed > 240:
            raise TimeoutError("qualification deadline")
        if force or elapsed - last >= 0.35:
            sample = sensor.sample(elapsed)
            guard(sample, book.profile, gpu=False, stop_c=78)
            samples.append(sample.rss_bytes)
            last = elapsed

    check()
    pins = inventory(ROOT, FILES)
    folder = directory(ROOT, "storage", "simulation", "rally", uid())
    write_new(
        folder / "manifest.json",
        encode(dict(files=pins, profile="rally-1", panels=[937000, 937100])),
    )
    names = ["manifest.json"]

    def save(key: str, row: Report) -> None:
        check(True)
        names.append(key + ".json")
        write_new(folder / names[-1], encode(row))
        panels = row["panels"]
        print(
            key,
            [p["wins"] if key == "level-9" else p["summary"]["wins"] for p in panels],
            flush=True,
        )

    level = assess(check, save)
    check(True)
    verify_inventory(ROOT, FILES, pins)
    write_new(
        folder / "summary.json",
        encode(dict(level=level, seconds=perf_counter() - begin, peak_bytes=max(samples))),
    )
    write_new(folder / "complete.json", encode(inventory(folder, (*names, "summary.json"))))
    print("Verified through level", level)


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
