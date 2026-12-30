"""A fixed CPU comparison. Each run gets its own private, non-overwriting directory."""

import platform
import subprocess
from hashlib import sha256
from pathlib import Path
from time import perf_counter
from typing import Any

from synapse.core.jobs.domain import stamp, uid
from synapse.core.resources import Request
from synapse.datasets.artifacts import encode, inventory, verify_inventory
from synapse.monitoring.qualification import Device
from synapse.monitoring.telemetry import Telemetry, guard
from synapse.reinforcement.ppo.learner import BATCH, EPOCHS, STEPS, UPDATES, Learner, T
from synapse.reinforcement.rewards import Weights
from synapse.reinforcement.transfer import SCHEMA, demonstrations, paired
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory, gate, write_new

ROOT = Path(__file__).resolve().parents[2]
SEEDS = (17, 29, 43)


def git(*args: str) -> str:
    return subprocess.check_output(["rtk", "proxy", "git", *args], cwd=ROOT).decode().strip()


def run(book: Catalog, sensor: Telemetry, folder: Path) -> None:
    start = perf_counter()
    peak = 0
    last = -1.0

    def check() -> None:
        nonlocal peak, last
        elapsed = perf_counter() - start
        if elapsed - last >= 0.4:
            last = elapsed
            reading = sensor.sample(elapsed)
            guard(reading, book.profile, gpu=False, stop_c=80)
            peak = max(peak, reading.rss_bytes or 0)
            if elapsed > 900:
                raise TimeoutError("CPU window exceeded")

    check()
    files = tuple(
        f.relative_to(ROOT).as_posix()
        for sub in ("simulation", "reinforcement")
        for f in sorted((ROOT / "src/synapse" / sub).rglob("*.py"))
    ) + (
        "configs/reinforcement/relay.json",
        "configs/simulation/layouts.json",
        "scripts/bench/policy.py",
        "uv.lock",
    )
    hashes = inventory(ROOT, files)
    weights = {k: Weights.read(ROOT, k) for k in ("full", "outcome", "no_damage")}
    arms = [(arm, seed, "full") for seed in SEEDS for arm in ("A", "B", "C")] + [
        ("A", 17, k) for k in ("outcome", "no_damage")
    ]
    manifest = dict(
        version=1,
        study=folder.name,
        start=stamp(),
        commit=git("rev-parse", "HEAD"),
        dirty=bool(git("status", "--porcelain", "--", *files)),
        files=hashes,
        arms=arms,
        schema=SCHEMA,
        device="cpu",
        threads=1,
        deterministic=True,
        python=platform.python_version(),
        torch=str(T.__version__),
        platform=platform.platform(),
        settings=dict(
            batch=BATCH,
            epochs=EPOCHS,
            steps=STEPS,
            updates=UPDATES,
            clone_epochs=20,
            clone_lr=0.003,
            lr=0.0003,
            weights={k: w.values for k, w in weights.items()},
        ),
        selection="last, C17 for progression",
        train="5000*seed+cursor",
        demo=[400000, 400031],
        evaluation=[500000, 500031],
    )
    write_new(folder / "manifest.json", encode(manifest))
    if manifest["dirty"]:
        raise ValueError("commit study inputs first")
    demo = demonstrations(check)
    demo_hash = sha256(encode(demo)).hexdigest()
    for index, (arm, seed, profile) in enumerate(arms):
        t = perf_counter()
        key = f"{arm}-{seed}-{profile}"
        output = directory(folder, key)
        binding = sha256(encode([manifest, key, demo_hash])).hexdigest()

        def fresh(s: int = seed, w: Weights = weights[profile], b: str = binding) -> Learner:
            return Learner(s, w, b)

        model = fresh()
        model.save(output / "initial.pt")
        cloned = arm in ("B", "C")
        before = perf_counter()
        nll = model.clone(demo, check) if cloned else None
        result: dict[str, Any] = dict(
            key=key,
            binding=binding,
            demo_digest=demo_hash if cloned else None,
            examples=len(demo.actions) if cloned else 0,
            clone_seconds=perf_counter() - before if cloned else 0,
            nll=nll,
            updates=[],
        )
        for step in range(1 if arm == "B" else UPDATES + 1):
            check()
            record = model.train(check) if step else {}
            path = output / f"step-{step}.pt"
            digest = model.save(path)
            model = fresh()
            model.restore(path, digest, step)
            if step:
                result["updates"].append(record)
            write_new(output / f"step-{step}.json", encode(dict(digest=digest, metrics=record)))
        result.update(
            snapshot=digest,
            interactions=model.update * STEPS,
            score=paired(model.choose, check),
            elapsed=perf_counter() - t,
        )
        verify_inventory(ROOT, files, hashes)
        write_new(folder / f"result-{index}.json", encode(result))
        print(
            key,
            "captures",
            sum(result["score"]["wins"]),
            "of 32, deaths",
            result["score"]["deaths"],
            "seconds",
            round(result["elapsed"], 2),
            flush=True,
        )
    write_new(
        folder / "complete.json",
        encode(
            dict(
                peak=peak,
                elapsed=perf_counter() - start,
                results=inventory(folder, tuple(f"result-{i}.json" for i in range(len(arms)))),
            )
        ),
    )
    print("completed", round(perf_counter() - start, 2), "seconds, peak RSS bytes", peak)


def main() -> None:
    T.set_num_threads(1)
    T.use_deterministic_algorithms(True)
    book = Catalog(ROOT)
    with gate(ROOT, "worker"), Telemetry(ROOT, None, Device("cpu")) as sensor:
        token, _ = book.budget.reserve(
            Request("simulation", 40_000_000, 2_000_000, 8_000_000), exclusive=True
        )
        try:
            run(book, sensor, directory(ROOT, "storage", "simulation", "policy", uid()))
        finally:
            book.budget.release(token)


if __name__ == "__main__":
    main()
