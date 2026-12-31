"""Freeze predictions and rerun the five-match holdout without fitting or selection."""

import argparse
import os
import runpy
from pathlib import Path
from time import perf_counter

from synapse.agents.team.recorded import np
from synapse.core.resources import Request
from synapse.datasets.artifacts import checksum, encode, inventory, verify_inventory
from synapse.evaluation.heldout_scores import score, summarize
from synapse.evaluation.transfer import validate_recording
from synapse.evaluation.transfer.store import latest, parent
from synapse.monitoring.qualification import Device
from synapse.monitoring.telemetry import Telemetry, guard
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory, gate, write_new
from synapse.storage.policy import read

ROOT = Path(__file__).resolve().parents[2]
PREPARE = runpy.run_path(str(ROOT / "scripts/bench/prepare_independent.py"))
FILES = (
    "scripts/bench/independent.py",
    "src/synapse/evaluation/heldout_scores.py",
    "src/synapse/evaluation/formation.py",
)
NAMES = ("manifest.json", "scores.json", "resources.json")


def verify(book, raw_check):
    manifest, version = PREPARE["selection"](book, raw_check)
    folder = directory(ROOT, "datasets", "independent", version, create=False)
    if read(folder / "manifest.json") != manifest:
        raise ValueError("changed roster")
    receipts = read(folder / "complete.json")
    if set(receipts) != {f"match-{i}" for i in range(5)}:
        raise ValueError("incomplete cohort")
    for name, seal in receipts.items():
        match = directory(folder, name, create=False)
        if checksum(match / "complete.json") != seal:
            raise ValueError("changed source")
        verify_inventory(match, PREPARE["OUTPUTS"], read(match / "complete.json"))
        validate_recording(read(match / "quality.json"))
    checkpoint = parent(ROOT)
    if read(checkpoint / "manifest.json")["numpy"] != np.__version__:
        raise ValueError("numerical runtime changed")
    return folder, dict(
        files=inventory(ROOT, FILES),
        version=version,
        receipts=receipts,
        model=manifest["binding"]["model"],
        numpy=np.__version__,
    )


def run(book, sensor, repeat):
    start = perf_counter()
    samples = []

    def check():
        elapsed = perf_counter() - start
        if elapsed > 240:
            raise TimeoutError("evaluation deadline")
        sample = sensor.sample(elapsed)
        guard(sample, book.profile, gpu=False, stop_c=78)
        samples.append(sample.rss_bytes)

    check()
    base, manifest = verify(book, True)
    out = directory(ROOT, "checkpoints", "independent", "panel-1", create=not repeat)
    if repeat:
        verify_inventory(out, NAMES, read(out / "complete.json"))
        if read(out / "manifest.json") != manifest:
            raise ValueError("changed evaluation")
    else:
        write_new(out / "manifest.json", encode(manifest))
    weights = read(parent(ROOT) / "weights.json")["all"]
    matches = []
    for i in range(5):
        check()
        if verify(book, False)[1] != manifest:
            raise ValueError("input or review changed")
        raw = np.load(base / f"match-{i}" / "rows.npy", allow_pickle=False)
        row = score(raw, weights)
        if row["rounds"] != read(base / f"match-{i}" / "quality.json")["rounds"]:
            raise ValueError("missing contributing rounds")
        matches.append(row)
        check()
    summary = summarize(matches)
    baseline = read(latest(ROOT) / "report.json")
    for section in ("overall", "pairs"):
        if summary[section] is None:
            continue
        for arm in baseline[section]["scores"]:
            cell = summary[section][arm["model"]]
            cell["shift_from_validation8"] = cell["hz8"]["mean"] - arm["reference"]
    report = dict(matches=matches, summary=summary)
    if verify(book, True)[1] != manifest:
        raise ValueError("changed cohort")
    check()
    resources = dict(seconds=perf_counter() - start, peak_bytes=max(samples))
    if repeat:
        if encode(report) != encode(read(out / "scores.json")):
            raise ValueError("replay disagreement")
    else:
        write_new(out / "scores.json", encode(report))
        write_new(out / "resources.json", encode(resources))
        write_new(out / "complete.json", encode(inventory(out, NAMES)))
    print("repeat" if repeat else "initial", resources)
    print(encode(summary).decode("ascii"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeat", action="store_true")
    args = parser.parse_args()
    if os.environ.get("OPENBLAS_NUM_THREADS") != "1":
        raise ValueError("set OPENBLAS_NUM_THREADS=1")
    book = Catalog(ROOT)
    with gate(ROOT, "worker"), Telemetry(ROOT, None, Device("cpu")) as sensor:
        token, _ = book.budget.reserve(
            Request("checkpoints", 3000000, 1000000, 1000000), exclusive=True
        )
        try:
            run(book, sensor, args.repeat)
        finally:
            book.budget.release(token)
