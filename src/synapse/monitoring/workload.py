"""A fixed synthetic projection, GRU and head. Gradients are disposable."""

from __future__ import annotations

import json
import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter_ns
from typing import Any

from .telemetry import Halt


@dataclass(frozen=True)
class Protocol:
    schema: int
    seed: int
    steps: int
    channels: int
    projection: int
    hidden: int
    batches: list[int]
    warmup: int
    blocks: int
    minimum_steps: int
    minimum_block_seconds: float
    sample_seconds: float
    sustained_seconds: int
    temperature_stop_c: int
    recovery_attempts: int

    @classmethod
    def load(cls, root: Path) -> Protocol:
        values = json.loads((root / "configs/hardware/diagnostic.json").read_text(encoding="utf-8"))
        plan = cls(**values)
        if (
            (plan.schema, plan.steps, plan.channels, plan.projection, plan.hidden)
            != (1, 32, 16, 32, 64)
            or plan.batches != [1, 8, 16, 32]
            or not 0 <= plan.seed < 2**31
            or not 10 <= plan.warmup <= 50
            or not 5 <= plan.blocks <= 10
            or not 30 <= plan.minimum_steps <= 500
            or not 0.5 <= plan.minimum_block_seconds <= 3
            or not 0.5 <= plan.sample_seconds <= 1.0
            or plan.sustained_seconds != 600
            or not 60 <= plan.temperature_stop_c <= 80
            or plan.recovery_attempts != 2
        ):
            raise Halt("unsafe_or_unsupported_protocol")
        return plan


def percentiles_ns(values: Sequence[int]) -> dict[str, float | int]:
    """Convert measured nanoseconds using linear interpolation at q(N-1)."""
    ordered = sorted(values)
    if not ordered or ordered[0] < 0:
        raise Halt("invalid_timing_series")

    def at(q: float) -> float:
        rank = q * (len(ordered) - 1)
        lo = int(rank)
        hi = math.ceil(rank)
        return (ordered[lo] + (ordered[hi] - ordered[lo]) * (rank - lo)) / 1e6

    return {"count": len(ordered), "p50_ms": at(0.5), "p95_ms": at(0.95)}


def compare(reference: Sequence[float], candidate: Sequence[float]) -> None:
    if len(reference) != 2 or len(candidate) != 2:
        raise Halt("missing_checksum")
    for a, b in zip(reference, candidate, strict=True):
        if not math.isfinite(a) or not math.isfinite(b):
            raise Halt("nonfinite_tensor")
        if abs(a - b) > 1e-5 + 1e-4 * abs(a):
            raise Halt("checksum_drift")


class Workload:
    def __init__(self, torch: Any, target: str, plan: Protocol) -> None:
        self.torch = torch
        self.target = target
        self.gpu = target != "cpu"
        torch.manual_seed(plan.seed)
        torch.set_float32_matmul_precision("highest")
        self.inputs = torch.randn(
            max(plan.batches), plan.steps, plan.channels, dtype=torch.float32, device="cpu"
        )
        self.front = torch.nn.Linear(plan.channels, plan.projection)
        self.recurrent = torch.nn.GRU(plan.projection, plan.hidden, batch_first=True)
        self.head = torch.nn.Linear(plan.hidden, 2)
        layers = [self.front, self.recurrent, self.head]
        for module in layers:
            module.to(target)
        self.params = tuple(p for module in layers for p in module.parameters())
        self.inputs_on_device: Any = None
        self.reference: tuple[float, float] | None = None
        self.sync()

    def sync(self) -> None:
        if self.gpu:
            self.torch.cuda.synchronize(self.target)

    def prepare(self, batch: int) -> float | None:
        self.reference = None
        self.inputs_on_device = None
        if self.gpu:
            self.torch.cuda.reset_peak_memory_stats(self.target)
        source = self.inputs[:batch]
        self.sync()
        start = perf_counter_ns()
        self.inputs_on_device = source.to(self.target)
        self.sync()
        return (perf_counter_ns() - start) / 1e6 if self.gpu else None

    def step(self) -> tuple[int, int]:
        """Time the two phases separately. Check every gradient outside those timers."""
        self.sync()
        start = perf_counter_ns()
        projected = self.front(self.inputs_on_device).tanh()
        hidden = self.recurrent(projected)[1]
        loss = self.head(hidden[-1]).square().mean()
        self.sync()
        forward = perf_counter_ns()
        grads = self.torch.autograd.grad(loss, self.params)
        self.sync()
        backward = perf_counter_ns()
        norm = self.torch.linalg.vector_norm(self.torch.cat([g.flatten() for g in grads]))
        values = self.torch.stack([loss.detach(), norm]).tolist()
        checksum = (float(values[0]), float(values[1]))
        if self.reference is None:
            self.reference = checksum
        compare(self.reference, checksum)
        return forward - start, backward - forward

    def peaks(self) -> dict[str, int | None]:
        if not self.gpu:
            return {"peak_allocated_bytes": None, "peak_reserved_bytes": None}
        return {
            "peak_allocated_bytes": self.torch.cuda.max_memory_allocated(self.target),
            "peak_reserved_bytes": self.torch.cuda.max_memory_reserved(self.target),
        }


class SimulatedPressure(Exception):
    """The pressure exercise injects a refusal before any computation."""


def recovery(attempt: Callable[[int], None]) -> list[dict[str, int | str]]:
    """The only adaptive path is the labelled exercise. Real timed trials never retry."""
    history: list[dict[str, int | str]] = []
    for batch in (32, 16, 8):
        try:
            attempt(batch)
        except SimulatedPressure:
            history.append({"batch": batch, "status": "simulated_pressure"})
        else:
            history.append({"batch": batch, "status": "finite"})
            return history
    raise Halt("pressure_retry_limit")
