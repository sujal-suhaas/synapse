"""Fit only reviewed HLTV matches. No generated fallback or test switch."""

import os
import subprocess
import tempfile
from pathlib import Path
from time import perf_counter

from synapse.agents.team.receipts import FILES, OUTPUTS, access
from synapse.agents.team.recorded import evaluate, examples, forecast, np, train
from synapse.core.jobs.domain import uid
from synapse.core.resources import Request
from synapse.datasets.artifacts import checksum, encode, inventory, verify_inventory
from synapse.evaluation.cohort import Pilot
from synapse.monitoring.qualification import Device
from synapse.monitoring.telemetry import Telemetry, guard
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory, gate, write_new
from synapse.storage.policy import read

ROOT = Path(__file__).resolve().parents[2]


def load(pilot, group):
    if group not in pilot.partition("train") + pilot.partition("validation"):
        raise ValueError("reserved group")
    pilot.check()
    source = next(g for g in pilot.basis["inputs"] if g["group"] == group)
    demo = directory(ROOT, "demos", "inbox", create=False) / (
        "synapse-" + source["sha256"] + ".dem"
    )
    if checksum(demo) != source["sha256"]:
        raise ValueError("source integrity")
    folder = directory(pilot.base, group, create=False)
    receipt = pilot.read(folder / "receipt.json", pilot.manifest["groups"][group])
    path = folder / "replay.parquet"
    digest = receipt["files"]["replay.parquet"]["sha256"]
    if checksum(path) != digest:
        raise ValueError("replay integrity")
    exe = (
        directory(ROOT, ".runtime", "install", "parsers", "demoparser2", "Scripts", create=False)
        / "python.exe"
    )
    with tempfile.TemporaryDirectory(dir=directory(ROOT, "checkpoints")) as tmp:
        subprocess.run(
            [exe, "-I", "-B", ROOT / "scripts/datasets/team_rows.py", path],
            cwd=tmp,
            timeout=90,
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if checksum(path) != digest:
            raise ValueError("replay changed")
        pilot.check()
        return examples(np.load(Path(tmp) / "rows.npy", allow_pickle=False))


def clip(r, models):
    """Longest continuous, fully labelled 2v2 in the first training match, at most 12 s."""
    i = np.flatnonzero(r.pairs)
    a = r.meta
    i = i[np.lexsort((a[i, 2], a[i, 3], a[i, 4], a[i, 1]))]
    best = []
    run = []
    for t in np.split(i, np.flatnonzero(np.diff(a[i, 4])) + 1):
        if len(t) != 4:
            run = []
            continue
        if run and (
            a[t[0], 4] - a[run[-1][0], 4] != 8 or not np.array_equal(a[t, 0], a[run[-1], 0])
        ):
            run = []
        run.append(t)
        if len(run) > len(best):
            best = run.copy()
        if len(best) == 96:
            break
    if len(best) < 2:
        return []
    y = forecast(models, r)["team"]
    return [
        [
            dict(
                x=float(a[j, 5]),
                y=float(a[j, 6]),
                dx=float(y[j, 0]),
                dy=float(y[j, 1]),
                tx=float(r.target[j, 0]),
                ty=float(r.target[j, 1]),
            )
            for j in t
        ]
        for t in best
    ]


def run(book, sensor):
    start = perf_counter()
    samples = []

    def check():
        elapsed = perf_counter() - start
        if elapsed > 240:
            raise TimeoutError("study deadline")
        sample = sensor.sample(elapsed)
        guard(sample, book.profile, gpu=False, stop_c=78)
        samples.append(sample.rss_bytes)

    check()
    pins = inventory(ROOT, FILES)
    key = access(book)
    pilot = Pilot(book)
    folder = directory(ROOT, "checkpoints", "recorded-teams", uid())
    write_new(
        folder / "manifest.json",
        encode(dict(files=pins, permission=key, binding=pilot.binding(), numpy=np.__version__)),
    )
    training = []
    for group in pilot.partition("train"):
        training.append(load(pilot, group))
        check()
    folds = []
    for j, r in enumerate(training):
        other = train(training[:j] + training[j + 1 :])
        folds.append(evaluate(r, forecast(other, r), slice(None)))
        check()
    models = dict(all=train(training), specialist=train(training, pairs_only=True))
    write_new(folder / "weights.json", encode(models))
    saved = read(folder / "weights.json")
    frames = clip(training[0], saved["specialist"])
    support = sum(len(r.meta) for r in training)
    train_pairs = sum(int(r.pairs.sum()) for r in training)
    del training
    check()
    (validation,) = pilot.partition("validation")
    v = load(pilot, validation)
    check()
    before = perf_counter()
    pred = forecast(saved["all"], v)
    specialist = forecast(saved["specialist"], v)
    seconds = perf_counter() - before
    report = dict(
        train_windows=support,
        train_pairs=train_pairs,
        candidates=v.candidates,
        folds=folds,
        overall=evaluate(v, pred, slice(None)),
        pairs=evaluate(v, pred, v.pairs),
        specialist=evaluate(v, specialist, v.pairs),
        sides=[evaluate(v, pred, v.meta[:, 3] == side) for side in (2, 3)],
        frames=frames,
    )
    check()
    pilot.check()
    if key != access(book):
        raise ValueError("permissions changed")
    verify_inventory(ROOT, FILES, pins)
    report.update(peak_bytes=max(samples), forecast_seconds=seconds, seconds=perf_counter() - start)
    write_new(folder / "report.json", encode(report))
    write_new(folder / "complete.json", encode(inventory(folder, OUTPUTS)))
    print({k: v for k, v in report.items() if k not in ("frames", "sides", "folds")})
    print("Train fold deltas", [r["round_delta"] for r in folds], "clip frames", len(frames))


if __name__ == "__main__":
    if os.environ.get("OPENBLAS_NUM_THREADS") != "1":
        raise ValueError("set OPENBLAS_NUM_THREADS=1")
    book = Catalog(ROOT)
    with gate(ROOT, "worker"), Telemetry(ROOT, None, Device("cpu")) as sensor:
        token, _ = book.budget.reserve(
            Request("checkpoints", 2000000, 36000000, 4000000), exclusive=True
        )
        try:
            run(book, sensor)
        finally:
            book.budget.release(token)
