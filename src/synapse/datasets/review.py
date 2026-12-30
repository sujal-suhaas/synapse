"""Bounded receipt-only view. Never read position or label shards from HTTP."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from synapse.acquisition.rights.ledger import Grant
from synapse.core.jobs.domain import Fault
from synapse.parsing.access import authorize
from synapse.spatial.calibration import Track
from synapse.spatial.grid import Point, Profile, intervals
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory, inspect_file


@dataclass(frozen=True)
class Summary:
    version: str
    train: int
    validation: int
    test: int
    observations: int
    anchors: int
    labels: int
    excluded_intervals: int
    segments: int
    rounds: int


def _read(path: Path, expected: str, limit: int = 65536) -> dict[str, Any]:
    inspect_file(path, limit=limit)
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("receipt changed")
    doc = json.loads(raw)
    if not isinstance(doc, dict):
        raise ValueError("invalid receipt")
    return doc


def _load(book: Catalog, selection: Path) -> Summary:
    inspect_file(selection, limit=132)
    parts = selection.read_text(encoding="ascii").split()
    if len(parts) != 2 or not all(re.fullmatch("[a-f0-9]{64}", p) for p in parts):
        raise ValueError("selection")
    revision, digest = parts
    base = directory(book.root, "datasets", "private-pilots", revision, create=False)
    manifest = _read(base / "manifest.json", digest)
    basis = _read(base / "basis.json", revision)
    if (
        manifest["basis"] != revision
        or manifest["purpose"] != "private-analysis"
        or basis["profile"] != "mirage-private-v1"
    ):
        raise ValueError("version")
    plan = _read(base / "split.json", basis["split"])
    groups = plan["groups"]
    if len(groups) != 5 or len(basis["inputs"]) != 5:
        raise ValueError("group count")
    totals = {
        k: 0
        for k in ("observations", "anchors", "labels", "segments", "rounds", "excluded_intervals")
    }
    counts = {"train": 0, "validation": 0, "test": 0}
    with book.read() as db:
        for i, (group, origin) in enumerate(zip(groups, basis["inputs"], strict=True)):
            key = f"g{i}"
            if group["group"] != key or origin["group"] != key:
                raise ValueError("group order")
            authorize(db, origin["demo"], origin["source"], Grant(**origin["grant"]))
            counts[group["partition"]] += 1
            folder = directory(base, key, create=False)
            receipt = _read(folder / "receipt.json", manifest["groups"][key])
            if receipt["group"] != key or receipt["basis"] != revision:
                raise ValueError("wrong receipt")
            report = _read(folder / "quality.json", receipt["files"]["quality.json"]["sha256"])
            for k in totals:
                n = (
                    report["excluded"].get("ambiguous_round", 0)
                    if k == "excluded_intervals"
                    else report[k]
                )
                if type(n) is not int or not 0 <= n <= 4000000:
                    raise ValueError("invalid total")
                totals[k] += n
    if (
        list(counts.values()) != [3, 1, 1]
        or not 0 < totals["labels"] <= totals["anchors"] <= totals["observations"]
    ):
        raise ValueError("coverage")
    return Summary(revision[:12], **counts, **totals)


def summary(book: Catalog) -> Summary | None:
    try:
        folder = directory(book.root, "configs", "private", create=False)
        return _load(book, folder / "pilot-version.txt")
    except (OSError, ValueError, TypeError, KeyError, Fault, RecursionError):
        return None


@dataclass(frozen=True)
class Replay:
    schema: Literal[1]
    kind: Literal["training"]
    profile: Profile
    tracks: list[Track]
    step_us: int
    deaths_us: list[int]


def _preview(book: Catalog) -> Replay:
    folder = directory(book.root, "configs", "private", create=False)
    selection = folder / "pilot-version.txt"
    inspect_file(selection, limit=132)
    raw = selection.read_text(encoding="ascii")
    revision, digest = raw.split()
    _load(book, selection)
    if selection.read_text(encoding="ascii") != raw:
        raise ValueError("stale selection")
    pointer = folder / "pilot-preview.txt"
    inspect_file(pointer, limit=64)
    token = pointer.read_text(encoding="ascii")
    if not re.fullmatch("[0-9a-f]{64}", token):
        raise ValueError("invalid preview")
    preview = directory(book.root, "datasets", "private-previews", create=False)
    clip = _read(preview / (token + ".json"), token, 600000)
    base = directory(book.root, "datasets", "private-pilots", revision, create=False)
    manifest = _read(base / "manifest.json", digest)
    basis = _read(base / "basis.json", revision)
    groups = _read(base / "split.json", basis["split"])["groups"]
    key = clip["group"]
    if clip["version"] != revision or manifest["groups"][key] != clip["receipt"]:
        raise ValueError("wrong version")
    (index,) = [i for i, g in enumerate(groups) if g["group"] == key and g["partition"] == "train"]
    origin = basis["inputs"][index]
    if origin["inspected"] is not True or origin["group"] != key:
        raise ValueError("not reviewed")
    grid = Profile("de_mirage", origin["build"], 1, -3000, -2400, 2000, 1200, 100, -128)
    data = clip["data"]
    ticks = data["ticks"]
    if type(ticks) is not int or not 32 <= ticks <= 11520:
        raise ValueError("bad tick count")
    tracks = []
    for name, values in zip(("A", "B"), data["tracks"], strict=True):
        if len(values) != (ticks + 3) // 4:
            raise ValueError("missing samples")
        points = [
            Point(i * 62500, float(x), float(y), float(z), float(yaw), 1)
            for i, (x, y, z, yaw) in enumerate(values)
        ]
        tracks.append(Track(name, points, intervals(grid, points, max_us=62500, max_speed=500)))
    if not all(type(t) is int and 0 <= t < ticks for t in data["deaths"]):
        raise ValueError("invalid event")
    with book.read() as db:
        authorize(db, origin["demo"], origin["source"], Grant(**origin["grant"]))
    return Replay(1, "training", grid, tracks, 62500, [t * 15625 for t in data["deaths"]])


def replay(book: Catalog) -> Replay | None:
    try:
        return _preview(book)
    except (OSError, ValueError, TypeError, KeyError, Fault, RecursionError, OverflowError):
        return None
