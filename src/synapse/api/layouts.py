"""Check the saved simulator decision independently of the recording permissions."""

import re
from dataclasses import asdict
from pathlib import Path

from synapse.agents.team.study import FILES as CROSSWIND
from synapse.api.models import Strict
from synapse.core.jobs.domain import Fault
from synapse.datasets.artifacts import checksum, encode, verify_inventory
from synapse.evaluation.layouts import BASES, compare, layout
from synapse.storage.files import directory
from synapse.storage.policy import read


class LayoutScore(Strict):
    familiar: int
    wins: int
    passed: bool


def layout_report(root: Path) -> list[LayoutScore] | None:
    try:
        if not (root / "storage/simulation/layouts/probe-3/complete.json").is_file():
            return None
        run = directory(root, "storage", "simulation", "layouts", "probe-3", create=False)
        verify_inventory(
            run,
            ("manifest.json", "panel-0.json", "panel-1.json", "summary.json"),
            read(run / "complete.json"),
        )
        manifest = read(run / "manifest.json")
        base = directory(root, "storage", "simulation", "squad", create=False)
        parents = [
            directory(base, p.name, create=False)
            for p in base.iterdir()
            if re.fullmatch("[a-f0-9]{32}", p.name)
        ]
        parent = next(
            p
            for p in parents
            if (p / "complete.json").is_file()
            and checksum(p / "complete.json") == manifest["parent"]
        )
        names = (
            "capacity.json",
            "panel-944000.json",
            "panel-944100.json",
            "history-941000.json",
            "history-942000.json",
        )
        verify_inventory(
            parent, ("manifest.json", "summary.json", *names), read(parent / "complete.json")
        )
        files = (
            *CROSSWIND,
            "scripts/bench/rally.py",
            "src/synapse/agents/rally.py",
            "src/synapse/evaluation/rally.py",
            "src/synapse/reinforcement/curriculum/__init__.py",
            "src/synapse/reinforcement/curriculum/trials.py",
            "src/synapse/reinforcement/transfer/__init__.py",
            "src/synapse/simulation/env/scripts.py",
            "src/synapse/agents/lanes.py",
            "src/synapse/simulation/squad.py",
            "src/synapse/evaluation/squad.py",
            "scripts/bench/squad.py",
        )
        source = read(parent / "manifest.json")
        verify_inventory(root, files, source["files"])
        verify_inventory(
            root,
            (*files, "src/synapse/evaluation/layouts.py", "scripts/bench/layouts.py"),
            manifest["files"],
        )
        if (
            source["candidate"] != "objective"
            or not all(read(parent / n)["passed"] for n in names)
            or manifest["bases"] != list(BASES)
        ):
            raise ValueError("invalid admission")
        scores = []
        for i, seed in enumerate(BASES):
            expected = [asdict(layout(seed + j, 2 * i - 1)) for j in range(25)]
            if encode(manifest["layouts"][i]) != encode(expected):
                raise ValueError("invalid layouts")
            panel = read(run / f"panel-{i}.json")
            saved = panel["summary"]
            result = compare(seed, panel["known"], panel["fresh"], [saved["max_ns"]])
            result["ticks"] = sum(r["ticks"] for key in ("known", "fresh") for r in panel[key])
            if encode(result) != encode(saved):
                raise ValueError("changed decision")
            scores.append(
                LayoutScore(
                    familiar=result["familiar"], wins=result["wins"], passed=result["passed"]
                )
            )
        if read(run / "summary.json")["passed"] != all(s.passed for s in scores):
            raise ValueError("changed verdict")
        return scores
    except (
        ValueError,
        TypeError,
        KeyError,
        IndexError,
        OverflowError,
        StopIteration,
        Fault,
        OSError,
    ):
        raise Fault("output_mismatch", 409) from None
