"""Canonical private integrity records. Verify the exact inventory before any reuse."""

import hashlib
import json
from pathlib import Path
from typing import Any

from synapse.storage.files import inspect_file


def encode(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()


def checksum(path: Path) -> str:
    inspect_file(path)
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def inventory(folder: Path, names: tuple[str, ...]) -> dict[str, dict[str, Any]]:
    return {
        name: {"bytes": inspect_file(folder / name), "sha256": checksum(folder / name)}
        for name in names
    }


def verify_inventory(folder: Path, names: tuple[str, ...], expected: object) -> None:
    if inventory(folder, names) != expected:
        raise ValueError("artifact mismatch")
