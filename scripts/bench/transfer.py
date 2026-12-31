"""Offline clock sensitivity on one previously inspected HLTV validation match."""

import hashlib
import os
import subprocess
import tempfile
from pathlib import Path
from time import perf_counter

from synapse.core.jobs.domain import uid
from synapse.core.resources import Request
from synapse.datasets.artifacts import checksum, encode, inventory, verify_inventory
from synapse.evaluation.cohort import Pilot, np
from synapse.evaluation.transfer import protocol, validate_groups, validate_recording
from synapse.evaluation.transfer.paired import compare
from synapse.evaluation.transfer.store import FILES, OUTPUTS, parent
from synapse.monitoring.qualification import Device
from synapse.monitoring.telemetry import Telemetry, guard
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory, gate, write_new
from synapse.storage.policy import read

ROOT = Path(__file__).resolve().parents[2]


def validation(pilot: Pilot):
    validate_groups(pilot.groups, pilot.basis["inputs"])
    (group,) = pilot.partition("validation")
    if group in pilot.partition("train") + pilot.partition("test"):
        raise ValueError("partition overlap")
    (source,) = [g for g in pilot.basis["inputs"] if g["group"] == group]
    if source["build"] not in (10680, 10752):
        raise ValueError("unsupported recording build")
    folder = directory(pilot.base, group, create=False)
    receipt = pilot.read(folder / "receipt.json", pilot.manifest["groups"][group])
    validate_recording(
        pilot.read(folder / "quality.json", receipt["files"]["quality.json"]["sha256"])
    )
    replay = folder / "replay.parquet"
    digest = receipt["files"]["replay.parquet"]["sha256"]
    demo = directory(ROOT, "demos", "inbox", create=False) / (
        "synapse-" + source["sha256"] + ".dem"
    )
    if checksum(demo) != source["sha256"] or checksum(replay) != digest:
        raise ValueError("source changed")
    exe = (
        directory(ROOT, ".runtime", "install", "parsers", "demoparser2", "Scripts", create=False)
        / "python.exe"
    )
    pilot.check()
    with tempfile.TemporaryDirectory(dir=directory(ROOT, "checkpoints")) as tmp:
        subprocess.run(
            [exe, "-I", "-B", ROOT / "scripts/datasets/team_rows.py", replay],
            cwd=tmp,
            timeout=90,
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        pilot.check()
        if checksum(replay) != digest:
            raise ValueError("changed replay")
        return np.load(Path(tmp) / "rows.npy", allow_pickle=False), digest


def run(book: Catalog, sensor: Telemetry) -> None:
    start = perf_counter()
    samples = []

    def check():
        elapsed = perf_counter() - start
        if elapsed > 180:
            raise TimeoutError("study deadline")
        sample = sensor.sample(elapsed)
        guard(sample, book.profile, gpu=False, stop_c=78)
        samples.append(sample.rss_bytes)

    check()
    protocol(ROOT)
    files = inventory(ROOT, FILES)
    previous = parent(ROOT)
    seal = checksum(previous / "complete.json")
    pilot = Pilot(book)
    source = read(previous / "manifest.json")
    if encode(pilot.binding()) != encode(source["binding"]) or source["numpy"] != np.__version__:
        raise ValueError("incompatible parent")
    models = read(previous / "weights.json")["all"]
    raw, digest = validation(pilot)
    check()
    report, anchors = compare(raw, models)
    if report["eligible"] != read(previous / "report.json")["overall"]["windows"]:
        raise ValueError("changed support")
    check()
    folder = directory(ROOT, "checkpoints", "transfer", uid())
    manifest = dict(
        files=files,
        parent=seal,
        replay=digest,
        numpy=np.__version__,
        anchors=hashlib.sha256(anchors.tobytes()).hexdigest(),
    )
    write_new(folder / "manifest.json", encode(manifest))
    verify_inventory(ROOT, FILES, files)
    pilot.check()
    if seal != checksum(parent(ROOT) / "complete.json"):
        raise ValueError("parent changed")
    check()
    report.update(seconds=perf_counter() - start, peak_bytes=max(samples))
    write_new(folder / "report.json", encode(report))
    write_new(folder / "complete.json", encode(inventory(folder, OUTPUTS)))
    print(encode(report).decode("ascii"))


if __name__ == "__main__":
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
