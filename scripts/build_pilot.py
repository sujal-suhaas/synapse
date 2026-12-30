"""Run the reviewed five-match private analysis build. No model training or network access."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import tempfile
import time
from dataclasses import asdict
from pathlib import Path

import psutil

from synapse.acquisition.inspection import location
from synapse.acquisition.limits import LIMITS
from synapse.acquisition.rights.ledger import Grant
from synapse.core.jobs.domain import Fault, identifier
from synapse.core.resources import Refused, Request
from synapse.datasets.artifacts import checksum, encode, inventory, verify_inventory
from synapse.datasets.splits import Recording, freeze
from synapse.parsing.access import authorize
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory, gate, inspect_file, write_new

FILES = (
    "replay.parquet",
    "rounds.parquet",
    "deaths.parquet",
    "observations.parquet",
    "anchors.parquet",
    "labels.parquet",
    "quality.json",
)
STAGES = ("reference", "normalize", "compile_rows", "validate")


def resolve(book: Catalog, config: dict):
    groups = config["groups"]
    if len(groups) != 5 or [g["group"] for g in groups] != [f"g{i}" for i in range(5)]:
        raise ValueError("expected five ordered groups")
    cohort = []
    with book.read() as db:
        for g in groups:
            if g["reviewed"] is not True or type(g["inspected"]) is not bool:
                raise ValueError("group review")
            grant = authorize(db, identifier(g["demo"]), identifier(g["source"]))
            d = db.execute("SELECT * FROM demos WHERE id=?", (g["demo"],)).fetchone()
            if (
                d["map_name"] != "de_mirage"
                or d["build"] not in (10680, 10752)
                or d["protocol"] != 14141
            ):
                raise ValueError("unsupported map or build")
            path = location(book.root, d["object_id"])
            if inspect_file(path, limit=LIMITS.member_bytes) != d["size"]:
                raise ValueError("source size")
            cohort.append((g, grant, path, d["sha256"], d["build"]))
    if {b for g, _, _, _, b in cohort if g["inspected"]} != {b for *_, b in cohort}:
        raise ValueError("require audit per build")
    plan = freeze(
        [Recording(d, g["match"], g["group"], g["inspected"], True) for g, _, _, d, _ in cohort],
        config["seed"],
    )
    return cohort, plan


def run(book: Catalog, stage: str, cwd: Path, *args: str) -> None:
    profile = "awpy" if stage == "reference" else "demoparser2"
    exe = (
        directory(book.root, ".runtime", "install", "parsers", profile, "Scripts", create=False)
        / "python.exe"
    )
    if (
        stage not in (*STAGES, "preview")
        or psutil.virtual_memory().available < book.profile.ram_headroom + 2_000_000_000
    ):
        raise Refused("memory headroom")
    env = {
        **os.environ,
        "RAYON_NUM_THREADS": "2",
        "OPENBLAS_NUM_THREADS": "1",
        "POLARS_MAX_THREADS": "2",
    }
    cmd = [exe, "-I", "-B", book.root / "scripts/datasets" / (stage + ".py"), *args]
    start = time.monotonic()
    peak = 0
    with subprocess.Popen(
        cmd,
        cwd=cwd,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        stdin=subprocess.DEVNULL,
    ) as child:
        proc = psutil.Process(child.pid)
        try:
            while child.poll() is None:
                try:
                    peak = max(
                        peak,
                        proc.memory_info().rss
                        + sum(p.memory_info().rss for p in proc.children(recursive=True)),
                    )
                except psutil.NoSuchProcess:
                    pass
                if (
                    time.monotonic() - start > 240
                    or peak > min(book.profile.process_limit, 6_600_000_000)
                    or psutil.virtual_memory().available < book.profile.ram_headroom
                ):
                    raise Refused("worker limit")
                time.sleep(0.05)
        finally:
            if child.poll() is None:
                try:
                    for p in proc.children(recursive=True):
                        p.kill()
                finally:
                    child.kill()
    if child.returncode:
        raise ValueError("reader rejected input")
    print(
        f"{stage} passed, {time.monotonic() - start:.3f} s, sampled peak {peak} bytes", flush=True
    )


def publish(book: Catalog, config: dict, check_only: bool = False) -> Path:
    cohort, plan = resolve(book, config)
    root = book.root
    scripts = tuple(f"scripts/datasets/{s}.py" for s in STAGES) + (
        "src/synapse/features/motion.py",
        "src/synapse/datasets/windows/index.py",
        "src/synapse/parsing/audit.py",
        "configs/parsers/awpy.txt",
        "configs/parsers/demoparser2.txt",
    )
    basis = {
        "profile": "mirage-private-v1",
        "split": plan.checksum,
        "scripts": inventory(root, scripts),
        "inputs": [
            {**g, "grant": asdict(grant), "build": b, "sha256": d} for g, grant, _, d, b in cohort
        ],
    }
    revision = hashlib.sha256(encode(basis)).hexdigest()
    base = directory(root, "datasets", "private-pilots")
    final = base / revision
    exists = os.path.lexists(final)
    if not exists and check_only:
        raise ValueError("missing version")
    work = directory(base, revision if exists else "pending-" + revision, create=not exists)

    def ensure(g, grant):
        with book.read() as db:
            authorize(db, g["demo"], g["source"], grant)

    def fixed(name: str, data: bytes):
        file = work / name
        if os.path.lexists(file):
            if inspect_file(file) != len(data) or file.read_bytes() != data:
                raise ValueError("version mismatch")
        elif exists:
            raise ValueError("incomplete artifact")
        else:
            write_new(file, data)

    fixed("split.json", plan.encode())
    fixed("basis.json", encode(basis))
    groups = {}
    for g, grant, path, digest, build in cohort:
        key = g["group"]
        ensure(g, grant)
        if checksum(path) != digest:
            raise ValueError("changed recording")
        print("Checking", key, flush=True)
        if not exists and not os.path.lexists(work / key):
            with tempfile.TemporaryDirectory(dir=work) as temp:
                scratch = Path(temp)
                out = directory(scratch, "rows")
                if g["inspected"]:
                    run(book, "reference", scratch, str(path), str(build))
                    ensure(g, grant)
                run(book, "normalize", scratch, str(path))
                ensure(g, grant)
                run(
                    book,
                    "compile_rows",
                    out,
                    str(path),
                    str(build),
                    str(scratch),
                    "audit" if g["inspected"] else "build",
                )
                if checksum(path) != digest:
                    raise ValueError("input changed")
                write_new(
                    out / "receipt.json",
                    encode({"basis": revision, "group": key, "files": inventory(out, FILES)}),
                )
                ensure(g, grant)
                out.rename(work / key)
        folder = directory(work, key, create=False)
        receipt = folder / "receipt.json"
        inspect_file(receipt, limit=16384)
        info = json.loads(receipt.read_bytes())
        if info["basis"] != revision or info["group"] != key:
            raise ValueError("incompatible group")
        verify_inventory(folder, FILES, info["files"])
        groups[key] = checksum(receipt)
    if not exists:
        for g, grant, *_ in cohort:
            ensure(g, grant)
        run(book, "validate", work)
    transform = work / "transform.json"
    inspect_file(transform, limit=65536)
    doc = json.loads(transform.read_bytes())
    if doc["train"] != [g.group for g in plan.groups if g.partition == "train"]:
        raise ValueError("training assignment")
    digest = checksum(transform)
    for g, grant, *_ in cohort:
        ensure(g, grant)
    fixed(
        "manifest.json",
        encode(
            {
                "basis": revision,
                "groups": groups,
                "transform": digest,
                "purpose": "private-analysis",
            }
        ),
    )
    if not exists:
        with book.write() as db:
            for g, grant, *_ in cohort:
                authorize(db, g["demo"], g["source"], grant)
            work.rename(final)
    print("Verified private analysis version", revision)
    return final


def select_version(config: Path, version: Path) -> None:
    """An existing selection must be reviewed separately before changing it."""
    target = config.with_name("pilot-version.txt")
    value = f"{version.name} {checksum(version / 'manifest.json')}".encode("ascii")
    if os.path.lexists(target):
        if inspect_file(target, limit=132) != len(value) or target.read_bytes() != value:
            raise ValueError("another pilot is selected")
    else:
        write_new(target, value)


def preview(book: Catalog, config: Path, version: Path) -> None:
    basis = json.loads((version / "basis.json").read_bytes())
    groups = json.loads((version / "split.json").read_bytes())["groups"]
    idx = next(
        i
        for i, g in enumerate(groups)
        if g["partition"] == "train" and basis["inputs"][i]["inspected"]
    )
    key = groups[idx]["group"]
    source = version / key
    required = checksum(source / "receipt.json")
    if json.loads((version / "manifest.json").read_bytes())["groups"][key] != required:
        raise ValueError("review changed")
    folder = directory(book.root, "datasets", "private-previews")
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        scratch = Path(temp)
        run(book, "preview", scratch, str(source))
        data = scratch / "preview.json"
        inspect_file(data, limit=600000)
        payload = encode(
            dict(
                version=version.name,
                group=key,
                receipt=required,
                data=json.loads(data.read_bytes()),
            )
        )
        digest = hashlib.sha256(payload).hexdigest()
        pointer = config.with_name("pilot-preview.txt")
        with book.write() as db:
            for origin in basis["inputs"]:
                authorize(db, origin["demo"], origin["source"], Grant(**origin["grant"]))
            path = folder / (digest + ".json")
            if not os.path.lexists(path):
                write_new(path, payload)
            if checksum(path) != digest:
                raise ValueError("preview mismatch")
            if os.path.lexists(pointer):
                if inspect_file(pointer, limit=64) != 64 or pointer.read_text() != digest:
                    raise ValueError("different preview selected")
            else:
                write_new(pointer, digest.encode("ascii"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument(
        "--preview", action="store_true", help="Prepare a private training round for Maps"
    )
    parser.add_argument(
        "--select",
        action="store_true",
        help="Select for local review. Never replaces a different selection.",
    )
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    config = directory(root, "configs", "private", create=False) / "pilot.json"
    inspect_file(config, limit=16384)
    book = Catalog(root)
    with gate(root, "worker"):
        token, _ = book.budget.reserve(
            Request("datasets", 32 * 1024**2 if args.verify else 2_000_000_000), exclusive=True
        )
        try:
            version = publish(book, json.loads(config.read_bytes()), args.verify)
            if args.select or args.preview:
                select_version(config, version)
            if args.preview:
                preview(book, config, version)
        finally:
            book.budget.release(token)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, Fault, OSError, psutil.Error) as exc:
        raise SystemExit(
            f"Private build stopped ({exc.code if isinstance(exc, Fault) else type(exc).__name__}). Check grants, profiles, clocks, locks and storage."
        ) from None
