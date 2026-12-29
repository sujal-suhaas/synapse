"""Bounded laptop diagnostics. Local traces retain the last safe step on failure."""

from __future__ import annotations

import hashlib
import json
import statistics
import subprocess
from array import array
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter
from typing import Any, TextIO
from uuid import uuid4

from synapse.core.resources import Profile, Refused, Request, Reservations

from .qualification import Unavailable, checked_error, load_torch, probe, select_device
from .telemetry import Halt, Sample, Telemetry, guard, summarize
from .workload import Protocol, SimulatedPressure, Workload, percentiles_ns, recovery

TRACE_LIMIT = 8 * 2**20


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _revision(root: Path) -> str | None:
    try:
        git = subprocess.run(
            ["git", "rev-parse", "--verify", "HEAD"], cwd=root, timeout=5, capture_output=True
        )
        value = git.stdout.strip().decode("ascii")
    except (OSError, UnicodeError, subprocess.SubprocessError):
        return None
    return value if len(value) == 40 and all(c in "0123456789abcdef" for c in value) else None


class Session:
    def __init__(
        self, limits: Profile, plan: Protocol, sensors: Telemetry, trace: TextIO, duration: float
    ) -> None:
        self.limits = limits
        self.plan = plan
        self.sensors = sensors
        self.gpu = sensors.device.index is not None
        self.trace = trace
        self.samples: list[Sample] = []
        self.started = perf_counter()
        self.deadline = self.started + duration
        self.next_sample = self.started
        self.completed = 0
        self.stage = "admission"

    def write(self, event: str, data: dict[str, Any]) -> None:
        line = json.dumps({"event": event, "step": self.completed, **data}, allow_nan=False)
        if self.trace.tell() + len(line) + 2 > TRACE_LIMIT:
            raise Halt("trace_limit")
        self.trace.write(line + "\n")
        self.trace.flush()

    def check(self, *, force: bool = False) -> None:
        now = perf_counter()
        if now >= self.deadline:
            raise Halt("duration_limit")
        if not force and now < self.next_sample:
            return
        reading = self.sensors.sample(now - self.started)
        self.samples.append(reading)
        self.write("sample", asdict(reading))
        guard(reading, self.limits, gpu=self.gpu, stop_c=self.plan.temperature_stop_c)
        self.next_sample = now + self.plan.sample_seconds

    def step(self, job: Workload) -> tuple[int, int]:
        self.check()
        result = job.step()
        self.completed += 1
        return result

    def trial(self, job: Workload, batch: int, *, sustained: bool) -> dict[str, Any]:
        plan = self.plan
        self.stage = f"batch_{batch}_cold"
        first_sample = len(self.samples)
        self.check(force=True)
        transfer = job.prepare(batch)
        cold_forward, cold_backward = self.step(job)
        self.stage = f"batch_{batch}_warmup"
        for _ in range(plan.warmup):
            self.step(job)
        self.check(force=True)

        self.stage = f"batch_{batch}_timed"
        self.write("timing_start", {"batch": batch, "checksum": job.reference})
        total_forward = array("Q")
        total_backward = array("Q")
        blocks: list[dict[str, float | int]] = []
        count = plan.sustained_seconds // 60 if sustained else plan.blocks
        duration = 60.0 if sustained else plan.minimum_block_seconds
        for block in range(count):
            begin = perf_counter()
            before = len(total_forward)
            while True:
                fwd, bwd = self.step(job)
                total_forward.append(fwd)
                total_backward.append(bwd)
                n = len(total_forward) - before
                elapsed = perf_counter() - begin
                if n >= plan.minimum_steps and elapsed >= duration:
                    break
            segment = {
                "block": block + 1,
                "iterations": n,
                "seconds": elapsed,
                "examples_per_second": batch * n / elapsed,
            }
            blocks.append(segment)
            self.write("block", {"batch": batch, **segment})
            self.check(force=True)
        seconds = sum(float(item["seconds"]) for item in blocks)
        rates = [float(item["examples_per_second"]) for item in blocks]
        result = {
            "batch": batch,
            "transfer_ms": transfer,
            "checksum": job.reference,
            "cold_forward_ms": cold_forward / 1e6,
            "cold_backward_ms": cold_backward / 1e6,
            "warmup": plan.warmup,
            "iterations": len(total_forward),
            "timed_s": seconds,
            "forward": percentiles_ns(total_forward),
            "backward": percentiles_ns(total_backward),
            "examples_per_second": batch * len(total_forward) / seconds,
            "block_rate_stdev": statistics.stdev(rates),
            "first_to_last_percent": 100.0 * (rates[-1] / rates[0] - 1),
            "blocks": blocks,
            **job.peaks(),
            "resources": summarize(self.samples[first_sample:], gpu=self.gpu),
        }
        self.write("trial_complete", result)
        return result

    def pressure(self, job: Workload) -> list[dict[str, int | str]]:
        self.stage = "simulated_pressure"
        self.check(force=True)

        def attempt(batch: int) -> None:
            if batch > 8:
                self.write("synthetic_refusal", {"batch": batch})
                raise SimulatedPressure
            job.prepare(batch)
            self.step(job)
            self.check(force=True)

        return recovery(attempt)


