"""Run or verify the bounded CPU league. No model or raw record leaves this checkout."""

import argparse
import platform
from collections import Counter
from pathlib import Path
from random import Random
from time import perf_counter

from synapse.core.jobs.domain import stamp, uid
from synapse.core.resources import Request
from synapse.datasets.artifacts import inventory
from synapse.monitoring.qualification import Device
from synapse.monitoring.telemetry import Telemetry, guard
from synapse.reinforcement.curriculum.trials import play as trial
from synapse.selfplay.duel import control
from synapse.selfplay.league import play, report, schedule
from synapse.selfplay.population import CONTRACT, PANEL, WEIGHTS, digest, training
from synapse.selfplay.records import decide, history, load_matches, publish, read, validate_files
from synapse.selfplay.training import BLOCK, ROUNDS, Round
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory, gate

ROOT = Path(__file__).resolve().parents[2]


def run(book, sensor, args):
    start = perf_counter()
    last = -1
    peak = 0

    def check():
        nonlocal peak, last
        elapsed = perf_counter() - start
        if elapsed - last > 0.4:
            last = elapsed
            sample = sensor.sample(elapsed)
            guard(sample, book.profile, gpu=False, stop_c=80)
            peak = max(peak, sample.rss_bytes)
        if elapsed > 600:
            raise TimeoutError("league deadline")

    check()
    base = directory(ROOT, "storage", "simulation", "league")
    previous = sorted(base.glob("*/manifest.json"), key=lambda f: f.stat().st_mtime_ns)
    if args.mode == "new":
        if len(previous) >= 8:
            raise ValueError("eight pinned studies, review capacity")
        folder = directory(base, uid())
    else:
        if not previous:
            raise ValueError("no local league")
        folder = directory(base, previous[-1].parent.name, create=False)
    files = tuple(
        str(p.relative_to(ROOT).as_posix())
        for sub in ("selfplay", "simulation", "reinforcement")
        for p in sorted((ROOT / "src/synapse" / sub).rglob("*.py"))
    ) + ("scripts/bench/league.py", "uv.lock")
    locked = inventory(ROOT, files)
    manifest = folder / "manifest.json"
    frozen = dict(
        contract=CONTRACT,
        budget=ROUNDS,
        weights=WEIGHTS,
        train_seeds=[1, 2, 3],
        panel=[p.spec() for p in PANEL],
        games=schedule(),
        retention=[800000, 800100],
        files=locked,
        python=platform.python_version(),
        started=stamp() if args.mode == "new" else read(manifest)["started"],
    )
    publish(manifest, frozen)
    if args.mode == "rollback":
        print(decide(folder, args.expected, rollback=True))
        return
    verify = args.mode == "verify"
    if verify:
        saved = validate_files(folder)
        history(folder, digest(saved))
    roster = ()
    summary = []
    previous_table = {}
    for generation in range(3):
        pool = training(roster)
        learner = Round(generation, pool, previous_table)
        for boundary in range(BLOCK, ROUNDS + 1, BLOCK):
            path = folder / f"round-{generation}-{boundary}.json"
            if args.mode == "resume" and path.exists():
                state = read(path)
                if state["generation"] != generation or state["cursor"] != boundary:
                    raise ValueError("cursor mismatch")
            else:
                while len(learner.draws) < boundary:
                    check()
                    learner.episode()
                state = learner.snapshot()
                if verify and not path.exists():
                    raise ValueError("missing snapshot")
                publish(path, state)
            learner = Round.restore(pool, read(path), digest(state))
        snap = learner.freeze("older" if generation == 0 else "recent")
        previous_table = {k: list(v) for k, v in learner.q.items()}
        artifact = dict(
            policy=snap.spec(),
            checkpoint=digest(learner.snapshot()),
            study=digest(frozen),
            parents=[digest(m.spec()) for m in roster],
            seed=generation + 1,
        )
        publish(folder / f"G{generation}.json", artifact)
        roster = (*roster, snap)
        counts = Counter(row["bucket"] for row in learner.draws)
        totals = Counter()
        for row in learner.draws:
            totals[row["bucket"]] += row["steps"]
        summary.append(dict(draws=dict(counts), steps=dict(totals), mass=pool.mass()))
        print("G", generation, summary[-1], flush=True)
    policies = {p.name: p for p in (*roster[1:], *PANEL)}
    games = []
    for left, right, seed in schedule():
        check()
        games.append(play(policies[left], policies[right], seed))
    publish(folder / "games.json", dict(games=games))
    if games != load_matches(folder):
        raise ValueError("receipt mismatch")
    retention = {}
    for name in ("G1", "G2"):
        rng = Random(11)

        def actor(o, policy=policies[name], rng=rng):
            return control(o, policy.choose(o, rng))

        counts = []
        for first in frozen["retention"]:
            wins = 0
            for seed in range(first, first + 50):
                check()
                wins += trial(1, seed, actor).success
            counts.append(wins)
        retention[name] = counts
    check()
    result = report(games, retention, check)
    check()
    result.update(
        training=summary,
        pins={
            name: digest(read(folder / f"{name}.json"))
            for name in ("G0", "G1", "G2", "manifest", "games")
        },
    )
    if inventory(ROOT, files) != locked:
        raise ValueError("workload changed")
    publish(folder / "report.json", result)
    binding = digest(validate_files(folder))
    if not verify:
        decide(folder, binding, resume=args.mode == "resume")
    print("Decisions", history(folder, binding), result["reasons"], retention)
    print("Stats", result["stats"], "cycles", result["cycles"])
    print("Elapsed", round(perf_counter() - start, 3), "peak RSS bytes", peak)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("new", "resume", "verify", "rollback"))
    parser.add_argument("--expected", help="expected current report digest for explicit rollback")
    args = parser.parse_args()
    book = Catalog(ROOT)
    with gate(ROOT, "worker"), Telemetry(ROOT, None, Device("cpu")) as sensor:
        token, _ = book.budget.reserve(
            Request("simulation", 25_000_000, 5_000_000, 10_000_000), exclusive=True
        )
        try:
            run(book, sensor, args)
        finally:
            book.budget.release(token)


if __name__ == "__main__":
    main()
