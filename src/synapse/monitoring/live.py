"""Fixed-size, process-local history. Reading the timeline never prompts a sensor scan."""

from __future__ import annotations

import sqlite3
from collections import deque
from pathlib import Path
from threading import Event, Lock, Thread
from time import monotonic
from types import TracebackType

from synapse.core.jobs.domain import DEFAULTS, Fault, Object, stamp
from synapse.core.resources import Refused
from synapse.storage.catalog import Catalog

from .sensors import FIELDS, Sensors

HISTORY = 300


class Stream:
    def __init__(self, book: Catalog, workspace: Path):
        self.workspace = workspace
        self.book = book
        self.thread = Thread(target=self.run, name="synapse-readings", daemon=True)
        self.halt = Event()
        self.wake = Event()
        self.lock = Lock()
        self.frames: deque[Object] = deque(maxlen=HISTORY)
        self.last: dict[str, str] = {}
        self.sequence = 0
        self.last_tick: float | None = None
        self.alias: str | None = None
        self.interval = int(DEFAULTS["sample_seconds"])
        self.hold: str | None = "monitor_starting"
        self.low_memory_samples = 0
        self.vendor_holds: set[str] = set()

    def dispatch_hold(self) -> str | None:
        """A vendor warning must clear explicitly. User alert thresholds never override it."""
        with self.lock:
            return self._admission(self._age())

    def _age(self) -> float | None:
        return None if self.last_tick is None else max(0, monotonic() - self.last_tick)

    def _stale(self, age: float | None) -> bool:
        return age is None or age > max(5, self.interval * 3)

    def _admission(self, age: float | None) -> str | None:
        if self.hold:
            return self.hold
        return "monitor_unavailable" if self._stale(age) else None

    def _pressure(self, values: Object) -> str | None:
        for name in ("thermal_throttle", "power_brake"):
            if values[name] is True:
                self.vendor_holds.add(name)
            elif values[name] is False:
                self.vendor_holds.discard(name)
        ram = values["ram_available_bytes"]
        if ram is not None:
            self.low_memory_samples = (
                min(2, self.low_memory_samples + 1) if ram < self.book.profile.ram_headroom else 0
            )
        if self.vendor_holds:
            return "thermal_throttle" if "thermal_throttle" in self.vendor_holds else "power_brake"
        if ram is None:
            return "monitor_unavailable"
        return "system_memory" if self.low_memory_samples >= 2 else None

    def __enter__(self) -> Stream:
        self.thread.start()
        return self

    def __exit__(
        self, kind: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None
    ) -> None:
        self.halt.set()
        self.wake.set()
        self.thread.join(4)

    def period(self) -> int:
        try:
            with self.book.read() as db:
                return int(self.book.preferences(db)["sample_seconds"])
        except (sqlite3.Error, Fault, Refused, OSError):
            return self.interval

    def record(self, values: Object, alias: str | None, interval: int) -> None:
        with self.lock:
            self.sequence += 1
            self.interval = interval
            self.last_tick = monotonic()
            self.alias = alias
            self.hold = self._pressure(values)
            now = stamp()
            self.frames.append(
                {**values, "recorded_at": now, "sequence": self.sequence, "interval_s": interval}
            )
            for key in FIELDS:
                if values[key] is not None:
                    self.last[key] = now

    def run(self) -> None:
        sensors: Sensors | None = None
        try:
            while not self.halt.is_set():
                self.wake.clear()
                started = monotonic()
                interval = self.period()
                try:
                    if sensors is None:
                        sensors = Sensors(self.workspace)
                    self.record(sensors.sample(), sensors.gpu.alias, interval)
                except (
                    ImportError,
                    ValueError,
                    TypeError,
                    AttributeError,
                    ArithmeticError,
                    OSError,
                ):
                    # Unsupported counters must not take the owner or its worker down.
                    self.record(
                        {
                            **dict.fromkeys(FIELDS),
                            "missing": dict.fromkeys(FIELDS, "sensor_unavailable"),
                        },
                        None,
                        interval,
                    )
                if self.halt.is_set():
                    break
                self.wake.wait(max(0.2, interval - (monotonic() - started)))
        finally:
            if sensors is not None:
                sensors.close()

    def snapshot(self, after: int, limit: int) -> Object:
        with self.lock:
            oldest = self.frames[0]["sequence"] if self.frames else None
            reset = (
                after > self.sequence
                or bool(after and oldest and after < oldest - 1)
                or self.sequence - after > limit
                and after > 0
            )
            items = [frame for frame in self.frames if reset or frame["sequence"] > after][-limit:]
            age = self._age()
            return {
                "schema": 1,
                "observed_at": stamp(),
                "adapter": self.alias,
                "dispatch_hold": self._admission(age),
                "sample_seconds": self.interval,
                "capacity": HISTORY,
                "sequence": self.sequence,
                "age_s": age,
                "stale": self._stale(age),
                "reset": reset,
                "last_valid_at": dict(self.last),
                "items": items,
            }
