"""Private Phase 8 experiment. Use the locked CPU environment from the checkout root."""

import argparse
import hashlib
import io
import json
import platform
import shutil
import subprocess
import time
from pathlib import Path

from synapse.core.jobs.domain import stamp, uid
from synapse.core.resources import Request
from synapse.datasets.artifacts import checksum, encode, inventory
from synapse.datasets.speed import collect
from synapse.evaluation.cohort import Pilot, np
from synapse.imitation.behavior import controls, decision, fit, folds, prepare
from synapse.models.behavior import ARMS, build
from synapse.models.movement import torch
from synapse.monitoring.qualification import Device
from synapse.monitoring.telemetry import Telemetry, guard
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory, gate, inspect_file, write_new
from synapse.training.store import digest, permission

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    "configs/models/behavior.json",
    "configs/datasets/speed.json",
    "uv.lock",
    "scripts/behavior.py",
    "scripts/datasets/native_speed.py",
    "scripts/forecast_rows.py",
    "src/synapse/datasets/speed.py",
    "src/synapse/models/behavior.py",
    "src/synapse/imitation/behavior.py",
    "src/synapse/evaluation/cohort.py",
)
BUDGET = 800_000_000


def git(*args):
    command = ["rtk", "proxy", "git"] if shutil.which("rtk") else ["git"]
    return subprocess.check_output([*command, *args], cwd=ROOT).decode().strip()


def snapshot(net):
    f = io.BytesIO()
    torch.save(net.state_dict(), f)
    return f.getvalue()


def persist(folder, name, data):
    path = folder / name
    write_new(path, data)
    if inspect_file(path) != len(data) or path.read_bytes() != data:
        raise ValueError("write verification")
    return checksum(path)


def run(book, watch, audit_only):
    start = time.monotonic()
    pilot = Pilot(book)
    permit = permission(book, "mirage")
    cfg, gates = [json.loads((ROOT / f).read_bytes()) for f in FILES[:2]]
    if (
        cfg["profile"] != "half-second-speed-v1"
        or cfg["seeds"] != [17, 41, 73]
        or cfg["windows"] != 2048
        or gates["version"] != "native-speed-v1"
    ):
        raise ValueError("unreviewed configuration")
    peak = 0

    def check():
        nonlocal peak
        elapsed = time.monotonic() - start
        sensor = watch.sample(elapsed)
        guard(sensor, book.profile, gpu=False, stop_c=80)
        if elapsed > cfg["timeout_seconds"] or sensor.rss_bytes >= cfg["max_rss"]:
            raise RuntimeError("budget")
        pilot.check()
        peak = max(peak, sensor.rss_bytes)
        return sensor.rss_bytes

    check()
    if watch.sample(0).ram_available_bytes < book.profile.ram_headroom + cfg["max_rss"]:
        raise RuntimeError("RAM allowance")
    parent = directory(book.root, "checkpoints", "behavior-v1")
    key = uid()
    folder = directory(parent, key)
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    files = inventory(ROOT, FILES)
    if git("status", "--porcelain", "--", *FILES):
        raise ValueError("commit experiment inputs first")
    manifest = dict(
        id=key,
        created=stamp(),
        protocol=cfg,
        audit=gates,
        files=files,
        pilot=pilot.binding(),
        permit=permit,
        revision=git("rev-parse", "HEAD"),
        dirty=bool(git("status", "--porcelain")),
        runtime=dict(
            python=platform.python_version(),
            platform=platform.platform(),
            torch=torch.__version__,
            numpy=np.__version__,
            device="cpu",
            threads=2,
            deterministic=True,
            precision="float32",
            reserved=BUDGET,
        ),
        audit_only=audit_only,
        initial={},
    )
    if not audit_only:
        for seed in cfg["seeds"]:
            for arm in ARMS:
                name = f"initial-{seed}-{arm}.pt"
                manifest["initial"][name] = persist(
                    folder, name, snapshot(build(arm, cfg["hidden"], seed))
                )
    binding = persist(folder, "manifest.json", encode(manifest))
    rows, review = collect(pilot, gates, cfg["windows"], check)
    review["elapsed_seconds"] = time.monotonic() - start
    review["peak_sampled_rss"] = peak
    audit_hash = persist(folder, "audit.json", encode(review))
    print("Audit complete for four development groups.", flush=True)
    if audit_only:
        return
    threshold = gates["regime_boundary"] / cfg["speed_unit"]
    results = []
    artifacts = {}
    for indices, held in folds():
        train = prepare([rows[i] for i in indices], cfg)
        validation = prepare([rows[held]], cfg)
        fold = dict(
            held=held,
            train=indices,
            controls=controls(train, validation, cfg, threshold),
            scores=[],
            training_support=train.masks.sum(dim=0).tolist(),
            training_windows=len(train.x),
            history_digest=hashlib.sha256(validation.x.numpy().tobytes()).hexdigest(),
            train_digest=hashlib.sha256(train.x.numpy().tobytes()).hexdigest(),
        )
        for seed in cfg["seeds"]:
            for arm in ARMS:
                check()
                result, net = fit(arm, seed, train, validation, cfg, threshold, check)
                artifact = f"hold-{held}-{seed}-{arm}.pt"
                artifacts[artifact] = persist(folder, artifact, snapshot(net))
                fold["scores"].append(result)
        results.append(fold)
        persist(folder, f"fold-{held}.json", encode(fold))
        print(f"Completed comparison {len(results)}/4.", flush=True)
    check()
    if any(checksum(folder / name) != value for name, value in artifacts.items()):
        raise ValueError("checkpoint changed")
    if files != inventory(ROOT, FILES) or permit != permission(book, "mirage"):
        raise ValueError("binding changed")
    report = dict(
        schema=1,
        id=key,
        created=stamp(),
        permit=permit,
        manifest=binding,
        audit=audit_hash,
        artifacts=artifacts,
        folds=results,
        decision=decision(results, cfg),
        elapsed_seconds=time.monotonic() - start,
        peak_sampled_rss=peak,
    )
    persist(parent, digest(report) + ".json", encode(report))
    print("Verified private results saved. No test split opened.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["audit", "compare"])
    args = parser.parse_args()
    book = Catalog(ROOT)
    with gate(ROOT, "worker"), Telemetry(ROOT, torch, Device("cpu")) as watch:
        token, _ = book.budget.reserve(Request("checkpoints", BUDGET), exclusive=True)
        try:
            run(book, watch, args.command == "audit")
        finally:
            book.budget.release(token)


if __name__ == "__main__":
    main()
