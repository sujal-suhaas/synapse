"""Paired replay-to-forecast benchmark on verified evaluation rows only."""

from collections.abc import Callable
from hashlib import sha256
from pathlib import Path
from time import perf_counter_ns
from typing import Any

from synapse.agents.team.recorded import Matrix, Model, Rows, np
from synapse.evaluation.inference import BATCHES, MODELS, RATES, SPEEDUP, TAIL
from synapse.evaluation.inference.benchmark import Linear, difference, measure, verify
from synapse.evaluation.transfer.paired import paired

CONFIG = "configs/evaluation/replication.json"
REPETITIONS = 6
PROTOCOL = dict(
    profile="mirage-replication-1",
    matches=5,
    repetitions=REPETITIONS,
    processes=2,
    minimum_pipeline_speedup=SPEEDUP,
    maximum_pipeline_p95_ratio=TAIL,
    deadline_seconds=240,
)
type Record = dict[str, Any]


def digest(array: Matrix, dtype: str) -> str:
    return sha256(array.astype(dtype, copy=False).tobytes()).hexdigest()


def features(data: Rows, name: str) -> Matrix:
    x = data.own if name == "shared" else np.column_stack([data.own, data.context])
    return np.ascontiguousarray(x, dtype=np.float64)


def pipeline(path: Path, models: Model, fold: bool) -> tuple[Matrix, list[Matrix]]:
    normal, slow, _ = paired(np.load(path, allow_pickle=False))
    outputs = []
    for name in MODELS:
        linear = Linear.prepare(models[name], len(models[name]["mean"]))
        apply = linear.fold() if fold else linear.reference
        for data in (normal, slow):
            outputs.append(apply(features(data, name)))
    return normal.meta, outputs


def timing(trace: list[list[int]], count: int) -> Record:
    if len(trace) != 2 or any(
        len(t) != count or any(type(n) is not int or n <= 0 for n in t) for t in trace
    ):
        raise ValueError("invalid time series")
    med, tail = np.quantile(trace, [0.5, 0.95], axis=1)
    speedup = float(med[0] / med[1])
    ratio = float(tail[1] / tail[0])
    return dict(
        ns=trace,
        median_ns=med.tolist(),
        p95_ns=tail.tolist(),
        speedup=speedup,
        p95_ratio=ratio,
        passed=speedup >= SPEEDUP and ratio <= TAIL,
    )


def compare(path: Path, models: Model, saved: Record, check: Callable[[], None]) -> Record:
    from synapse.evaluation.inference import REPEATS

    check()
    normal, slow, total = paired(np.load(path, allow_pickle=False))
    if (
        digest(normal.meta[:, [0, 1, 2, 4]], "<i8") != saved["anchors"]
        or len(normal.meta) != saved["windows"]
        or total != saved["eligible"]
    ):
        raise ValueError("anchor mismatch")
    targets = []
    calls = []
    errors = []
    for name in MODELS:
        for hz, data in zip(RATES, (normal, slow), strict=True):
            check()
            record = saved[f"hz{hz}"]
            x = features(data, name)
            linear = Linear.prepare(models[name], x.shape[1])
            folded = linear.fold()
            errors.append(
                verify(
                    x,
                    models[name],
                    linear,
                    folded,
                    data.target,
                    record["scores"][name]["overall"]["mean"],
                )
            )
            prediction = linear.reference(x)
            if digest(prediction, "<f8") != record["predictions"][name]:
                raise ValueError("recorded forecast changed")
            targets.append(prediction)
            for batch in BATCHES:
                metrics, trace = measure(x, linear, folded, batch)
                errors.append(metrics["max_error"])
                calls.append(dict(model=name, hz=hz, batch=batch, **timing(trace, REPEATS)))
    times: list[list[int]] = [[], []]
    # The first pair warms both paths. Alternate order on the six measured pairs.
    for pair in range(-1, REPETITIONS):
        for index in (pair % 2, 1 - pair % 2):
            check()
            start = perf_counter_ns()
            meta, predictions = pipeline(path, models, bool(index))
            elapsed = perf_counter_ns() - start
            if pair >= 0:
                times[index].append(elapsed)
            if not np.array_equal(meta, normal.meta):
                raise ValueError("changed input order")
            for actual, expected in zip(predictions, targets, strict=True):
                errors.append(difference(actual, expected))
            del meta, predictions
    full = timing(times, REPETITIONS)
    return dict(
        windows=len(normal.meta),
        max_error=max(errors),
        calls=calls,
        pipeline=full,
        passed=full["passed"] and all(c["passed"] for c in calls),
    )