def _execute(
    root: Path,
    device: str,
    mode: str,
    batch: int | None,
    limits: Profile,
    plan: Protocol,
    stream: TextIO,
    report: dict[str, Any],
) -> None:
    start = perf_counter()
    torch = load_torch()
    torch.set_num_threads(1)
    report["import_s"] = perf_counter() - start
    if (device == "cpu" and torch.version.cuda is not None) or (
        device == "cuda" and torch.version.cuda is None
    ):
        raise Unavailable("use_matching_tensor_profile")
    picked = select_device(torch, device, root)
    report.update(
        torch=str(torch.__version__), cuda_runtime=torch.version.cuda, device=asdict(picked)
    )
    with Telemetry(root, torch, picked) as sensors:
        session = Session(limits, plan, sensors, stream, 780 if mode == "sustained" else 180)
        session.write("start", report)
        try:
            session.check(force=True)
            session.stage = "control"
            checked_error(probe(torch, picked.target))
            session.stage = "initialization"
            job = Workload(torch, picked.target, plan)
            report["ready_s"] = perf_counter() - start
            session.check(force=True)
            if mode == "pressure":
                report["simulated_attempts"] = session.pressure(job)
            else:
                results: list[dict[str, Any]] = []
                report["trials"] = results
                batches = [batch] if batch is not None else plan.batches
                for size in batches:
                    results.append(session.trial(job, size, sustained=mode == "sustained"))
            session.stage = "complete"
            report["status"] = "passed"
        finally:
            report.update(
                stage=session.stage,
                completed_steps=session.completed,
                elapsed_s=perf_counter() - start,
                resources=summarize(session.samples, gpu=session.gpu),
            )


def benchmark(
    root: Path, device: str, mode: str, batch: int | None = None
) -> tuple[int, dict[str, Any]]:
    run_id = uuid4().hex
    report: dict[str, Any] = {
        "schema": 1,
        "run_id": run_id,
        "start_utc": datetime.now(UTC).isoformat(),
        "mode": mode,
        "requested_device": device,
        "dtype": "float32",
        "threads": 1,
        "loader_workers": 0,
        "revision": _revision(root),
    }
    token = None
    try:
        limits = Profile.load(root / "configs/hardware/laptop.json")
        plan = Protocol.load(root)
        if mode not in ("sweep", "pressure", "sustained") or (
            (mode == "sustained" and batch not in plan.batches)
            or (mode != "sustained" and batch is not None)
        ):
            raise Halt("invalid_batch_or_mode")
        report.update(
            config=asdict(plan),
            lock_sha256=_digest(root / "uv.lock"),
            workload_sha256=_digest(root / "src/synapse/monitoring/workload.py"),
            config_sha256=_digest(root / "configs/hardware/diagnostic.json"),
            limits_sha256=_digest(root / "configs/hardware/laptop.json"),
        )
        book = Reservations(root, limits)
        token, _ = book.reserve(Request("temporary", TRACE_LIMIT, recovery=2**20), exclusive=True)
        folder = root / ".runtime/diagnostics"
        folder.mkdir(exist_ok=True)
        if (
            folder.is_symlink()
            or folder.is_junction()
            or folder.stat().st_dev != root.stat().st_dev
        ):
            raise Halt("unsafe_trace_directory")
        with (folder / f"{run_id}.jsonl").open("x", encoding="utf-8", newline="\n") as out:
            try:
                _execute(root, device, mode, batch, limits, plan, out, report)
            except (Halt, Unavailable) as error:
                report.update(status="stopped", reason=str(error))
            except KeyboardInterrupt:
                report.update(status="stopped", reason="interrupted")
            except (ArithmeticError, MemoryError, RuntimeError):
                report.update(status="failed", reason="numeric_or_runtime_failure")
            out.write(json.dumps({"event": "result", "report": report}, allow_nan=False) + "\n")
    except Halt as error:
        report.update(status="stopped", reason=str(error))
    except (ImportError, OSError, KeyError, ValueError, TypeError, subprocess.SubprocessError):
        report.update(status="unavailable", reason="check_profile_sensors_and_storage")
    finally:
        if token is not None:
            try:
                book.release(token)
            except Refused:
                report.update(status="failed", reason="reconcile_reservation")
    return (0 if report["status"] == "passed" else 2), report
