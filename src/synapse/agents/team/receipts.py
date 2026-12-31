"""Read a completed, locally authorized HLTV study without loading model libraries."""

import json
import re
from pathlib import Path

from synapse.datasets.artifacts import checksum, verify_inventory
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory
from synapse.storage.policy import read
from synapse.training.store import permission

FILES = (
    "scripts/bench/recorded_teams.py",
    "scripts/datasets/team_rows.py",
    "src/synapse/agents/team/recorded.py",
    "src/synapse/agents/team/receipts.py",
    "src/synapse/evaluation/cohort.py",
    "uv.lock",
)
OUTPUTS = ("manifest.json", "weights.json", "report.json")


def access(book: Catalog) -> str:
    key = permission(book, "mirage")
    pin = directory(book.root, "configs", "private", create=False) / "pilot-version.txt"
    version = pin.read_text("ascii").split()[0]
    basis = directory(book.root, "datasets", "private-pilots", version, create=False) / "basis.json"
    if checksum(basis) != version:
        raise ValueError("pilot changed")
    inputs = json.loads(basis.read_bytes())["inputs"]
    if any(len({g[field] for g in inputs}) != 5 for field in ("match", "sha256", "demo")):
        raise ValueError("distinct matches required")
    with book.read() as db:
        for g in inputs:
            row = db.execute(
                "SELECT s.provider,d.sha256 FROM sources s JOIN demo_sources o ON o.source=s.id JOIN demos d ON d.id=o.demo WHERE s.id=? AND d.id=?",
                (g["source"], g["demo"]),
            ).fetchone()
            if row is None or tuple(row) != ("hltv", g["sha256"]):
                raise ValueError("HLTV origin required")
    return key


def current_folder(root: Path) -> Path | None:
    try:
        base = directory(root, "checkpoints", "recorded-teams", create=False)
    except FileNotFoundError:
        return None
    runs = [
        directory(base, f.name, create=False)
        for f in base.iterdir()
        if re.fullmatch("[0-9a-f]{32}", f.name)
    ]
    complete = [f for f in runs if (f / "complete.json").is_file()]
    if not complete:
        return None
    folder = max(complete, key=lambda f: (f / "complete.json").stat().st_mtime_ns)
    verify_inventory(folder, OUTPUTS, read(folder / "complete.json"))
    manifest = read(folder / "manifest.json")
    verify_inventory(root, FILES, manifest["files"])
    if manifest["permission"] != access(Catalog(root)):
        raise ValueError("review changed")
    return folder
