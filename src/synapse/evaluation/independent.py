"""Bind private evaluation rights and enforce separation from the spent pilot."""

from dataclasses import asdict
from typing import Any

from synapse.acquisition.inspection import location
from synapse.datasets.artifacts import checksum, encode
from synapse.evaluation.transfer import MODELS
from synapse.evaluation.transfer.store import latest, parent
from synapse.parsing.access import authorize
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory
from synapse.storage.policy import read

CONFIG = "configs/evaluation/independent.json"
PROFILES = ((10680, 14141), (10752, 14141), (10772, 14155), (10772, 14164), (10772, 14165))
SEED = 1402
DRAWS = 10000
type Record = dict[str, Any]


def separate(rows: list[Record], prior: set[str], spent: set[str]) -> None:
    if len(rows) != 5 or len(prior) != 5 or len(spent) != 5:
        raise ValueError("require two five-match cohorts")
    for key in ("match", "archive", "demo_sha", "demo"):
        if len({r[key] for r in rows}) != 5:
            raise ValueError("duplicate recording or family")
    if any(row["match"] in prior or row["demo_sha"] in spent for row in rows):
        raise ValueError("previously used match")
    if any((row["build"], row["protocol"]) not in PROFILES for row in rows):
        raise ValueError("unreviewed profile")


def binding(book: Catalog, *, verify_bytes: bool = False) -> Record:
    root = book.root
    config = read(root / CONFIG)
    if encode(config) != encode(
        dict(
            profile="mirage-independent-1",
            partition="evaluation",
            matches=5,
            horizon_ms=500,
            source_hz=64,
            reference_hz=8,
            probe_hz=4,
            models=MODELS,
            build_protocol=PROFILES,
            seed=SEED,
            match_draws=DRAWS,
        )
    ):
        raise ValueError("changed protocol")
    model = parent(root)
    previous = latest(root)
    if previous is None:
        raise ValueError("no baseline comparison")
    pin = read(model / "manifest.json")["binding"]["version"]
    basis = directory(root, "datasets", "private-pilots", pin, create=False) / "basis.json"
    if checksum(basis) != pin:
        raise ValueError("changed pilot")
    spent = {x["sha256"] for x in read(basis)["inputs"]}
    private = directory(root, "configs", "private", create=False)
    cohort = read(private / "holdout-cohort.json")
    permit = read(private / "holdout-permit.json")
    grant = read(private / "qualification-grant.json")
    downloads = read(private / "qualification-downloads.json")
    links = private / "qualification-matches.txt"
    if (
        cohort["permit"] != checksum(private / "holdout-permit.json")
        or permit["grant"] != checksum(private / "qualification-grant.json")
        or permit["downloads"] != checksum(private / "qualification-downloads.json")
        or not grant["scope_sha256"] == downloads["scope_sha256"] == checksum(links)
        or grant["expiry"] is not None
        or grant["training"] is not False
        or grant["matches"] != 5
        or not {"private parsing", "private model evaluation"}.issubset(grant["uses"])
    ):
        raise ValueError("evaluation review changed")
    earlier = directory(root, "demos", "packages", create=False) / "matches.txt"
    prior = {
        s.split("/")[4]
        for s in earlier.read_text("utf8").splitlines()
        if s.startswith("https://www.hltv.org/matches/")
    }
    rows = cohort["inputs"]
    separate(rows, prior, spent)
    with book.read() as db:
        for row, download, url in zip(
            rows, downloads["files"], links.read_text("utf8").splitlines(), strict=True
        ):
            if (
                row["archive"] != download["sha256"]
                or row["match"] != download["match"]
                or not url.startswith("https://www.hltv.org/matches/" + row["match"] + "/")
            ):
                raise ValueError("origin mismatch")
            review = authorize(db, row["demo"], permit["source"])
            if (
                review.scope != permit["scope"]
                or db.execute(
                    "SELECT COUNT(*) FROM source_reviews WHERE id IN (?,?) AND evidence=? AND basis='written_consent'",
                    (review.intake, review.review, permit["evidence"]),
                ).fetchone()[0]
                != 2
            ):
                raise ValueError("changed review")
            item = db.execute(
                """SELECT d.object_id,d.build,d.protocol,d.sha256 FROM demos d
                JOIN import_items i ON i.demo=d.id JOIN imports b ON b.id=i.batch JOIN sources s ON s.id=b.source
                WHERE d.id=? AND d.map_name='de_mirage' AND b.id=? AND b.source=? AND s.provider='hltv' AND i.state='imported'""",
                (row["demo"], permit["batch"], review.source),
            ).fetchone()
            if item is None or tuple(item)[1:] != (row["build"], row["protocol"], row["demo_sha"]):
                raise ValueError("catalog mismatch")
            row.update(grant=asdict(review), object_id=item[0])
            if verify_bytes and checksum(location(root, item[0])) != row["demo_sha"]:
                raise ValueError("changed replay")
    return dict(
        config=config,
        inputs=rows,
        permit=cohort["permit"],
        model=checksum(model / "complete.json"),
        baseline=checksum(previous / "complete.json"),
        pilot=pin,
        prior=checksum(earlier),
    )
