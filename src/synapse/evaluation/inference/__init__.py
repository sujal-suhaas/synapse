"""Guard private CPU benchmark lineage without loading numerical dependencies."""

import re
from pathlib import Path

from synapse.datasets.artifacts import checksum, encode, verify_inventory
from synapse.evaluation.transfer.store import latest
from synapse.storage.files import directory
from synapse.storage.policy import read

CONFIG = "configs/evaluation/inference.json"
FILES = (
    CONFIG,
    "scripts/bench/inference.py",
    "src/synapse/evaluation/inference/__init__.py",
    "src/synapse/evaluation/inference/benchmark.py",
)
OUTPUTS = ("manifest.json", "report.json", "timings.json")
MODELS = ("shared", "team")
RATES = (8, 4)
BATCHES = (1, 256)
WARMUP = 40
REPEATS = 400
TOLERANCE = 1e-9
SPEEDUP = 1.1
TAIL = 1.05
SEED = 1501


def protocol(root: Path) -> None:
    fixed = dict(
        version=1,
        models=MODELS,
        rates=RATES,
        batch_sizes=BATCHES,
        warmup=WARMUP,
        repeats=REPEATS,
        absolute_tolerance=TOLERANCE,
        minimum_median_speedup=SPEEDUP,
        maximum_p95_ratio=TAIL,
        seed=SEED,
    )
    if encode(read(root / CONFIG)) != encode(fixed):
        raise ValueError("unreviewed inference protocol")


def source(root: Path) -> Path:
    protocol(root)
    transfer = latest(root)
    if transfer is None:
        raise ValueError("verified transfer receipt required")
    return transfer


def current(root: Path) -> Path | None:
    try:
        base = directory(root, "checkpoints", "inference", create=False)
    except FileNotFoundError:
        return None
    runs = [
        directory(base, p.name, create=False)
        for p in base.iterdir()
        if re.fullmatch("[0-9a-f]{32}", p.name)
    ]
    ready = [f for f in runs if (f / "complete.json").is_file()]
    if not ready:
        return None
    folder = max(ready, key=lambda p: (p / "complete.json").stat().st_mtime_ns)
    verify_inventory(folder, OUTPUTS, read(folder / "complete.json"))
    manifest = read(folder / "manifest.json")
    verify_inventory(root, FILES, manifest["files"])
    if checksum(source(root) / "complete.json") != manifest["transfer"]:
        raise ValueError("transfer changed")
    return folder
