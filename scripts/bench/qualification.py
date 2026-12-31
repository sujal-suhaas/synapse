"""Recheck actual support for the recorded comparison and prior qualification receipts."""

import argparse
import hashlib
import os
import runpy
from pathlib import Path
from time import perf_counter

from synapse.agents.team.recorded import forecast
from synapse.core.jobs.domain import uid
from synapse.core.resources import Request
from synapse.datasets.artifacts import checksum, encode, inventory, verify_inventory
from synapse.evaluation.cohort import Pilot, np
from synapse.evaluation.formation import evaluate
from synapse.evaluation.qualification import prior, status, unseen
from synapse.evaluation.transfer.paired import paired
from synapse.evaluation.transfer.store import latest, parent
from synapse.monitoring.qualification import Device
from synapse.monitoring.telemetry import Telemetry, guard
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory, gate, write_new
from synapse.storage.policy import read

ROOT = Path(__file__).resolve().parents[2]
FILES = (
    "scripts/bench/qualification.py",
    "src/synapse/evaluation/qualification.py",
    "src/synapse/evaluation/formation.py",
)


def run(book: Catalog, sensor: Telemetry) -> None:
    begin = perf_counter()
    samples = []

    def check():
        elapsed = perf_counter() - begin
        if elapsed > 180:
            raise TimeoutError("audit deadline")
        sample = sensor.sample(elapsed)
        guard(sample, book.profile, gpu=False, stop_c=78)
        samples.append(sample.rss_bytes)

    check()
    pins = inventory(ROOT, FILES)
    historical = prior(ROOT)
    transfer = latest(ROOT)
    if transfer is None:
        raise ValueError("missing transfer")
    seal = checksum(transfer / "complete.json")
    manifest = read(transfer / "manifest.json")
    pilot = Pilot(book)
    checkpoint = parent(ROOT)
    if (
        checksum(checkpoint / "complete.json") != manifest["parent"]
        or np.__version__ != manifest["numpy"]
        or encode(pilot.binding()) != encode(read(checkpoint / "manifest.json")["binding"])
    ):
        raise ValueError("model or data changed")
    new = unseen(book, pilot.groups, pilot.basis["inputs"])
    models = read(checkpoint / "weights.json")["all"]
    load = runpy.run_path(str(ROOT / "scripts/bench/transfer.py"))["validation"]
    raw, digest = load(pilot)
    normal, slow, _ = paired(raw)
    keys = normal.meta[:, [0, 1, 2, 4]].astype("<i8")
    if (
        digest != manifest["replay"]
        or hashlib.sha256(keys.tobytes()).hexdigest() != manifest["anchors"]
    ):
        raise ValueError("changed support")
    check()
    rows = []
    for r in (normal, slow):
        rows.append(evaluate(r, forecast(models, r)))
        check()
    if (
        rows[0]["complete"] != rows[1]["complete"]
        or rows[0]["labeled_players"] != read(transfer / "report.json")["pairs"]["windows"]
    ):
        raise ValueError("unmatched support")
    check()
    pilot.check()
    if (
        historical != prior(ROOT)
        or transfer != latest(ROOT)
        or seal != checksum(transfer / "complete.json")
        or new != unseen(book, pilot.groups, pilot.basis["inputs"])
    ):
        raise ValueError("changed evidence")
    verify_inventory(ROOT, FILES, pins)
    folder = directory(ROOT, "checkpoints", "qualification", uid())
    write_new(
        folder / "manifest.json", encode(dict(transfer=seal, files=pins, historical=historical))
    )
    report = dict(
        unreviewed_candidates=new,
        validation_only=True,
        hz8=rows[0],
        hz4=rows[1],
        peak_bytes=max(samples),
        seconds=perf_counter() - begin,
    )
    write_new(folder / "report.json", encode(report))
    write_new(folder / "complete.json", encode(inventory(folder, ("manifest.json", "report.json"))))
    print(encode(report).decode("ascii"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--status",
        action="store_true",
        help="Inspect private metadata without reading replay tracks",
    )
    if parser.parse_args().status:
        print(encode(status(Catalog(ROOT))).decode("ascii"))
        raise SystemExit(0)
    if os.environ.get("OPENBLAS_NUM_THREADS") != "1":
        raise ValueError("set OPENBLAS_NUM_THREADS=1")
    book = Catalog(ROOT)
    with gate(ROOT, "worker"), Telemetry(ROOT, None, Device("cpu")) as sensor:
        token, _ = book.budget.reserve(
            Request("checkpoints", 1000000, 36000000, 4000000), exclusive=True
        )
        try:
            run(book, sensor)
        finally:
            book.budget.release(token)
