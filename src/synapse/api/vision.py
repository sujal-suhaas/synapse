"""Only generated aggregate measures cross the local API. No capture endpoint."""

import re
from pathlib import Path
from typing import Annotated, Any, Literal

from pydantic import Field

from synapse.api.models import Strict
from synapse.core.jobs.domain import Fault
from synapse.datasets.artifacts import verify_inventory
from synapse.storage.files import directory
from synapse.storage.policy import read

type Architecture = Literal["tiny", "mobile", "residual"]
type Resolution = Literal[160, 224, 320, 416]
type Count = Annotated[int, Field(ge=0, le=128)]
type Timing = Annotated[float, Field(gt=0)]


class SizeResult(Strict):
    name: Architecture
    width: Resolution
    correct: Count
    p50_ms: Timing
    p95_ms: Timing
    pre_ms: Timing
    peak_gpu: int


class VisionStudy(Strict):
    encoder: Architecture
    width: Resolution
    validation: list[SizeResult]
    probes: dict[Literal["time", "structured", "visual", "fusion", "skip", "missing"], Count]
    correct: Count
    cache_bytes: int


def count(row: dict[str, Any]) -> int:
    (a, b), (c, d) = row["matrix"]
    if (
        any(type(v) is not int or v < 0 for v in (a, b, c, d))
        or row["support"] != 128
        or a + b != 64
        or c + d != 64
        or row["correct"] != a + d
    ):
        raise ValueError("invalid support")
    return int(a + d)


def project(folder: Path) -> VisionStudy:
    summary = read(folder / "complete.json")
    models = ("tiny", "mobile", "residual")
    rows = []
    for name in models:
        data = read(folder / f"{name}.json")
        if data["name"] != name or [r["width"] for r in data["validation"]] != [160, 224, 320, 416]:
            raise ValueError("unmatched sizes")
        for v in data["validation"]:
            if v["p95_ms"] < v["p50_ms"] or data["peak_gpu"] <= 0:
                raise ValueError("invalid measurement")
            rows.append(
                SizeResult.model_validate(
                    dict(
                        name=name,
                        correct=count(v),
                        width=v["width"],
                        p50_ms=v["p50_ms"],
                        p95_ms=v["p95_ms"],
                        pre_ms=v["pre_ms"],
                        peak_gpu=data["peak_gpu"],
                    )
                )
            )
    best = min(rows, key=lambda r: (-r.correct, r.p50_ms, models.index(r.name)))
    if (summary["encoder"], summary["width"]) != (best.name, best.width) or set(
        summary["probes"]
    ) != {"time", "structured", "visual", "fusion", "skip", "missing"}:
        raise ValueError("selection mismatch")
    return VisionStudy.model_validate(
        dict(
            encoder=best.name,
            width=best.width,
            validation=rows,
            correct=count(summary["test"]),
            cache_bytes=summary["cache_bytes"],
            probes={k: count(v) for k, v in summary["probes"].items()},
        )
    )


def latest_vision(root: Path) -> VisionStudy | None:
    try:
        base = directory(root, "storage", "simulation", "vision", create=False)
    except FileNotFoundError:
        return None
    try:
        candidates = [
            directory(base, p.name, create=False)
            for p in base.iterdir()
            if re.fullmatch("[a-f0-9]{32}", p.name)
        ]
        full = [
            p
            for p in candidates
            if (p / "complete.json").is_file()
            and read(p / "manifest.json")["target"].startswith("cuda:")
        ]
        if not full:
            return None
        folder = max(full, key=lambda p: (p / "complete.json").stat().st_mtime_ns)
        manifest = read(folder / "manifest.json")
        pinned = manifest["source"]
        allowed = tuple(
            p.relative_to(root).as_posix()
            for sub in ("vision", "models/fusion")
            for p in sorted((root / "src/synapse" / sub).rglob("*.py"))
        ) + ("configs/models/beacon.json", "scripts/bench/vision.py", "uv.lock")
        verify_inventory(root, allowed, pinned)
        return project(folder)
    except (ValueError, TypeError, KeyError, IndexError, AttributeError, OSError, Fault) as exc:
        raise Fault("output_mismatch", 409) from exc
