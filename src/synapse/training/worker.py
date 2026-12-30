"""One isolated supervised CPU attempt. Never read a test group."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from time import monotonic, sleep
from typing import Any

from synapse.core.jobs.domain import Fault, Object, identifier
from synapse.core.resources import Refused, Request
from synapse.evaluation.cohort import Match, Pilot, np
from synapse.features.motion import CHANNELS
from synapse.imitation.engine import Engine
from synapse.models.movement import torch
from synapse.monitoring.qualification import Device
from synapse.monitoring.telemetry import Halt, Telemetry, guard
from synapse.storage.catalog import Catalog
from synapse.storage.files import gate
from synapse.training.store import SPACE, authorize, fetch, ps, put, read, save, transaction


def generated(seed: int, n: int) -> tuple[Any, Any]:
    rng = np.random.default_rng(seed)
    v = rng.normal(size=(n, 1, 2)) * 8
    x = np.zeros((n, 40, 16), dtype=np.float32)
    x[:, :, 3:5] = v + np.cumsum(rng.normal(size=(n, 40, 2)), axis=1)
    x[:, :, :2] = np.cumsum(x[:, :, 3:5] / 16, axis=1)
    x[:, :, 5] = np.linalg.norm(x[:, :, 3:5], axis=2)
    x[:, :, 6:8] = x[:, :, 3:5] / np.maximum(x[:, :, 5:6], 1e-6)
    x[:, :, 8] = 1
    x[:, :, 9:11] = x[:, :, 6:8][:, :, ::-1]
    x[:, :, 13:] = 1
    return x[:, :32], x[:, 39, :2] - x[:, 31, :2]


def inputs(book: Catalog, run: Object) -> tuple[Any, ...]:
    examples = []
    if run["draft"]["source"] == "generated":
        x, y = generated(71, 2048)
        val, targets = generated(121, 256)
        for i in range(24):
            examples.append(
                {
                    "history": val[i].tolist(),
                    "future": (targets[i] + val[i, -1, :2]).tolist() if i != 23 else None,
                }
            )
        contexts = val[:24]
    else:
        pilot = Pilot(book)

        def sample(m: Match, n: int) -> tuple[Any, Any]:
            if len(m.keys) < n:
                raise ValueError("small split")
            ix = np.linspace(0, len(m.keys) - 1, n, dtype=int)
            return m.frames[m.indices[ix, None] + np.arange(-31, 1)], m.truth[ix]

        groups = [sample(g, 1024) for g in pilot.load("train")]
        x = np.concatenate([t[0] for t in groups])
        y = np.concatenate([t[1] for t in groups])
        (m,) = pilot.load("validation")
        val, targets = sample(m, 1024)
        # Teaching selection uses past support alone, never the label table.
        candidates = np.flatnonzero(m.raw[31:, 0] == m.raw[:-31, 0]) + 31
        anchors = candidates[np.linspace(0, len(candidates) - 1, 24, dtype=int)]
        contexts = m.frames[anchors[:, None] + np.arange(-31, 1)]
        for j in anchors:
            present = j + 8 < len(m.raw) and m.raw[j + 8, 0] == m.raw[j, 0]
            examples.append(
                {
                    "history": m.raw[j - 31 : j + 1, 2:].tolist(),
                    "future": m.raw[j + 8, 2:4].tolist() if present else None,
                }
            )
    authorize(book, run)
    tensors = [torch.tensor(v, dtype=torch.float32) for v in (x, y, val, targets, contexts)]
    return (*tensors, examples)


def inspect(engine: Engine, x: Any, sample: bool) -> list[Object]:
    layers = []
    hooks = []

    def record(module: Any, args: Any, answer: Any) -> None:
        y = answer[0] if isinstance(answer, tuple) else answer

        def shape(t: Any) -> list[Any]:
            return ["B", *list(t.shape[1:])]

        item: Object = {
            "kind": type(module).__name__,
            "input": shape(args[0]),
            "output": shape(y),
            "count": sum(p.numel() for p in module.parameters()),
            "sample": None,
        }
        if sample:
            z = y.flatten()[:4096]
            item["sample"] = {
                "count": len(z),
                "mean": z.mean().item(),
                "min": z.min().item(),
                "max": z.max().item(),
            }
        layers.append(item)

    try:
        for layer in engine.model.modules():
            if not list(layer.children()):
                hooks.append(layer.register_forward_hook(record))
        engine.predict(x[:8])
    finally:
        for hook in hooks:
            hook.remove()
    return layers


def work(book: Catalog, rid: str, attempt: str) -> None:
    def current(db: Any) -> Object:
        r = fetch(db, rid)
        if r["_attempt"] != attempt or r["state"] not in (
            "Preparing",
            "Running",
            "Pausing",
            "Stopping",
            "Saving",
            "Evaluating",
        ):
            raise ValueError("stale worker")
        return r

    with transaction(book) as db:
        run = current(db)
        run["_pid"] = ps.Process().pid
        save(db, run)
    authorize(book, run)
    cfg = run["draft"]
    engine = Engine(cfg["model"], cfg["seed"], {**cfg, "clip": 1.0, "patience": 5}, "cpu")
    binding = run["review"]["token"]
    evaluation = run["state"] == "Evaluating"
    version = run["best"] if evaluation and run["best"] else run["latest"]
    if version:
        engine.restore(read(book, version), binding)
    progress = engine.progress
    start = monotonic()
    prior_time = run["seconds"]
    with Telemetry(book.root, torch, Device("cpu")) as sensors:

        def check() -> int:
            reading = sensors.sample(monotonic() - start)
            guard(reading, book.profile, gpu=False, stop_c=80)
            if monotonic() - start > 900:
                raise Halt("duration_limit")
            authorize(book, run)
            return int(reading.rss_bytes or 0)

        check()
        x, y, val, truth, contexts, examples = inputs(book, run)
        batch = cfg["batch"]
        began = monotonic()
        layers = inspect(engine, val, cfg["sample"])
        overhead = (monotonic() - began) * 1000
        if sum(layer["count"] for layer in layers) != run["review"]["parameters"]:
            raise ValueError("graph mismatch")

        def validate() -> Object:
            output = torch.cat([engine.predict(part) for part in val.split(128)])
            err = output - truth
            return {
                "step": progress.step,
                "count": len(val),
                "mse": err.square().mean().item(),
                "distance": err.norm(dim=1).mean().item(),
            }

        if evaluation:
            score = validate()
            check()
            with transaction(book) as db:
                run = current(db)
                run.update(evaluation={**score, "version": version["id"]}, state=run["_prior"])
                save(db, run, "evaluated")
            return
        rss = check()
        with transaction(book) as db:
            run = current(db)
            if run["state"] == "Stopping":
                run["state"] = "Stopped"
                save(db, run, "stopped")
                return
            run.update(
                state="Running",
                layers=run["layers"] if run["best"] else layers,
                channels=list(CHANNELS),
                rss=rss,
                inspectionMs=overhead,
                step=progress.step,
                cursor=progress.cursor,
                epoch=progress.epoch,
                curve=[v for v in run["curve"] if v["step"] <= progress.step],
            )
            save(db, run, "running")
        order = engine.order(len(x))
        last = monotonic()
        loss = norm = None
        while True:
            with transaction(book) as db:
                run = current(db)
            action = run["state"]
            if action == "Running":
                idx = order[progress.cursor : progress.cursor + batch]
                loss = engine.update(x[idx], y[idx])
                norm = math.sqrt(
                    sum(p.grad.square().sum().item() for p in engine.model.parameters())
                )
                # Bound CPU dispatch and allow controls to intervene even on tiny profiles.
                sleep(0.035)
            boundary = progress.cursor == len(x)
            if not boundary and action == "Running" and monotonic() - last < 0.35:
                continue
            rss = check()
            improved = False
            point = None
            if boundary:
                point = {**validate(), "training": progress.squared / len(x)}
                improved = progress.validate(point["distance"])
                order = engine.order(len(x))
            done = progress.done(engine.config)
            snapshot = teaching = None
            if boundary or action != "Running":
                snapshot = put(book, engine.snapshot(binding))
                if improved:
                    outputs = engine.predict(contexts).tolist()
                    for example, delta in zip(examples, outputs, strict=True):
                        px, py, vx, vy = [example["history"][-1][i] for i in (0, 1, 3, 4)]
                        example["tips"] = {
                            "model": [px + delta[0], py + delta[1]],
                            "velocity": [px + vx / 2, py + vy / 2],
                            "stationary": [px, py],
                        }
                    teaching = put(book, json.dumps(examples, allow_nan=False).encode())
                    layers = inspect(engine, val, cfg["sample"])
            authorize(book, run)
            with transaction(book) as db:
                run = current(db)
                elapsed = monotonic() - start
                run.update(
                    step=progress.step,
                    cursor=progress.cursor,
                    loss=loss,
                    norm=norm,
                    epoch=progress.epoch,
                    rss=max(rss, run["rss"]),
                    seconds=prior_time + elapsed,
                    rate=(progress.epoch * len(x) + progress.cursor) / (prior_time + elapsed),
                )
                if point:
                    run["curve"].append(point)
                if snapshot:
                    run["latest"] = snapshot
                    run["savedStep"] = progress.step
                    run["saves"] += 1
                if improved:
                    run.update(
                        best=snapshot, bestEpoch=progress.epoch, layers=layers, _examples=teaching
                    )
                event = ""
                if done:
                    run["state"] = "Completed"
                    event = "completed"
                elif action != "Running" and run["state"] == action:
                    run["state"] = {
                        "Saving": "Running",
                        "Pausing": "Paused",
                        "Stopping": "Stopped",
                    }[action]
                    event = run["state"] if action != "Saving" else "saved"
                save(db, run, event)
                if run["state"] in ("Completed", "Paused", "Stopped"):
                    return
            last = monotonic()


def main() -> None:
    folder, rid, attempt = sys.argv[1:]
    book = Catalog(Path(folder))
    identifier(rid)
    identifier(attempt)
    try:
        with gate(book.root, "worker"):
            with transaction(book) as db, book.budget.writer() as ledger:
                run = fetch(db, rid)
                if run["_attempt"] != attempt or run["state"] not in (
                    "Preparing",
                    "Evaluating",
                    "Stopping",
                ):
                    return
                token, _ = book.budget.reserve_in(
                    ledger, Request("checkpoints", SPACE), exclusive=True
                )
                run["_reservation"] = token
                run["_pid"] = ps.Process().pid
                save(db, run)
            try:
                work(book, rid, attempt)
            finally:
                book.budget.release(token)
    except Exception as exc:
        with transaction(book) as db:
            r = fetch(db, rid)
            if r["_attempt"] == attempt:
                reason = "Checkpoint or trainer failed. Verify the runtime and last save."
                if isinstance(exc, Halt):
                    reason = "Power, memory or time guard stopped training."
                elif isinstance(exc, Refused):
                    reason = "Storage reservation refused. Check available space."
                elif isinstance(exc, Fault):
                    reason = exc.code.replace("_", " ")
                if r["state"] == "Evaluating":
                    r["state"] = r["_prior"]
                else:
                    r["state"] = "Interrupted" if r["latest"] else "Failed"
                r["error"] = reason
                save(db, r, "failed")
        raise


if __name__ == "__main__":
    main()
