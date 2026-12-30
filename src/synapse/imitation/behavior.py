"""Matched offline ablations on the original validation group and development folds."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from dataclasses import dataclass
from time import perf_counter
from typing import Any

from synapse.datasets.speed import Record, Sample
from synapse.evaluation.cohort import np
from synapse.models.behavior import build, forward, loss
from synapse.models.movement import torch


@dataclass(frozen=True)
class Batch:
    x: Any
    xy: Any
    speed: Any
    masks: Any


def folds() -> Iterator[tuple[list[int], int]]:
    # Never promote validation into a training set, even during cross-checks.
    for held in (3, 0, 1, 2):
        yield [i for i in range(3) if i != held], held


def prepare(groups: list[Sample], cfg: Record) -> Batch:
    x = np.concatenate([g.history[:, :, 3:9] for g in groups]).astype(np.float32)
    if cfg["speed_unit"] != 2 * cfg["movement_unit"] or not np.isfinite(x).all():
        raise ValueError("input scale")
    x[:, :, :3] /= cfg["speed_unit"]
    y = np.concatenate([g.movement for g in groups]) / cfg["movement_unit"]
    speed = np.concatenate([g.speed for g in groups]) / cfg["speed_unit"]
    mask = np.concatenate([g.valid for g in groups])
    masks = np.column_stack([mask & np.isfinite(y).all(axis=1), mask & np.isfinite(speed)])
    if not masks.any(axis=0).all():
        raise ValueError("missing supervision")
    return Batch(*(torch.from_numpy(v) for v in (x, y, speed, masks)))


def metrics(data: Batch, xy: Any, speed: Any, cfg: Record, threshold: float) -> Record:
    valid = data.masks
    slow = data.x[:, -1, 2] < threshold
    distance = (xy[valid[:, 0]] - data.xy[valid[:, 0]]).norm(dim=1) * cfg["movement_unit"]

    def summary(mask: Any) -> Record:
        error = (speed[mask] - data.speed[mask]) * cfg["speed_unit"]
        return dict(
            n=len(error),
            mae=error.abs().mean().item() if len(error) else None,
            bias=error.mean().item() if len(error) else None,
        )

    return dict(
        windows=len(valid),
        movement_n=len(distance),
        distance=distance.mean().item(),
        speed=summary(valid[:, 1]),
        slow=summary(slow & valid[:, 1]),
        moving=summary(~slow & valid[:, 1]),
    )


def controls(train: Batch, held: Batch, cfg: Record, threshold: float) -> Record:
    median = train.speed[train.masks[:, 1]].median()
    last = held.x[:, -1]
    return {
        "median": metrics(held, last[:, :2], median.expand(len(last)), cfg, threshold),
        "persistence": metrics(held, last[:, :2], last[:, 2], cfg, threshold),
    }


def fit(
    arm: str,
    seed: int,
    train: Batch,
    held: Batch,
    cfg: Record,
    threshold: float,
    check: Callable[[], int],
) -> tuple[Record, Any]:
    net = build(arm, cfg["hidden"], seed)
    special = arm == "specialist"
    optimizer = torch.optim.AdamW(
        net.parameters(), lr=cfg["learning_rate"], weight_decay=cfg["weight_decay"], foreach=False
    )
    peak = check()
    steps = 0
    start = perf_counter()
    for epoch in range(cfg["epochs"]):
        order = torch.randperm(
            len(train.x), generator=torch.Generator().manual_seed(seed + 1009 * epoch)
        )
        for idx in order.split(cfg["batch"]):
            optimizer.zero_grad(set_to_none=True)
            err = loss(
                forward(net, train.x[idx], special, threshold),
                train.xy[idx],
                train.speed[idx],
                train.masks[idx],
                cfg["beta"],
            )
            if err is None:
                continue
            err.backward()
            # Clip each module independently so the independent streams never couple.
            for module in net.values():
                torch.nn.utils.clip_grad_norm_(
                    module.parameters(), cfg["clip"], error_if_nonfinite=True
                )
            optimizer.step()
            steps += 1
            if steps % 32 == 0:
                peak = max(peak, check())
    seconds = perf_counter() - start
    net.eval()
    with torch.inference_mode():
        pred, speed = forward(net, held.x, special, threshold)
        if not torch.isfinite(pred).all() or not torch.isfinite(speed).all():
            raise ValueError("nonfinite prediction")
        result = metrics(held, pred, speed.clamp_min(0), cfg, threshold)
        timings = []
        one = held.x[:1]
        for k in range(cfg["readout_repeats"] + 10):
            start = perf_counter()
            forward(net, one, special, threshold)
            if k >= 10:
                timings.append((perf_counter() - start) * 1000)
    result.update(
        arm=arm,
        seed=seed,
        steps=steps,
        seconds=seconds,
        p95_ms=float(np.percentile(timings, 95)),
        rss=max(peak, check()),
        parameters=sum(p.numel() for p in net.parameters()),
    )
    return result, net


def decision(results: list[Record], cfg: Record) -> Record:
    decisions = []
    for fold in results:

        def avg(arm: str, fold: Record = fold) -> tuple[float, float]:
            scores = [s for s in fold["scores"] if s["arm"] == arm]
            if [s["seed"] for s in scores] != cfg["seeds"]:
                raise ValueError("incomplete pairing")
            return float(np.mean([s["speed"]["mae"] for s in scores])), float(
                np.mean([s["distance"] for s in scores])
            )

        speed, move = avg("specialist")
        base, reference = avg("shared")
        separate, independent = avg("separate")
        decisions.append(
            dict(
                held=fold["held"],
                speed_delta=speed - base,
                movement_delta=move - reference,
                sharing_speed_delta=base - separate,
                sharing_movement_delta=reference - independent,
                passed=bool(
                    base > 0
                    and speed <= base * (1 - cfg["min_speed_gain"])
                    and move <= reference * (1 + cfg["max_movement_cost"])
                ),
            )
        )
    if [d["held"] for d in decisions] != [3, 0, 1, 2]:
        raise ValueError("incomplete folds")
    bounded = all(
        s["p95_ms"] <= cfg["max_p95_ms"] and s["rss"] <= cfg["max_rss"]
        for fold in results
        for s in fold["scores"]
        if s["arm"] == "specialist"
    )
    return dict(
        deltas=decisions,
        bounded=bounded,
        retain=bool(
            bounded and decisions[0]["passed"] and sum(d["passed"] for d in decisions[1:]) >= 2
        ),
    )
