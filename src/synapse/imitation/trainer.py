"""Bounded optimization, recovery and inference over private resident feature rows."""

from __future__ import annotations

import hashlib
from dataclasses import asdict
from pathlib import Path
from time import perf_counter
from typing import Any

from synapse.datasets.artifacts import checksum, encode
from synapse.evaluation.cohort import Match, Pilot, np
from synapse.evaluation.controls import cost, score
from synapse.models.movement import COUNTS, torch
from synapse.monitoring.qualification import Device
from synapse.monitoring.telemetry import Halt, Telemetry, guard, summarize
from synapse.storage.checkpoints import Journal

from .engine import Engine


class Watch:
    def __init__(self, pilot: Pilot, log: Journal, device: Device, sensor: Telemetry) -> None:
        self.pilot, self.log, self.device, self.sensor = pilot, log, device, sensor
        self.start = perf_counter()
        self.next = self.start
        self.samples: list[Any] = []

    def check(self, *, force: bool = False) -> None:
        now = perf_counter()
        if force or now >= self.next:
            self.pilot.check()
            item = self.sensor.sample(now - self.start)
            self.samples.append(item)
            self.log.note("sample", **asdict(item))
            guard(item, self.pilot.book.profile, gpu=self.device.index is not None, stop_c=80)
            if now - self.start > 2700:
                raise Halt("duration_limit")
            self.next = now + 1


class Batches:
    """Store frames once. Build histories only at the supplied segment-safe indices."""

    def __init__(self, groups: list[Match], device: str, *, train: bool = False) -> None:
        starts = np.cumsum([0] + [len(g.frames) for g in groups[:-1]])
        indices = np.concatenate([g.indices + s for g, s in zip(groups, starts, strict=True)])
        self.total = len(indices)
        self.frames = torch.from_numpy(np.concatenate([g.frames for g in groups])).to(device)
        self.indices = torch.from_numpy(indices).to(device)
        self.offsets = torch.arange(-31, 1, device=device)
        if train:
            truth = np.concatenate([g.truth for g in groups]).astype(np.float32)
            self.y = torch.from_numpy(truth).to(device)

    def batch(self, index: Any) -> Any:
        rows = self.indices[index][:, None] + self.offsets
        return self.frames.index_select(0, rows.flatten()).reshape(-1, 32, 16)


def inference(engine: Engine, batches: Batches, watch: Watch) -> tuple[Any, dict[str, float]]:
    predictions = []
    times = []
    for j in range(0, batches.total, 1024):
        watch.check()
        t = perf_counter()
        x = batches.batch(slice(j, j + 1024))
        predictions.append(engine.predict(x).cpu().numpy())
        times.append(perf_counter() - t)
    return np.vstack(predictions), cost(times, batches.total)


def specification(root: Path, log: Journal, device: Device, engine: Engine) -> dict[str, Any]:
    return {
        "experiment": log.pointer("experiment"),
        "device": asdict(device),
        "torch": str(torch.__version__),
        "cuda": torch.version.cuda,
        "cudnn": torch.backends.cudnn.version(),
        "numpy": np.__version__,
        "name": engine.name,
        "seed": engine.seed,
        "parameters": COUNTS[engine.name],
        "algorithm": "deterministic FP32 AdamW MSE",
        "sampler": "randperm(seed + 1009 * zero-based epoch)",
        "implementation": {
            p: checksum(root / "src/synapse" / p)
            for p in ["models/movement.py", "imitation/engine.py", "imitation/trainer.py"]
        },
    }


def fresh(log: Journal, watch: Watch, name: str, seed: int) -> tuple[Engine, str, str]:
    cfg = log.record("experiment")["binding"]["config"]
    if seed not in cfg["seeds"] or name not in COUNTS:
        raise ValueError("unregistered trial")
    engine = Engine(name, seed, cfg, watch.device.target)
    tag = f"{name}-{seed}"
    spec = specification(watch.pilot.book.root, log, watch.device, engine)
    digest = hashlib.sha256(encode(spec)).hexdigest()
    if log.pointer(tag + "-spec") is None:
        log.save(tag + "-spec", encode(spec))
    elif log.record(tag + "-spec") != spec:
        raise ValueError("changed implementation or device")
    return engine, tag, digest


