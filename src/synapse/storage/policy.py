"""Read immutable study outputs without importing a tensor runtime."""

import json
import re
from pathlib import Path
from typing import Any

from synapse.datasets.artifacts import verify_inventory
from synapse.storage.files import directory, inspect_file


def latest(root: Path, *, complete: bool = False) -> Path:
    base = directory(root, "storage", "simulation", "policy", create=False)
    items = [
        directory(base, p.name, create=False)
        for p in base.iterdir()
        if re.fullmatch("[a-f0-9]{32}", p.name)
    ]
    if complete:
        items = [p for p in items if (p / "complete.json").is_file()]
    if not items:
        raise FileNotFoundError
    return max(items, key=lambda p: (p / "manifest.json").stat().st_mtime_ns)


def read(path: Path) -> dict[str, Any]:
    inspect_file(path, limit=1_000_000)
    data = json.loads(path.read_bytes())
    if not isinstance(data, dict):
        raise ValueError("invalid record")
    return data


def results(folder: Path) -> list[dict[str, Any]]:
    names = tuple(f"result-{i}.json" for i in range(11))
    verify_inventory(folder, names, read(folder / "complete.json")["results"])
    return [read(folder / name) for name in names]
