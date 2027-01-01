"""Small, authenticated views of retired experiments. Never run a study on read."""

import sqlite3
from math import isclose
from pathlib import Path
from typing import Annotated, Any

from pydantic import Field

from synapse.api.models import Strict
from synapse.core.jobs.domain import Fault
from synapse.datasets.artifacts import checksum, encode, verify_inventory
from synapse.evaluation.independent import binding
from synapse.evaluation.transfer import MODELS
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory
from synapse.storage.policy import read

type Positive = Annotated[int, Field(gt=0)]
type Error = Annotated[float, Field(ge=0)]
type Scores = Annotated[list[Error], Field(min_length=3, max_length=3)]
type Record = dict[str, Any]


class MatchErrors(Strict):
    label: Annotated[str, Field(pattern=r"^[A-Za-z0-9 -]{1,64}$")]
    rounds: Positive
    windows: Positive
    pairs: Annotated[int, Field(ge=0)]
    hz8: Scores
    hz4: Scores


class Independent(Strict):
    matches: Annotated[list[MatchErrors], Field(min_length=5, max_length=5)]
    hz8: Scores
    hz4: Scores
    gain_interval: Annotated[list[float], Field(min_length=2, max_length=2)]
    seconds: Error
    sampled_bytes: Positive


def project(scores: Record, labels: list[str], resources: Record) -> Independent:
    summary = scores["summary"]
    overall = summary["overall"]
    matches = []
    for name, row in zip(labels, scores["matches"], strict=True):
        values = {
            rate: [row[rate]["scores"][model]["overall"]["mean"] for model in MODELS]
            for rate in ("hz8", "hz4")
        }
        match = MatchErrors(
            label=name,
            rounds=row["rounds"],
            windows=row["windows"],
            pairs=row["players_2v2"],
            **values,
        )
        if max(match.pairs, match.rounds) > match.windows:
            raise ValueError("bad support")
        matches.append(match)
    report = Independent(
        matches=matches,
        hz8=[overall[m]["hz8"]["mean"] for m in MODELS],
        hz4=[overall[m]["hz4"]["mean"] for m in MODELS],
        gain_interval=overall["team"]["gain_over_velocity"]["interval"],
        seconds=resources["seconds"],
        sampled_bytes=resources["peak_bytes"],
    )
    if (
        len(set(labels)) != 5
        or summary["rounds"] != sum(m.rounds for m in matches)
        or overall["windows"] != sum(m.windows for m in matches)
        or report.gain_interval[0] > report.gain_interval[1]
    ):
        raise ValueError("inconsistent cohort")
    for key in ("hz8", "hz4"):
        for index, mean in enumerate(getattr(report, key)):
            if not isclose(mean, sum(getattr(m, key)[index] for m in matches) / 5):
                raise ValueError("bad match weighting")
    return report


def independent_report(root: Path) -> Independent | None:
    try:
        if not (root / "checkpoints/independent/panel-1/complete.json").is_file():
            return None
        run = directory(root, "checkpoints", "independent", "panel-1", create=False)
        verify_inventory(
            run, ("manifest.json", "scores.json", "resources.json"), read(run / "complete.json")
        )
        manifest = read(run / "manifest.json")
        verify_inventory(
            root,
            (
                "scripts/bench/independent.py",
                "src/synapse/evaluation/heldout_scores.py",
                "src/synapse/evaluation/formation.py",
            ),
            manifest["files"],
        )
        base = directory(root, "datasets", "independent", manifest["version"], create=False)
        if checksum(base / "manifest.json") != manifest["version"]:
            raise ValueError("changed roster")
        prep = read(base / "manifest.json")
        verify_inventory(
            root,
            (
                "configs/evaluation/independent.json",
                "configs/parsers/awpy.txt",
                "configs/parsers/demoparser2.txt",
                "scripts/bench/prepare_independent.py",
                "scripts/datasets/compile_rows.py",
                "scripts/datasets/independent.py",
                "scripts/datasets/reference.py",
                "scripts/datasets/team_rows.py",
                "src/synapse/evaluation/independent.py",
                "src/synapse/parsing/audit.py",
                "src/synapse/parsing/round_review.py",
            ),
            prep["files"],
        )
        current = binding(Catalog(root))
        if (
            encode(current) != encode(prep["binding"])
            or current["model"] != manifest["model"]
            or manifest["receipts"] != read(base / "complete.json")
        ):
            raise ValueError("stale evidence")
        private = directory(root, "configs", "private", create=False)
        path = private / "holdout-labels.json"
        names = read(path) if path.exists() else {}
        labels = []
        for i, item in enumerate(current["inputs"]):
            key = f"match-{i}"
            folder = directory(base, key, create=False)
            if checksum(folder / "complete.json") != manifest["receipts"][key]:
                raise ValueError("changed projection")
            verify_inventory(folder, ("rows.npy", "quality.json"), read(folder / "complete.json"))
            labels.append(names.get(item["match"], f"Match {i + 1}"))
        return project(read(run / "scores.json"), labels, read(run / "resources.json"))
    except (
        ValueError,
        KeyError,
        TypeError,
        IndexError,
        OverflowError,
        RuntimeError,
        Fault,
        sqlite3.Error,
        OSError,
    ):
        raise Fault("output_mismatch", 409) from None
