"""Evaluate the frozen candidate. Reconstruct prior gates before continuing."""

from hashlib import sha256
from pathlib import Path
from time import perf_counter

from synapse.core.resources import Request
from synapse.datasets.artifacts import encode, inventory, verify_inventory
from synapse.monitoring.qualification import Device
from synapse.monitoring.telemetry import Telemetry, guard
from synapse.reinforcement.curriculum import Progress
from synapse.reinforcement.ppo.learner import UPDATES, Learner, T
from synapse.reinforcement.rewards import Weights
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory, gate, write_new
from synapse.storage.policy import latest, read, results

ROOT = Path(__file__).resolve().parents[2]


def run(book: Catalog, sensor: Telemetry) -> None:
    start = perf_counter()
    last = -1.0

    def check() -> None:
        nonlocal last
        elapsed = perf_counter() - start
        if elapsed - last > 0.4:
            guard(sensor.sample(elapsed), book.profile, gpu=False, stop_c=80)
            last = elapsed
        if elapsed > 600:
            raise TimeoutError("progression window exceeded")

    check()
    folder = latest(ROOT, complete=True)
    manifest = read(folder / "manifest.json")
    files = manifest["files"]
    names = tuple(
        str(f.relative_to(ROOT).as_posix())
        for sub in ("simulation", "reinforcement")
        for f in sorted((ROOT / "src/synapse" / sub).rglob("*.py"))
    ) + (
        "configs/reinforcement/relay.json",
        "configs/simulation/layouts.json",
        "scripts/bench/policy.py",
        "uv.lock",
    )
    verify_inventory(ROOT, names, files)
    record = results(folder)[2]
    key = "C-17-full"
    binding = sha256(encode([manifest, key, record["demo_digest"]])).hexdigest()
    if record["binding"] != binding or record["key"] != key:
        raise ValueError("candidate mismatch")
    model = Learner(17, Weights.read(ROOT), binding)
    model.restore(
        directory(folder, key, create=False) / f"step-{UPDATES}.pt", record["snapshot"], UPDATES
    )
    control = Progress(record["snapshot"])
    for level in range(1, 9):
        entry = control.assess(level, model.choose, check)
        path = folder / f"level-{level}.json"
        if path.exists():
            if encode(entry) != encode(read(path)):
                raise ValueError("panel replay mismatch")
        else:
            write_new(path, encode(entry))
        print(level, [s["wins"] for s in entry["scores"]], entry["reasons"], flush=True)
    receipt = folder / "gates.json"
    panels = tuple(f"level-{i}.json" for i in range(1, 9))
    verify_inventory(ROOT, names, files)
    if not receipt.exists():
        write_new(receipt, encode(inventory(folder, panels)))
    verify_inventory(folder, panels, read(receipt))
    print("Highest verified", len(control.references))


if __name__ == "__main__":
    T.set_num_threads(1)
    T.use_deterministic_algorithms(True)
    book = Catalog(ROOT)
    with gate(ROOT, "worker"), Telemetry(ROOT, None, Device("cpu")) as sensor:
        token, _ = book.budget.reserve(
            Request("simulation", 5_000_000, 1_000_000, 1_000_000), exclusive=True
        )
        try:
            run(book, sensor)
        finally:
            book.budget.release(token)
