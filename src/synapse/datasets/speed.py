"""Audit replay-derived speed without exposing the audit projection to a model."""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from synapse.core.resources import usage
from synapse.datasets.artifacts import checksum
from synapse.evaluation.cohort import Match, Pilot, np
from synapse.storage.files import directory, inspect_file

type Record = dict[str, Any]


@dataclass(frozen=True)
class Sample:
    history: Any
    movement: Any
    speed: Any
    valid: Any


def audit(m: Match, native: Any, cfg: Record) -> Record:
    raw = m.raw
    if (
        native.shape != (len(raw), 4)
        or not np.isfinite(native).all()
        or not np.array_equal(raw[:, :2], native[:, :2])
        or not np.isin(native[:, 2], cfg["sides"]).all()
    ):
        raise ValueError("native alignment")
    delta = np.abs(native[:, 3] - raw[:, 7])
    if not np.isfinite(delta).all() or (delta > cfg["absolute_tolerance"]).any():
        raise ValueError("native speed disagreement")
    candidates = np.flatnonzero(raw[31:, 0] == raw[:-31, 0]) + 31
    ok = np.isin(candidates, m.indices, assume_unique=True)
    if (
        m.truth is None
        or not np.array_equal(candidates[ok], m.indices)
        or not np.array_equal(raw[m.indices + 8, 0], raw[m.indices, 0])
        or not np.all(raw[m.indices + 8, 1] - raw[m.indices, 1] == 500000)
    ):
        raise ValueError("invalid horizon")
    strata = []
    for side in cfg["sides"]:
        belongs = native[candidates, 2] == side
        slow = raw[candidates, 7] < cfg["regime_boundary"]
        total = int(belongs.sum())
        eligible = int((belongs & ok).sum())
        if eligible < cfg["min_labels_per_side"] or eligible / total < cfg["min_coverage"]:
            raise ValueError("insufficient side support")
        for regime, subset in [("slow", slow), ("moving", ~slow)]:
            selected = belongs & subset
            n = int((selected & ok).sum())
            if n < cfg["minimum_regime_labels"]:
                raise ValueError("insufficient regime support")
            strata.append(
                dict(
                    side=side,
                    regime=regime,
                    anchors=int(selected.sum()),
                    valid=n,
                    missing=int((selected & ~ok).sum()),
                    coverage=n / int(selected.sum()),
                )
            )
    return dict(
        anchors=len(candidates),
        valid=len(m.indices),
        max_difference=float(delta.max()),
        strata=strata,
    )


def sample(m: Match, n: int) -> Sample:
    # Sample before consulting label availability. Missing does not mean stopped.
    raw = m.raw
    anchors = np.flatnonzero(raw[31:, 0] == raw[:-31, 0]) + 31
    if not 0 < n <= len(anchors) or m.truth is None:
        raise ValueError("sample support")
    i = anchors[np.linspace(0, len(anchors) - 1, n, dtype=int)]
    x = raw[i[:, None] + np.arange(-31, 1), 2:].astype(np.float32)
    pos = np.searchsorted(m.indices, i)
    valid = np.isin(i, m.indices, assume_unique=True)
    speed = np.full(n, np.nan, dtype=np.float32)
    xy = np.full((n, 2), np.nan, dtype=np.float32)
    speed[valid] = raw[i[valid] + 8, 7]
    xy[valid] = m.truth[pos[valid]]
    if (
        not valid.any()
        or not np.isfinite(x).all()
        or not np.isfinite(speed[valid]).all()
        or not np.isfinite(xy[valid]).all()
    ):
        raise ValueError("invalid projection")
    return Sample(x, xy, speed, valid)


def native_rows(pilot: Pilot, folder: Path, receipt: Record) -> Any:
    root = pilot.book.root
    replay = folder / "replay.parquet"
    if checksum(replay) != receipt["files"]["replay.parquet"]["sha256"]:
        raise ValueError("replay integrity")
    exe = (
        directory(root, ".runtime", "install", "parsers", "demoparser2", "Scripts", create=False)
        / "python.exe"
    )
    with tempfile.TemporaryDirectory(dir=directory(root, "checkpoints")) as tmp:
        subprocess.run(
            [exe, "-I", "-B", root / "scripts/datasets/native_speed.py", replay],
            env={**os.environ, "OPENBLAS_NUM_THREADS": "1"},
            cwd=tmp,
            timeout=90,
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        pilot.check()
        return np.load(Path(tmp) / "native.npy", allow_pickle=False)


def capacity(pilot: Pilot, sizes: list[int], margin: float) -> Record:
    book = pilot.book
    used = usage(book.root, "datasets")
    free = shutil.disk_usage(book.root).free
    with book.read() as db:
        holds = dict(db.execute("SELECT category,SUM(peak) FROM holds GROUP BY category"))
        demos = [
            db.execute("SELECT size FROM demos WHERE id=?", (g["demo"],)).fetchone()[0]
            for g in pilot.basis["inputs"]
        ]
    stage = int(np.ceil(max(sizes) * margin))
    demo = int(np.ceil(max(demos) * margin))
    disk = max(0, free - sum(holds.values()) - book.profile.reserve)
    datasets = max(0, book.profile.limits["datasets"] - used - holds.get("datasets", 0))
    originals = max(
        0, book.profile.limits["demos"] - usage(book.root, "demos") - holds.get("demos", 0)
    )
    return dict(
        group_bytes=sizes,
        largest_demo_bytes=max(demos),
        dataset_budget_bytes=datasets,
        demo_budget_bytes=originals,
        available_after_reserve_bytes=disk,
        projected_dataset_bytes=stage,
        projected_demo_bytes=demo,
        additional_upper_bound=max(
            0, min((disk - stage - demo) // (stage + demo), datasets // stage, originals // demo)
        ),
        admitted=0,
    )


def collect(
    pilot: Pilot, cfg: Record, n: int, check: Callable[[], None]
) -> tuple[list[Sample], Record]:
    origins = {g["group"]: g for g in pilot.basis["inputs"]}
    order = pilot.partition("train") + pilot.partition("validation")
    if (
        len(set(order)) != 4
        or set(order) & set(pilot.partition("test"))
        or len({origins[g]["match"] for g in order}) != 4
    ):
        raise ValueError("independent development groups required")
    rows = []
    groups = []
    sizes = []
    for part in ("train", "validation"):
        for m in pilot.load(part):
            check()
            g = origins[m.group]
            folder = directory(pilot.base, m.group, create=False)
            receipt = pilot.read(folder / "receipt.json", pilot.manifest["groups"][m.group])
            size = sum(inspect_file(folder / name) for name in receipt["files"])
            sizes.append(size)
            result = audit(m, native_rows(pilot, folder, receipt), cfg)
            rows.append(sample(m, n))
            groups.append(dict(partition=part, build=g["build"], bytes=size, **result))
            check()
    if {r["build"] for r in groups} != set(cfg["builds"]):
        raise ValueError("build coverage")
    return rows, dict(groups=groups, capacity=capacity(pilot, sizes, cfg["expansion_margin"]))