def train(
    log: Journal,
    watch: Watch,
    training: Batches,
    validation: Match,
    valid: Batches,
    name: str,
    seed: int,
    *,
    resume: bool,
    pause_after: int | None,
    save_at: int | None,
    prior: str | None = None,
) -> bool:
    engine, tag, binding = fresh(log, watch, name, seed)
    config = engine.config
    latest = tag + "-latest"
    pointer = log.pointer(latest)
    if log.pointer(tag + "-result") or bool(pointer) != resume or (prior and not resume):
        raise ValueError("check trial and resume selection")
    if resume:
        engine.restore(log.get(latest, prior=prior), binding)
        log.note("resumed", trial=tag, artifact=prior or pointer, progress=asdict(engine.progress))
    progress = engine.progress
    batch = config["batch"]
    if progress.cursor > training.total or (
        progress.cursor != training.total and progress.cursor % batch
    ):
        raise ValueError("sampler boundary")

    def save(reason: str, extra: tuple[str, ...] = (), **values: Any) -> None:
        nonlocal pointer
        payload = engine.snapshot(binding)
        pointer = log.save(
            latest,
            payload,
            also=extra,
            replace=True,
            expected=pointer,
            meta={"reason": reason, "progress": asdict(progress), **values},
        )

    if not resume:
        save("initial", (tag + "-initial",))
    watch.check(force=True)
    print(tag, "starting at step", progress.step, flush=True)
    try:
        while not progress.done(config):
            order = engine.order(training.total)
            t = perf_counter()
            previous = progress.cursor
            while progress.cursor < training.total:
                watch.check()
                idx = order[progress.cursor : progress.cursor + batch]
                loss = engine.update(training.batch(idx), training.y.index_select(0, idx))
                if resume and log.pointer(tag + "-probe") and not log.pointer(tag + "-verified"):
                    expected = log.record(tag + "-probe")
                    if (
                        prior
                        or expected["attempt"] == log.attempt
                        or progress.step != expected["step"]
                        or expected["indices"] != idx.tolist()
                        or abs(loss - expected["loss"]) > 1e-5 * max(1, abs(loss))
                    ):
                        raise ValueError("restart cursor mismatch")
                    output = engine.predict(training.batch(idx[:8])).cpu().numpy()
                    np.testing.assert_allclose(output, expected["output"], rtol=1e-5, atol=1e-5)
                    log.save(
                        tag + "-verified", encode({"step": progress.step, "attempt": log.attempt})
                    )
                if progress.step == pause_after:
                    if progress.cursor >= training.total:
                        raise ValueError("pause proof requires a following batch")
                    save("pause", (tag + "-paused",))
                    # The probe lives only in memory. The next process repeats this exact update.
                    nxt = order[progress.cursor : progress.cursor + batch]
                    value = engine.update(training.batch(nxt), training.y.index_select(0, nxt))
                    out = engine.predict(training.batch(nxt[:8])).tolist()
                    log.save(
                        tag + "-probe",
                        encode(
                            {
                                "step": progress.step,
                                "indices": nxt.tolist(),
                                "loss": value,
                                "output": out,
                                "attempt": log.attempt,
                            }
                        ),
                    )
                    print(tag, "paused at", pause_after, flush=True)
                    return False
                if progress.step == save_at or progress.step % 500 == 0:
                    save("manual" if progress.step == save_at else "periodic")
                if progress.step % 250 == 0:
                    print(tag, "step", progress.step, "loss", round(loss, 3), flush=True)
            elapsed = perf_counter() - t
            watch.check(force=True)
            prediction, timing = inference(engine, valid, watch)
            metrics = score(validation, validation.keys, prediction)
            mse = progress.squared / training.total
            improved = progress.validate(metrics["mean"])
            epoch = {
                "validation": metrics,
                "cost": timing,
                "train_mse": mse,
                "train_s": elapsed,
                "train_rows_this_attempt": training.total - previous,
                "rows_per_s": (training.total - previous) / elapsed,
                "last_batch": training.total % batch or batch,
            }
            save("epoch", (tag + f"-epoch-{progress.epoch}",), **epoch)
            print(
                tag,
                "epoch",
                progress.epoch,
                "validation",
                round(metrics["mean"], 6),
                "best" if improved else "",
                "train s",
                round(elapsed, 1),
                flush=True,
            )
    except Halt as exc:
        save("pressure", cause=str(exc))
        raise
    best = tag + f"-epoch-{progress.best_epoch}"
    engine.restore(log.get(best), binding)
    prediction, timing = inference(engine, valid, watch)
    metrics = score(validation, validation.keys, prediction, audit=True)
    if abs(metrics["mean"] - float(progress.best or 0)) > 1e-6:
        raise ValueError("best restore")
    watch.check(force=True)
    result = {
        "tag": tag,
        "epochs": progress.epoch,
        "best": log.pointer(best),
        "best_epoch": progress.best_epoch,
        "metrics": metrics,
        "cost": timing,
        "samples": summarize(watch.samples, gpu=engine.gpu),
        "peak_allocator_bytes": torch.cuda.max_memory_allocated(engine.device)
        if engine.gpu
        else None,
    }
    log.save(tag + "-result", encode(result))
    return True
