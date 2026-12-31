"""Build only evaluation rows. No access to the fitting or promotion paths."""

import hashlib
import os
import subprocess
import tempfile
import time
from pathlib import Path

from synapse.acquisition.inspection import location
from synapse.core.resources import Request
from synapse.datasets.artifacts import checksum, encode, inventory, verify_inventory
from synapse.evaluation.independent import CONFIG, binding
from synapse.evaluation.transfer import validate_recording
from synapse.monitoring.qualification import Device
from synapse.monitoring.telemetry import Telemetry, guard
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory, gate, write_new
from synapse.storage.policy import read

ROOT = Path(__file__).resolve().parents[2]
FILES = (
    CONFIG,
    "src/synapse/evaluation/independent.py",
    "src/synapse/parsing/round_review.py",
    "src/synapse/parsing/audit.py",
    "scripts/bench/prepare_independent.py",
    "scripts/datasets/reference.py",
    "scripts/datasets/compile_rows.py",
    "scripts/datasets/team_rows.py",
    "scripts/datasets/independent.py",
    "configs/parsers/awpy.txt",
    "configs/parsers/demoparser2.txt",
)
OUTPUTS = ("rows.npy", "quality.json")


def selection(book: Catalog, verify: bool):
    manifest = dict(files=inventory(ROOT, FILES), binding=binding(book, verify_bytes=verify))
    version = hashlib.sha256(encode(manifest)).hexdigest()
    return manifest, version


def run(book: Catalog, sensor: Telemetry):
    start = time.monotonic()
    samples = []

    def check():
        sample = sensor.sample(time.monotonic() - start)
        guard(sample, book.profile, gpu=False, stop_c=78)
        samples.append(sample.rss_bytes)

    check()
    manifest, version = selection(book, True)
    folder = directory(ROOT, "datasets", "independent", version)

    def ensure():
        check()
        if binding(book) != manifest["binding"]:
            raise ValueError("changed permissions or model")
        verify_inventory(ROOT, FILES, manifest["files"])

    def fixed(name, data):
        target = folder / name
        if target.exists():
            if read(target) != data:
                raise ValueError("changed receipt")
        else:
            write_new(target, encode(data))

    fixed("manifest.json", manifest)
    receipts = {}
    for i, row in enumerate(manifest["binding"]["inputs"]):
        ensure()
        key = f"match-{i}"
        dest = folder / key
        source = location(ROOT, row["object_id"])
        print(key, flush=True)
        if not dest.exists():
            with tempfile.TemporaryDirectory(dir=folder) as tmp:
                scratch = Path(tmp)
                for profile, script in (("awpy", "reference"), ("demoparser2", "independent")):
                    ensure()
                    exe = (
                        directory(
                            ROOT, ".runtime", "install", "parsers", profile, "Scripts", create=False
                        )
                        / "python.exe"
                    )
                    tick = time.monotonic()
                    env = {
                        **os.environ,
                        "RAYON_NUM_THREADS": "2",
                        "OPENBLAS_NUM_THREADS": "1",
                        "POLARS_MAX_THREADS": "2",
                    }
                    with (
                        (scratch / (script + ".err")).open("xb") as err,
                        subprocess.Popen(
                            [
                                exe,
                                "-I",
                                "-B",
                                ROOT / "scripts/datasets" / (script + ".py"),
                                source,
                                str(row["build"]),
                                str(row["protocol"]),
                            ],
                            cwd=scratch,
                            env=env,
                            stdin=subprocess.DEVNULL,
                            stdout=subprocess.DEVNULL,
                            stderr=err,
                        ) as child,
                    ):
                        try:
                            while child.poll() is None:
                                check()
                                if time.monotonic() - tick > 240 or samples[-1] > 6_600_000_000:
                                    raise RuntimeError("reader limit")
                                time.sleep(0.15)
                        finally:
                            if child.poll() is None:
                                child.kill()
                    if child.returncode:
                        lines = (
                            (scratch / (script + ".err")).read_text(errors="replace").splitlines()
                        )
                        last = lines[-1] if lines else "reader failed"
                        reason = (
                            last
                            if last.startswith("ValueError: ") and len(last) < 90
                            else "reader rejected input"
                        )
                        raise ValueError(f"{profile} {reason}")
                    print(profile, round(time.monotonic() - tick, 3), flush=True)
                ensure()
                if checksum(source) != row["demo_sha"]:
                    raise ValueError("source changed")
                validate_recording(read(scratch / "quality.json"))
                result = directory(scratch, "result")
                for name in OUTPUTS:
                    (scratch / name).rename(result / name)
                write_new(result / "complete.json", encode(inventory(result, OUTPUTS)))
                result.rename(dest)
        dest = directory(folder, key, create=False)
        verify_inventory(dest, OUTPUTS, read(dest / "complete.json"))
        receipts[key] = checksum(dest / "complete.json")
        print("rounds", read(dest / "quality.json")["rounds"], flush=True)
    ensure()
    fixed("complete.json", receipts)
    print("complete", len(receipts), round(time.monotonic() - start, 3), max(samples), flush=True)


if __name__ == "__main__":
    book = Catalog(ROOT)
    with gate(ROOT, "worker"), Telemetry(ROOT, None, Device("cpu")) as sensor:
        token, _ = book.budget.reserve(
            Request("datasets", 500000000, 2500000000, 500000000), exclusive=True
        )
        try:
            run(book, sensor)
        finally:
            book.budget.release(token)
