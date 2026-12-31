"""Audit a frozen pilot and prior curriculum evidence without opening any test rows."""

import re
from pathlib import Path
from typing import Any

from synapse.agents.team.receipts import access, current_folder
from synapse.agents.team.study import find, panel, retention, schedule
from synapse.agents.team.trials import Result
from synapse.core.jobs.domain import Fault
from synapse.datasets.artifacts import checksum
from synapse.evaluation.transfer import validate_groups
from synapse.evaluation.transfer.store import latest
from synapse.parsing.access import authorize
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory
from synapse.storage.policy import read


def retired_demos(root: Path) -> set[str]:
    """Opening a panel consumes it even if scoring is interrupted."""
    parts = ("checkpoints", "independent", "panel-1")
    if not root.joinpath(*parts, "manifest.json").exists():
        return set()
    panel = directory(root, *parts, create=False)
    version = read(panel / "manifest.json")["version"]
    if not re.fullmatch("[0-9a-f]{64}", version):
        raise ValueError("invalid independent panel version")
    manifest = directory(root, "datasets", "independent", version, create=False) / "manifest.json"
    if checksum(manifest) != version:
        raise ValueError("independent panel manifest changed")
    digests = {row["demo_sha"] for row in read(manifest)["binding"]["inputs"]}
    if len(digests) != 5 or not all(re.fullmatch("[0-9a-f]{64}", d) for d in digests):
        raise ValueError("invalid independent panel inputs")
    return digests


def unseen(book: Catalog, groups: list[dict[str, Any]], inputs: list[dict[str, Any]]) -> int:
    """Count new analysis-authorized digests. Match identity and evaluation rights still need review."""
    validate_groups(groups, inputs)
    spent = {g["sha256"] for g in inputs} | retired_demos(book.root)
    available = set()
    with book.read() as db:
        rows = db.execute("""SELECT d.id,d.sha256,s.id FROM demos d
            JOIN demo_sources o ON o.demo=d.id JOIN sources s ON s.id=o.source
            WHERE s.provider='hltv' AND d.map_name='de_mirage' AND d.availability='verified'""")
        for demo, digest, source in rows:
            if digest in spent:
                continue
            try:
                authorize(db, demo, source)
            except Fault as exc:
                if exc.status != 403:
                    raise
                continue
            available.add(digest)
    return len(available)


def prior(root: Path) -> dict[str, Any]:
    folder = find(root)
    if folder is None:
        raise ValueError("archived panel missing")
    results = [Result(**row) for row in read(folder / "shared.json")["matches"]]
    if [(r.seed, r.side) for r in results] != schedule(root):
        raise ValueError("invalid historical schedule")
    panels = [panel(results[:50]), panel(results[50:])]
    if panels != read(folder / "report.json")["panels"]:
        raise ValueError("inconsistent historical evidence")
    return dict(
        archive=checksum(folder / "complete.json"), failed_levels=retention(root), panels=panels
    )


def status(book: Catalog) -> dict[str, Any]:
    """Read verified metadata only. This routine cannot award advancement."""
    root = book.root
    permit = access(book)
    checkpoint = current_folder(root)
    if checkpoint is None:
        raise ValueError("missing real-data model")
    version = read(checkpoint / "manifest.json")["binding"]["version"]
    folder = directory(root, "datasets", "private-pilots", version, create=False)
    basis = read(folder / "basis.json")
    if (
        checksum(folder / "basis.json") != version
        or checksum(folder / "split.json") != basis["split"]
    ):
        raise ValueError("selection changed")
    groups = read(folder / "split.json")["groups"]
    candidates = unseen(book, groups, basis["inputs"])
    saved = read(checkpoint / "report.json")
    transfer = latest(root)
    if transfer is None:
        raise ValueError("missing sampling-rate study")
    matched = read(transfer / "report.json")["pairs"]
    old = prior(root)
    if access(book) != permit or current_folder(root) != checkpoint or latest(root) != transfer:
        raise ValueError("selection or grant changed")
    return dict(
        validation=dict(
            pilot_matches=len(groups),
            validation_2v2_windows=saved["pairs"]["windows"],
            validation_2v2_rounds=saved["pairs"]["rounds"],
            matched_2v2_player_windows=matched["windows"],
            complete_2v2_clocks_upper_bound=matched["windows"] // 4,
            matched_errors={
                x["model"]: {"hz8": x["reference"], "hz4": x["probe"]} for x in matched["scores"]
            },
        ),
        new_hashes_pending_review=candidates,
        simulation=dict(
            archived_wins=[p["wins"] for p in old["panels"]],
            archived_passes=[p["passed"] for p in old["panels"]],
            unqualified_levels=old["failed_levels"],
        ),
    )
