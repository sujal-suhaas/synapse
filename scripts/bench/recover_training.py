"""Two-process restart drill on the original training partition only."""

import argparse
import io
from pathlib import Path
from time import perf_counter

from synapse.core.jobs.domain import digest, identifier, uid
from synapse.core.resources import Request
from synapse.datasets.artifacts import encode, inventory, verify_inventory
from synapse.evaluation.cohort import Pilot, np
from synapse.imitation.engine import Engine
from synapse.models.movement import torch
from synapse.monitoring.qualification import Device
from synapse.monitoring.telemetry import Telemetry, guard
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory, gate, inspect_file, write_new
from synapse.storage.policy import read

ROOT = Path(__file__).resolve().parents[2]
CONFIG = "configs/training/movement.json"
FILES = (
    CONFIG,
    "uv.lock",
    "scripts/bench/recover_training.py",
    "src/synapse/imitation/engine.py",
    "src/synapse/models/movement.py",
    "src/synapse/evaluation/cohort.py",
)
SAVED = ("manifest.json", "paused.pt", "reference.pt", "cost.json")


def exact(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(exact(a[k], b[k]) for k in a)
    if isinstance(a, (tuple, list)):
        return len(a) == len(b) and all(exact(x, y) for x, y in zip(a, b, strict=True))
    if torch.is_tensor(a):
        return a.dtype == b.dtype and torch.equal(a, b)
    return a == b


def run(book: Catalog, sensor: Telemetry, resume: str | None):
    start = perf_counter()
    pilot = Pilot(book)
    rss = []

    def check():
        elapsed = perf_counter() - start
        if elapsed > 180:
            raise TimeoutError("drill deadline")
        sample = sensor.sample(elapsed)
        guard(sample, book.profile, gpu=False, stop_c=78)
        rss.append(sample.rss_bytes)
        pilot.check()

    def cost():
        return dict(seconds=perf_counter() - start, peak_bytes=max(rss))

    check()
    identity = identifier(resume) if resume else uid()
    out = directory(ROOT, "checkpoints", "rehearsal", identity, create=not resume)
    manifest = dict(
        pilot=pilot.binding(),
        files=inventory(ROOT, FILES),
        model="feedforward",
        seed=17,
        python_torch=str(torch.__version__),
        numpy=np.__version__,
    )
    key = digest(encode(manifest))
    if resume:
        verify_inventory(out, SAVED, read(out / "saved.json"))
        if encode(manifest) != encode(read(out / "manifest.json")):
            raise ValueError("changed inputs")
    else:
        write_new(out / "manifest.json", encode(manifest))

    groups = pilot.load("train")
    check()
    xs, ys = [], []
    for match in groups:
        if len(match.keys) < 1024:
            raise ValueError("missing training support")
        ix = np.linspace(0, len(match.keys) - 1, 1024, dtype=int)
        xs.append(match.frames[match.indices[ix, None] + np.arange(-31, 1)])
        ys.append(match.truth[ix])
    x, y = [torch.tensor(np.concatenate(a), dtype=torch.float32) for a in (xs, ys)]
    engine = Engine("feedforward", 17, read(ROOT / CONFIG), "cpu")
    order = engine.order(len(x))
    if resume:
        inspect_file(out / "paused.pt", limit=8000000)
        engine.restore((out / "paused.pt").read_bytes(), key)
        if (engine.progress.step, engine.progress.cursor) != (2, 1024):
            raise ValueError("wrong resume boundary")
    while engine.progress.step < 4:
        check()
        cursor = engine.progress.cursor
        batch = order[cursor : cursor + 512]
        engine.update(x[batch], y[batch])
        if engine.progress.step == 2:
            write_new(out / "paused.pt", engine.snapshot(key))
    check()
    verify_inventory(ROOT, FILES, manifest["files"])
    state = engine.snapshot(key)
    if not resume:
        write_new(out / "reference.pt", state)
        write_new(out / "cost.json", encode(cost()))
        write_new(out / "saved.json", encode(inventory(out, SAVED)))
        print(identity)
        return
    inspect_file(out / "reference.pt", limit=8000000)
    expected = torch.load(out / "reference.pt", map_location="cpu", weights_only=True)
    actual = torch.load(io.BytesIO(state), map_location="cpu", weights_only=True)
    if not exact(actual, expected):
        raise ValueError("resumed state differs")
    check()
    verify_inventory(out, SAVED, read(out / "saved.json"))
    write_new(out / "resumed.json", encode(dict(step=engine.progress.step, exact=True, **cost())))
    write_new(out / "complete.json", encode(inventory(out, (*SAVED, "saved.json", "resumed.json"))))
    print("Exact CPU recovery", read(out / "cost.json"), read(out / "resumed.json"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--resume")
    args = parser.parse_args()
    book = Catalog(ROOT)
    with gate(ROOT, "worker"), Telemetry(ROOT, None, Device("cpu")) as sensor:
        token, _ = book.budget.reserve(
            Request("checkpoints", 18000000, 512000000, 8000000), exclusive=True
        )
        try:
            run(book, sensor, args.resume)
        finally:
            book.budget.release(token)
