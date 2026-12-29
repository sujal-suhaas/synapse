"""Measure only this job, aggregate device counters and the selected project volume."""

from __future__ import annotations

import shutil
from collections.abc import Callable
from dataclasses import asdict, dataclass
from importlib import import_module
from pathlib import Path
from types import TracebackType
from typing import Any

from synapse.core.resources import Profile
from synapse.monitoring.qualification import Device, Unavailable


class Halt(Exception):
    """Stop the diagnostic at the next safe boundary. Reasons are fixed codes."""


@dataclass(frozen=True)
class Sample:
    elapsed_s: float
    plugged: bool | None
    rss_bytes: int | None
    ram_available_bytes: int
    disk_free_bytes: int
    cpu_utilization_percent: float | None
    allocated_bytes: int | None = None
    reserved_bytes: int | None = None
    gpu_used_bytes: int | None = None
    gpu_free_bytes: int | None = None
    gpu_utilization_percent: int | None = None
    temperature_c: int | None = None
    thermal_warning: bool | None = None
    power_brake: bool | None = None
    power_w: float | None = None


def guard(s: Sample, limits: Profile, *, gpu: bool, stop_c: int) -> None:
    if s.plugged is not True:
        raise Halt("external_power_required")
    if s.rss_bytes is None or s.rss_bytes >= limits.process_limit:
        raise Halt("process_memory")
    if s.ram_available_bytes < limits.ram_headroom:
        raise Halt("system_memory")
    if s.disk_free_bytes < limits.reserve:
        raise Halt("disk_reserve")
    if not gpu:
        return
    if s.temperature_c is None or s.thermal_warning is None or s.power_brake is None:
        raise Halt("missing_thermal_sensor")
    if s.thermal_warning or s.power_brake or s.temperature_c >= stop_c:
        raise Halt("vendor_warning_or_temperature")
    if s.reserved_bytes is None or s.reserved_bytes >= limits.gpu_limit:
        raise Halt("allocator_limit")
    if s.gpu_free_bytes is None or s.gpu_free_bytes < limits.gpu_headroom:
        raise Halt("device_memory")


class Telemetry:
    def __init__(self, root: Path, torch: Any, device: Device) -> None:
        self.root = root
        self.torch = torch
        self.device = device
        self.nv: Any = None
        self.handle: Any = None
        self.ps: Any = import_module("psutil")
        self.job = self.ps.Process()
        self.ps.cpu_percent(None)
        self.first_sample = True

    def __enter__(self) -> Telemetry:
        if self.device.index is not None:
            self.nv = import_module("pynvml")
            started = False
            try:
                self.nv.nvmlInit()
                started = True
                self.handle = self.nv.nvmlDeviceGetHandleByIndex(self.device.index)
                if self.nv.nvmlDeviceGetName(self.handle) != self.device.model:
                    raise Unavailable("sensor_device_mismatch")
            except (self.nv.NVMLError, Unavailable):
                if started:
                    self.nv.nvmlShutdown()
                raise Unavailable("gpu_telemetry_unavailable") from None
        return self

    def __exit__(
        self, kind: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None
    ) -> None:
        if self.nv is not None:
            self.nv.nvmlShutdown()

    def _read(self, getter: Callable[..., Any], *args: int) -> Any:
        try:
            return getter(self.handle, *args)
        except self.nv.NVMLError:
            return None

    def sample(self, elapsed: float) -> Sample:
        try:
            processes = [self.job, *self.job.children(recursive=True)]
            rss = sum(process.memory_info().rss for process in processes)
        except self.ps.Error:
            rss = None
        battery = self.ps.sensors_battery()
        cpu = None if self.first_sample else self.ps.cpu_percent(None)
        self.first_sample = False
        data = Sample(
            elapsed,
            None if battery is None else battery.power_plugged,
            rss,
            self.ps.virtual_memory().available,
            shutil.disk_usage(self.root).free,
            cpu,
        )
        if self.nv is None:
            return data
        nv = self.nv
        mem = self._read(nv.nvmlDeviceGetMemoryInfo)
        events = self._read(nv.nvmlDeviceGetCurrentClocksEventReasons)
        util = self._read(nv.nvmlDeviceGetUtilizationRates)
        mw = self._read(nv.nvmlDeviceGetPowerUsage)
        thermal = (
            nv.nvmlClocksEventReasonSwThermalSlowdown | nv.nvmlClocksEventReasonHwThermalSlowdown
        )
        brake = nv.nvmlClocksEventReasonHwPowerBrakeSlowdown
        values = asdict(data)
        values.update(
            allocated_bytes=self.torch.cuda.memory_allocated(self.device.index),
            reserved_bytes=self.torch.cuda.memory_reserved(self.device.index),
            gpu_used_bytes=None if mem is None else mem.used,
            gpu_free_bytes=None if mem is None else mem.free,
            gpu_utilization_percent=None if util is None else util.gpu,
            temperature_c=self._read(nv.nvmlDeviceGetTemperature, nv.NVML_TEMPERATURE_GPU),
            thermal_warning=None if events is None else bool(events & thermal),
            power_brake=None if events is None else bool(events & brake),
            power_w=None if mw is None else mw / 1000,
        )
        return Sample(**values)


def summarize(samples: list[Sample], *, gpu: bool) -> dict[str, Any]:
    if not samples:
        return {"samples": 0, "reason": "no_readings"}
    rows = [asdict(sample) for sample in samples]
    result: dict[str, Any] = {
        "samples": len(rows),
        "plugged_throughout": all(item.plugged is True for item in samples),
        "max_sample_gap_s": max(
            (b.elapsed_s - a.elapsed_s for a, b in zip(samples, samples[1:], strict=False)),
            default=None,
        ),
    }
    fields = ["rss_bytes", "ram_available_bytes", "disk_free_bytes", "cpu_utilization_percent"]
    if gpu:
        fields += [
            "allocated_bytes",
            "reserved_bytes",
            "gpu_used_bytes",
            "gpu_free_bytes",
            "gpu_utilization_percent",
            "temperature_c",
            "power_w",
        ]
        result["thermal_warnings"] = sum(s.thermal_warning is True for s in samples)
        result["power_brake_events"] = sum(s.power_brake is True for s in samples)
    for key in fields:
        values = [row[key] for row in rows if row[key] is not None]
        result[key] = (
            {
                "minimum": min(values),
                "maximum": max(values),
                "mean": sum(values) / len(values),
                "count": len(values),
                "missing": len(samples) - len(values),
            }
            if values
            else {"count": 0, "reason": "unavailable"}
        )
    return result
