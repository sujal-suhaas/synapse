"""Validate the frontend lock with local copies and no dependency install."""

import json
from pathlib import Path

import pytest

from scripts.prepare_console import check
from synapse.core.resources import Refused, usage
from synapse.storage.files import directory


def test_reviewed_packages() -> None:
    assert check(Path("frontend")) > 0


@pytest.mark.parametrize(
    "field,value",
    [
        ("integrity", "sha1-unsupported"),
        ("resolved", "file:unreviewed.tgz"),
        ("resolved", "https://example.invalid/unknown.tgz"),
        ("resolved", "https://registry.npmjs.org/unknown.tgz?key=test"),
        ("version", "0.0.0"),
    ],
)
def test_refuse_changed_direct_source(tmp_path: Path, field: str, value: str) -> None:
    manifest = Path("frontend/package.json")
    lock = Path("frontend/package-lock.json")
    (tmp_path / manifest.name).write_bytes(manifest.read_bytes())
    data = json.loads(lock.read_bytes())
    data["packages"]["node_modules/react"][field] = value
    (tmp_path / lock.name).write_text(json.dumps(data), encoding="utf8")
    with pytest.raises(Refused):
        check(tmp_path)


def test_charge_managed_assets_only(tmp_path: Path) -> None:
    root = directory(tmp_path, "frontend")
    modules = directory(root, "node_modules")
    (modules / "client.js").write_bytes(b"module")
    (directory(root, "dist") / "index.html").write_bytes(b"entry")
    (root / "unmanaged").write_bytes(b"not a dependency")
    assert usage(tmp_path, "dependencies") == 11
