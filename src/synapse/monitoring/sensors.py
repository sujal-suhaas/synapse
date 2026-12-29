"""Read bounded, aggregate counters. Never enumerate user processes or load a tensor library."""

from __future__ import annotations

import math
import re
import shutil
from collections.abc import Callable
from importlib import import_module
from pathlib import Path
from time import monotonic
from typing import Any

from synapse.core.jobs.domain import Fault, Object
from synapse.core.profile import local_selection
from synapse.core.resources import Refused, byte_count
from synapse.storage.files import directory, inspect_file

HOST = (
    "cpu_percent",
    "cpu_temperature_c",
    "ram_total_bytes",
    "ram_available_bytes",
    "plugged",
    "disk_free_bytes",
    "disk_total_bytes",
    "read_bytes_s",
    "write_bytes_s",
)
DEVICE = (
    "gpu_percent",
    "gpu_temperature_c",
    "gpu_power_w",
    "vram_total_bytes",
    "vram_used_bytes",
    "vram_free_bytes",
    "thermal_throttle",
    "power_brake",
)
FIELDS = HOST + DEVICE


def finite(value: object, upper: float | None = None) -> int | float | None:
    if not isinstance(value, (float, int)) or isinstance(value, bool):
        return None
    if (
        value < 0
        or value >= 2**63
        or not math.isfinite(value)
        or (upper is not None and value > upper)
    ):
        return None
    return value


class Graphics:
    """Only use a uniquely matched, reviewed adapter. No index guesses or control calls."""

    def __init__(self, root: Path) -> None:
        self.driver: Any = None
        self.handle: Any = None
        self.alias: str | None = None
        self.issue: str | None = "selection_missing"
        try:
            parent = directory(root, "configs", "local", create=False)
            inspect_file(parent / "host.json", limit=4096)
            choice = local_selection(root)
            alias = choice.get("device")
            if choice.get("schema") != 1 or choice.get("storage") != "project":
                return
            if alias == "cpu":
                self.issue = "cpu_selected"
                return
            expected = choice.get("expected_model")
            if (
                not isinstance(alias, str)
                or not re.fullmatch(r"gpu-[0-9]{1,3}", alias)
                or not isinstance(expected, str)
            ):
                return
            minimum = byte_count(choice.get("minimum_dedicated_bytes"), positive=True)
        except (Fault, Refused, OSError):
            return
        self.issue = "driver_unavailable"
        try:
            driver = import_module("pynvml")
        except (ImportError, OSError):
            return
        try:
            driver.nvmlInit()
            self.driver = driver
            self.issue = "device_mismatch"
            count = driver.nvmlDeviceGetCount()
            if not 1 <= count <= 32:
                return
            matching = []
            for i in range(count):
                handle = driver.nvmlDeviceGetHandleByIndex(i)
                if driver.nvmlDeviceGetName(handle) == expected:
                    matching.append(handle)
            if len(matching) != 1:
                return
            if driver.nvmlDeviceGetMemoryInfo(matching[0]).total < minimum:
                return
            self.handle = matching[0]
            self.alias = alias
            self.issue = None
        except (driver.NVMLError, AttributeError, ValueError, TypeError, OSError):
            self.issue = "driver_unavailable"
        finally:
            if self.issue:
                self.close()

    def close(self) -> None:
        if self.driver is not None:
            driver, self.driver = self.driver, None
            try:
                driver.nvmlShutdown()
            except driver.NVMLError:
                pass

    def sample(self) -> Object:
        nv = self.driver
        if nv is None or self.handle is None:
            return {}

        def get(name: str, *params: int) -> Any:
            try:
                return getattr(nv, name)(self.handle, *params)
            except (nv.NVMLError, AttributeError, OSError):
                return None

        util = get("nvmlDeviceGetUtilizationRates")
        memory = get("nvmlDeviceGetMemoryInfo")
        power = finite(get("nvmlDeviceGetPowerUsage"))
        events = get("nvmlDeviceGetCurrentClocksEventReasons")
        thermal = (
            nv.nvmlClocksEventReasonSwThermalSlowdown | nv.nvmlClocksEventReasonHwThermalSlowdown
        )
        brake = nv.nvmlClocksEventReasonHwPowerBrakeSlowdown
        return {
            "gpu_percent": finite(getattr(util, "gpu", None), 100),
            "gpu_temperature_c": finite(
                get("nvmlDeviceGetTemperature", nv.NVML_TEMPERATURE_GPU), 150
            ),
            "gpu_power_w": None if power is None else power / 1000,
            "vram_total_bytes": finite(getattr(memory, "total", None)),
            "vram_used_bytes": finite(getattr(memory, "used", None)),
            "vram_free_bytes": finite(getattr(memory, "free", None)),
            "thermal_throttle": None if events is None else bool(events & thermal),
            "power_brake": None if events is None else bool(events & brake),
        }


class Sensors:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.ps: Any = import_module("psutil")
        self.gpu = Graphics(root)
        self.prior: tuple[float, int, int] | None = None
        self.primed = False

    def close(self) -> None:
        self.gpu.close()

    def read(self, fn: Callable[[], Any]) -> Any:
        try:
            return fn()
        except (self.ps.Error, AttributeError, OSError, NotImplementedError, ValueError):
            return None

    def sample(self) -> Object:
        ps = self.ps
        ram = self.read(ps.virtual_memory)
        battery = self.read(lambda: ps.sensors_battery())
        disk = self.read(lambda: shutil.disk_usage(self.root))
        io = self.read(lambda: ps.disk_io_counters(nowrap=False))
        now = monotonic()
        read_rate = write_rate = None
        previous, self.prior = self.prior, None
        if io is not None:
            self.prior = (now, io.read_bytes, io.write_bytes)
            if previous and now > previous[0]:
                read_rate = finite((io.read_bytes - previous[1]) / (now - previous[0]))
                write_rate = finite((io.write_bytes - previous[2]) / (now - previous[0]))
        cpu = finite(self.read(lambda: ps.cpu_percent(None)), 100)
        values: Object = {
            "cpu_percent": cpu if self.primed else None,
            "cpu_temperature_c": None,
            "ram_total_bytes": finite(getattr(ram, "total", None)),
            "ram_available_bytes": finite(getattr(ram, "available", None)),
            "plugged": getattr(battery, "power_plugged", None),
            "disk_free_bytes": finite(getattr(disk, "free", None)),
            "disk_total_bytes": finite(getattr(disk, "total", None)),
            "read_bytes_s": read_rate,
            "write_bytes_s": write_rate,
            **self.gpu.sample(),
        }
        reasons = {}
        for key in FIELDS:
            if values.setdefault(key, None) is not None:
                continue
            reason = "sensor_unavailable"
            if key in DEVICE and self.gpu.issue:
                reason = self.gpu.issue
            if key == "cpu_temperature_c":
                reason = "no_cpu_thermometer"
            if key == "cpu_percent" and not self.primed and cpu is not None:
                reason = "first_sample"
            if key in ("read_bytes_s", "write_bytes_s") and io is not None:
                reason = "counter_reset" if previous else "first_sample"
            reasons[key] = reason
        self.primed = cpu is not None
        return {**values, "missing": reasons}
