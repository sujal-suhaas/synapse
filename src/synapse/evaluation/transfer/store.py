"""Bind a small, immutable transfer report to its approved Phase 13 parent."""

import re
from pathlib import Path

from synapse.agents.team.receipts import current_folder
from synapse.datasets.artifacts import checksum, verify_inventory
from synapse.evaluation.transfer import CONFIG, protocol
from synapse.storage.files import directory
from synapse.storage.policy import read

FILES = (
    CONFIG,
    "src/synapse/evaluation/transfer/__init__.py",
    "src/synapse/evaluation/transfer/paired.py",
    "src/synapse/evaluation/transfer/store.py",
    "scripts/bench/transfer.py",
)
OUTPUTS = ("manifest.json", "report.json")


def parent(root: Path) -> Path:
    folder = current_folder(root)
    if folder is None:
        raise ValueError("no verified recorded model")
    return folder


def latest(root: Path) -> Path | None:
    try:
        base = directory(root, "checkpoints", "transfer", create=False)
    except FileNotFoundError:
        return None
    folders = [
        directory(base, p.name, create=False)
        for p in base.iterdir()
        if re.fullmatch("[a-f0-9]{32}", p.name)
    ]
    complete = [p for p in folders if (p / "complete.json").is_file()]
    if not complete:
        return None
    folder = max(complete, key=lambda p: (p / "complete.json").stat().st_mtime_ns)
    verify_inventory(folder, OUTPUTS, read(folder / "complete.json"))
    manifest = read(folder / "manifest.json")
    verify_inventory(root, FILES, manifest["files"])
    protocol(root)
    if checksum(parent(root) / "complete.json") != manifest["parent"]:
        raise ValueError("stale model binding")
    return folder
