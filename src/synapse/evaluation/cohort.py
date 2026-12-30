"""Consume a selected pilot without mounting the sealed label projection for training."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
from dataclasses import asdict, dataclass
from importlib import import_module
from pathlib import Path
from typing import Any

from synapse.acquisition.rights.ledger import Grant, freeze
from synapse.datasets.artifacts import checksum
from synapse.datasets.review import summary
from synapse.features.motion import CHANNELS
from synapse.parsing.access import authorize
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory, inspect_file

np = import_module("numpy")
type Array = Any


@dataclass
class Match:
    group: str
    raw: Array
    frames: Array
    indices: Array
    keys: Array
    rounds: Array
    truth: Array = None

    def attach(self, labels: Array) -> Array:
        if self.truth is not None:
            raise ValueError("already labeled")
        i = self.indices
        end = i + 8
        keep = (end < len(self.raw)) & (
            self.raw[end.clip(max=len(self.raw) - 1), 0] == self.keys[:, 0]
        )
        j = i[keep]
        if (
            not len(j)
            or not np.array_equal(labels[:, :2], self.keys[keep])
            or not np.array_equal(self.raw[j + 8, 2:4] - self.raw[j, 2:4], labels[:, 2:])
        ):
            raise ValueError("target support mismatch")
        self.indices = j
        self.keys = self.keys[keep]
        self.truth = labels[:, 2:].astype(np.float64)
        return keep

    def history(self, rows: slice) -> Array:
        return self.frames[self.indices[rows, None] + np.arange(-31, 1)]


def match(group: str, tables: dict[str, Array], transform: dict[str, Any]) -> Match:
    raw = tables["observations"]
    keys = raw[:, :2].astype(np.int64)
    delta = np.diff(keys, axis=0)
    if (
        not np.array_equal(keys, raw[:, :2])
        or (delta[:, 0] < 0).any()
        or (delta[delta[:, 0] == 0, 1] != 62500).any()
        or raw.shape[1] != 18
    ):
        raise ValueError("observation order")
    i = np.flatnonzero(keys[31:, 0] == keys[:-31, 0]) + 31
    if not len(i) or not np.array_equal(keys[i], tables["anchors"]):
        raise ValueError("anchor support mismatch")
    frames = raw[:, 2:].astype(np.float64)
    scale = transform["scale"]
    frames[:, :6] = (frames[:, :6] - scale["mean"]) / scale["scale"]
    frames = np.ascontiguousarray(frames, dtype=np.float32)
    if not np.isfinite(frames).all():
        raise ValueError("invalid history")
    data = Match(group, raw, frames, i, keys[i], tables["rounds"])
    if "labels" in tables:
        data.attach(tables["labels"])
    return data


class Pilot:
    def __init__(self, book: Catalog) -> None:
        self.book = book
        self.pin = directory(book.root, "configs", "private", create=False) / "pilot-version.txt"
        if summary(book) is None:
            raise ValueError("unavailable selection")
        self.selection = self.pin.read_text("ascii")
        self.revision, self.digest = self.selection.split()
        self.base = directory(book.root, "datasets", "private-pilots", self.revision, create=False)
        self.manifest = self.read(self.base / "manifest.json", self.digest)
        self.basis = self.read(self.base / "basis.json", self.revision)
        self.groups = self.read(self.base / "split.json", self.basis["split"])["groups"]
        self.transform = self.read(self.base / "transform.json", self.manifest["transform"])
        if (
            self.transform["channels"] != list(CHANNELS)
            or self.transform["train"] != self.partition("train")
            or [len(self.partition(p)) for p in ("train", "validation", "test")] != [3, 1, 1]
        ):
            raise ValueError("invalid training transform")
        with book.read() as db:
            self.grants = [
                freeze(db, g["source"], g["grant"]["scope"], "training")
                for g in self.basis["inputs"]
            ]
        self.check()

    def binding(self) -> dict[str, Any]:
        return {
            "version": self.revision,
            "manifest": self.digest,
            "split": self.groups,
            "transform": self.transform,
            "training": [asdict(g) for g in self.grants],
        }

    @staticmethod
    def read(path: Path, digest: str) -> dict[str, Any]:
        inspect_file(path, limit=65536)
        if checksum(path) != digest:
            raise ValueError("pilot integrity")
        obj: dict[str, Any] = json.loads(path.read_bytes())
        return obj

    def check(self) -> None:
        inspect_file(self.pin, limit=132)
        if self.pin.read_text("ascii") != self.selection:
            raise ValueError("selection changed")
        with self.book.read() as db:
            for g, grant in zip(self.basis["inputs"], self.grants, strict=True):
                analysis = authorize(db, g["demo"], g["source"], Grant(**g["grant"]))
                if grant != freeze(db, g["source"], analysis.scope, "training"):
                    raise ValueError("training review changed")

    def partition(self, name: str) -> list[str]:
        return [g["group"] for g in self.groups if g["partition"] == name]

    def _project(self, key: str, names: tuple[str, ...]) -> dict[str, Array]:
        self.check()
        folder = directory(self.base, key, create=False)
        receipt = self.read(folder / "receipt.json", self.manifest["groups"][key])
        if receipt["basis"] != self.revision or receipt["group"] != key:
            raise ValueError("group changed")
        for n in names:
            f = n + ".parquet"
            if checksum(folder / f) != receipt["files"][f]["sha256"]:
                raise ValueError("changed projection")
        root = self.book.root
        exe = (
            directory(
                root, ".runtime", "install", "parsers", "demoparser2", "Scripts", create=False
            )
            / "python.exe"
        )
        with tempfile.TemporaryDirectory(dir=directory(root, "checkpoints")) as tmp:
            subprocess.run(
                [exe, "-I", "-B", root / "scripts/forecast_rows.py", folder, *names],
                env={**os.environ, "OPENBLAS_NUM_THREADS": "1"},
                cwd=tmp,
                timeout=90,
                check=True,
            )
            self.check()
            return {n: np.load(Path(tmp) / (n + ".npy"), allow_pickle=False) for n in names}

    def load(self, partition: str) -> list[Match]:
        if partition not in ("train", "validation", "test"):
            raise ValueError("partition")
        names: tuple[str, ...] = ("observations", "anchors", "rounds")
        if partition != "test":
            names += ("labels",)
        return [
            match(key, self._project(key, names), self.transform)
            for key in self.partition(partition)
        ]

    def join_test(self, data: Match) -> Array:
        if [data.group] != self.partition("test") or data.truth is not None:
            raise ValueError("test group")
        return data.attach(self._project(data.group, ("labels",))["labels"])
