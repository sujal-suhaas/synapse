"""Verify Phase 14 evidence, then time a fresh CPU process without fitting."""

import os
import runpy
from pathlib import Path
from time import perf_counter

from synapse.core.jobs.domain import uid
from synapse.core.resources import Request
from synapse.datasets.artifacts import checksum, encode, inventory, verify_inventory
from synapse.evaluation.inference import FILES, current
from synapse.evaluation.inference.replication import CONFIG, PROTOCOL, compare, np
from synapse.evaluation.transfer.store import parent
from synapse.monitoring.qualification import Device
from synapse.monitoring.telemetry import Telemetry, guard
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory, gate, write_new
from synapse.storage.policy import read

ROOT = Path(__file__).resolve().parents[2]
STUDY = runpy.run_path(str(ROOT / "scripts/bench/independent.py"))
PINS = (
    *FILES,
    CONFIG,
    "src/synapse/evaluation/inference/replication.py",
    "scripts/bench/replication.py",
)
OUTPUTS = ("manifest.json", "timings.json", "resources.json")


def verify(book: Catalog, raw: bool):
    base, manifest = STUDY["verify"](book, raw)
    panel = directory(ROOT, "checkpoints", "independent", "panel-1", create=False)
    verify_inventory(panel, STUDY["NAMES"], read(panel / "complete.json"))
    if read(panel / "manifest.json") != manifest or encode(read(ROOT / CONFIG)) != encode(PROTOCOL):
        raise ValueError("changed comparison")
    pilot = current(ROOT)
    if pilot is None:
        raise ValueError("pilot unavailable")
    return (
        base,
        panel,
        dict(
            files=inventory(ROOT, PINS),
            numpy=np.__version__,
            panel=checksum(panel / "complete.json"),
            pilot=checksum(pilot / "complete.json"),
        ),
    )


def run(book: Catalog, sensor: Telemetry):
    begin = perf_counter()
    samples = []

    def check():
        elapsed = perf_counter() - begin
        if elapsed > PROTOCOL["deadline_seconds"]:
            raise TimeoutError("replication deadline")
        sample = sensor.sample(elapsed)
        guard(sample, book.profile, gpu=False, stop_c=78)
        samples.append(sample.rss_bytes)

    check()
    base, panel, pins = verify(book, True)
    folder = directory(ROOT, "checkpoints", "replication", uid())
    write_new(folder / "manifest.json", encode(pins))
    saved = read(panel / "scores.json")["matches"]
    models = read(parent(ROOT) / "weights.json")["all"]
    results = []
    for i in range(PROTOCOL["matches"]):
        if verify(book, False)[2] != pins:
            raise ValueError("source changed")
        path = directory(base, f"match-{i}", create=False) / "rows.npy"
        result = compare(path, models, saved[i], check)
        results.append(result)
        print(
            i,
            result["windows"],
            result["max_error"],
            sum(c["passed"] for c in result["calls"]),
            result["pipeline"]["speedup"],
            result["pipeline"]["p95_ratio"],
            flush=True,
        )
    if len(saved) != len(results) or verify(book, True)[2] != pins:
        raise ValueError("comparison changed")
    check()
    resources = dict(seconds=perf_counter() - begin, peak_bytes=max(samples))
    write_new(
        folder / "timings.json",
        encode(dict(matches=results, passed=all(r["passed"] for r in results))),
    )
    write_new(folder / "resources.json", encode(resources))
    write_new(folder / "complete.json", encode(inventory(folder, OUTPUTS)))
    print(resources)


if __name__ == "__main__":
    if os.environ.get("OPENBLAS_NUM_THREADS") != "1":
        raise ValueError("set OPENBLAS_NUM_THREADS=1")
    book = Catalog(ROOT)
    with gate(ROOT, "worker"), Telemetry(ROOT, None, Device("cpu")) as sensor:
        token, _ = book.budget.reserve(
            Request("checkpoints", 3000000, 36000000, 4000000), exclusive=True
        )
        try:
            run(book, sensor)
        finally:
            book.budget.release(token)
