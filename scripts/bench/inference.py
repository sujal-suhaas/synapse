"""Check and time frozen HLTV regressions. No training or checkpoint replacement."""

import hashlib
import os
import runpy
from pathlib import Path
from time import perf_counter

from synapse.core.jobs.domain import uid
from synapse.core.resources import Request
from synapse.datasets.artifacts import checksum, encode, inventory, verify_inventory
from synapse.evaluation.cohort import Pilot, np
from synapse.evaluation.inference import BATCHES, FILES, MODELS, OUTPUTS, RATES, source
from synapse.evaluation.inference.benchmark import Linear, measure, verify
from synapse.evaluation.transfer.paired import paired
from synapse.evaluation.transfer.store import parent
from synapse.monitoring.qualification import Device
from synapse.monitoring.telemetry import Telemetry, guard
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory, gate, write_new
from synapse.storage.policy import read

ROOT = Path(__file__).resolve().parents[2]


def run(book: Catalog, sensor: Telemetry) -> None:
    begin = perf_counter()
    samples = []

    def check():
        elapsed = perf_counter() - begin
        if elapsed > 180:
            raise TimeoutError("benchmark deadline")
        sample = sensor.sample(elapsed)
        guard(sample, book.profile, gpu=False, stop_c=78)
        samples.append(sample.rss_bytes)

    check()
    pins = inventory(ROOT, FILES)
    transfer = source(ROOT)
    seal = checksum(transfer / "complete.json")
    manifest = read(transfer / "manifest.json")
    report = read(transfer / "report.json")
    pilot = Pilot(book)
    checkpoint = parent(ROOT)
    if (
        checksum(checkpoint / "complete.json") != manifest["parent"]
        or np.__version__ != manifest["numpy"]
        or encode(pilot.binding()) != encode(read(checkpoint / "manifest.json")["binding"])
    ):
        raise ValueError("model or data changed")
    models = read(checkpoint / "weights.json")["all"]
    # Reuse the verified, validation-only reader from the pinned Phase 14 worker.
    load = runpy.run_path(str(ROOT / "scripts/bench/transfer.py"))["validation"]
    raw, digest = load(pilot)
    normal, slow, total = paired(raw)
    del raw
    keys = normal.meta[:, [0, 1, 2, 4]].astype("<i8")
    if (
        digest != manifest["replay"]
        or hashlib.sha256(keys.tobytes()).hexdigest() != manifest["anchors"]
        or total != report["eligible"]
        or len(keys) != report["overall"]["windows"]
    ):
        raise ValueError("recorded support changed")
    check()
    rows = []
    timings = []
    for hz, data, field in zip(RATES, (normal, slow), ("reference", "probe"), strict=True):
        for name in MODELS:
            x = np.ascontiguousarray(
                data.own if name == "shared" else np.column_stack([data.own, data.context]),
                dtype=np.float64,
            )
            x.setflags(write=False)
            (expected,) = [s[field] for s in report["overall"]["scores"] if s["model"] == name]
            linear = Linear.prepare(models[name], x.shape[1])
            start = perf_counter()
            folded = linear.fold()
            setup_us = (perf_counter() - start) * 1e6
            delta = verify(x, models[name], linear, folded, data.target, expected)
            for batch in BATCHES:
                check()
                result, trace = measure(x, linear, folded, batch)
                rows.append(
                    dict(rate=hz, model=name, setup_us=setup_us, full_error=delta, **result)
                )
                timings.append(trace)
    check()
    folder = directory(ROOT, "checkpoints", "inference", uid())
    write_new(
        folder / "manifest.json", encode(dict(files=pins, transfer=seal, numpy=np.__version__))
    )
    write_new(folder / "timings.json", encode(dict(nanoseconds=timings)))
    write_new(
        folder / "report.json",
        encode(
            dict(
                windows=len(keys),
                rows=rows,
                seconds=perf_counter() - begin,
                peak_bytes=max(samples),
            )
        ),
    )
    verify_inventory(ROOT, FILES, pins)
    pilot.check()
    if checksum(source(ROOT) / "complete.json") != seal:
        raise ValueError("changed comparison")
    check()
    write_new(folder / "complete.json", encode(inventory(folder, OUTPUTS)))
    print("Matched windows", len(keys), "peak parent bytes", max(samples))
    for r in rows:
        print(
            r["model"],
            r["rate"],
            r["batch"],
            r["reference_us"],
            r["folded_us"],
            r["reference_p95_us"],
            r["folded_p95_us"],
            max(r["full_error"], r["max_error"]),
        )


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
