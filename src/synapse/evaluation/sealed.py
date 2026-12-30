"""Freeze validation choices, then all predictions, then spend one test authorization."""

from __future__ import annotations

import io
from pathlib import Path
from typing import Any

from synapse.datasets.artifacts import checksum, encode
from synapse.imitation.trainer import Batches, Watch, fresh, inference
from synapse.models.movement import COUNTS
from synapse.storage.checkpoints import Journal
from synapse.storage.files import directory, write_new

from .cohort import Match, np
from .controls import NAMES, predict, score


def selection(log: Journal) -> dict[str, Any]:
    seeds = log.record("experiment")["binding"]["config"]["seeds"]
    validation = log.record("controls")["validation"]
    choices: dict[str, tuple[float, ...]] = {}
    versions = {}
    for control in NAMES:
        obj = validation[control]
        choices[control] = (obj["metrics"]["mean"], obj["cost"]["seconds"])
    for name in COUNTS:
        log.record(f"{name}-{seeds[0]}-verified")
        values = []
        for seed in seeds:
            tag = f"{name}-{seed}"
            result = log.record(tag + "-result")
            if (
                result["metrics"]["count"] != validation[NAMES[0]]["metrics"]["count"]
                or result["tag"] != tag
                or log.pointer(tag + f"-epoch-{result['best_epoch']}") != result["best"]
            ):
                raise ValueError("inconsistent best checkpoint or support")
            versions[tag] = result["best"]
            values.append((result["metrics"]["mean"], result["cost"]["seconds"]))
        choices[name] = tuple(float(x) for x in np.mean(values, axis=0))
    return {
        "validation": choices,
        "control": min(NAMES, key=choices.__getitem__),
        "network": min(COUNTS, key=choices.__getitem__),
        "versions": versions,
        "script": checksum(Path(__file__)),
        "seeds": seeds,
        "weights": log.pointer("coefficients"),
        "experiment": log.pointer("experiment"),
    }


def freeze(log: Journal, watch: Watch) -> None:
    record = selection(log)
    if log.pointer("selection"):
        if log.get("selection") != encode(record):
            raise ValueError("selection changed")
    else:
        log.save("selection", encode(record))
    if log.pointer("predictions"):
        raise ValueError("already predicted")
    (data,) = watch.pilot.load("test")
    batches = Batches([data], watch.device.target)
    times = {}
    values = {}
    with np.load(io.BytesIO(log.get("coefficients")), allow_pickle=False) as f:
        weights = f["weights"]
    for name in NAMES:
        watch.check(force=True)
        values[name], times[name] = predict(data, weights, name)
    for architecture in COUNTS:
        for seed in record["seeds"]:
            engine, tag, binding = fresh(log, watch, architecture, seed)
            engine.restore(log.get(tag + "-latest", prior=record["versions"][tag]), binding)
            values[tag], times[tag] = inference(engine, batches, watch)
            print("Frozen inference", tag, flush=True)
    if any(y.shape != (len(data.keys), 2) or not np.isfinite(y).all() for y in values.values()):
        raise ValueError("incomplete predictions")
    watch.check(force=True)
    stream = io.BytesIO()
    np.savez(stream, keys=data.keys, **values)
    log.save(
        "predictions",
        stream.getvalue(),
        meta={"cost": times, "selection": log.pointer("selection")},
    )


def slices(data: Match) -> dict[str, Any]:
    i = data.indices
    speeds = data.raw[i, 7]
    cosine = (data.raw[i, 8:10] * data.raw[i - 4, 8:10]).sum(axis=1)
    moving = speeds > 1
    turning = moving & (data.raw[i - 4, 7] > 1) & (cosine <= np.cos(np.pi / 4))
    x, y = data.raw[i, 2:4].T
    known = (data.raw[i, -2:] == 1).all(axis=1)
    t = data.keys[:, 1] // 15625
    r = np.searchsorted(data.rounds[:, 0], t, side="right") - 1
    if (r < 0).any() or (t >= data.rounds[r, 1]).any():
        raise ValueError("round timing")
    early = (t - data.rounds[r, 0]) < 30 * 64
    return {
        "stationary": ~moving,
        "turning": turning,
        "moving": moving & ~turning,
        "NE": (x >= 0) & (y >= 0),
        "SW": (x < 0) & (y < 0),
        "SE": (x >= 0) & (y < 0),
        "NW": (x < 0) & (y >= 0),
        "early": early,
        "late": ~early,
        "known": known,
        "unknown": ~known,
    }


def example(data: Match, outputs: dict[str, Any], j: int) -> dict[str, Any]:
    i = data.indices[j]
    point = data.raw[i, 2:4]
    actual = data.raw[i + 8, 2:4]
    if data.raw[i + 8, 1] - data.raw[i, 1] != 500000 or not np.array_equal(
        actual - point, data.truth[j]
    ):
        raise ValueError("endpoint audit")
    return {
        "origin": point.tolist(),
        "actual": actual.tolist(),
        "predicted": {name: (point + pred[j]).tolist() for name, pred in outputs.items()},
    }


def evaluate(log: Journal, watch: Watch) -> None:
    record = selection(log)
    if log.get("selection") != encode(record) or log.pointer("report"):
        raise ValueError("frozen choices required or already evaluated")
    (data,) = watch.pilot.load("test")
    count = len(data.keys)
    with np.load(io.BytesIO(log.get("predictions")), allow_pickle=False) as bundle:
        if not np.array_equal(bundle["keys"], data.keys):
            raise ValueError("support changed")
        outputs = {name: bundle[name] for name in (*NAMES, *record["versions"])}
    if any(y.shape != (count, 2) or not np.isfinite(y).all() for y in outputs.values()):
        raise ValueError("invalid output")
    pin = encode({"selection": log.pointer("selection"), "predictions": log.pointer("predictions")})
    watch.check(force=True)
    # Create exclusively, outside any individual run. No routine command can clear this latch.
    seals = directory(watch.pilot.book.root, "checkpoints", "sealed")
    write_new(seals / (watch.pilot.basis["split"] + ".json"), pin)
    log.save("opened", pin)
    keep = watch.pilot.join_test(data)
    masks = slices(data)
    metrics = {}
    by_slice = {}
    for name in outputs:
        watch.check(force=True)
        outputs[name] = outputs[name][keep]
        y = outputs[name]
        metrics[name] = score(data, data.keys, y, audit=True)
        errors = np.linalg.norm(y - data.truth, axis=1)
        by_slice[name] = {
            k: {"n": int(mask.sum()), "mean": float(errors[mask].mean()) if mask.any() else None}
            for k, mask in masks.items()
        }
        print(name, metrics[name], flush=True)
    best = record["network"]
    control = record["control"]
    family = {
        name: float(np.mean([metrics[f"{name}-{s}"]["mean"] for s in record["seeds"]]))
        for name in COUNTS
    }
    primary = metrics[control]["mean"] - family[best]
    first = f"{best}-{record['seeds'][0]}"
    worst = int(np.argmax(np.linalg.norm(outputs[first] - data.truth, axis=1)))
    report = {
        "control": control,
        "network": best,
        "delta": primary,
        "family_means": family,
        "metrics": metrics,
        "slices": by_slice,
        "anchors": count,
        "eligible": len(data.keys),
        "examples": [example(data, outputs, j) for j in (0, worst)],
    }
    watch.check(force=True)
    log.save("report", encode(report))
    print("Paired improvement", primary, "world units", flush=True)
