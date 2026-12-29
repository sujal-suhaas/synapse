"""Cached logical category sizes and a live projection of the single project volume."""

from __future__ import annotations

import shutil
import sqlite3
from pathlib import Path
from threading import Event, Lock, Thread
from time import monotonic

from synapse.core.jobs.domain import Fault, Object, stamp
from synapse.core.resources import ROOTS, Refused, byte_count, usage
from synapse.storage.catalog import Catalog

SCAN_TTL = 60
MAX_ENTRIES = 150_000
SCAN_SECONDS = 25


class Inventory:
    def __init__(self, book: Catalog, workspace: Path) -> None:
        self.book = book
        self.workspace = workspace
        self.lock = Lock()
        self.stopped = Event()
        self.thread: Thread | None = None
        self.measured_at: str | None = None
        self.completed: float | None = None
        self.sizes: dict[str, int | None] = {}
        self.issues: dict[str, str] = {}

    def close(self) -> None:
        with self.lock:
            self.stopped.set()
            task = self.thread
        if task is not None:
            task.join(3)

    def scan(self) -> None:
        deadline = monotonic() + SCAN_SECONDS
        count = 0

        def visit() -> None:
            nonlocal count
            count += 1
            if count > MAX_ENTRIES or monotonic() > deadline or self.stopped.is_set():
                raise TimeoutError

        sizes: dict[str, int | None] = {}
        issues = {}
        for name in ROOTS:
            if self.stopped.is_set():
                return
            try:
                visit()
                sizes[name] = usage(self.workspace, name, visit=visit)
            except (Fault, Refused, OSError):
                sizes[name] = None
                issues[name] = (
                    "scan_limit" if count > MAX_ENTRIES or monotonic() > deadline else "unavailable"
                )
        with self.lock:
            self.measured_at, self.completed = stamp(), monotonic()
            self.sizes, self.issues = sizes, issues

    def reservations(self) -> dict[str, int] | None:
        try:
            with self.book.read() as db:
                values = {
                    str(k): byte_count(n)
                    for k, n in db.execute("SELECT category,SUM(peak) FROM holds GROUP BY category")
                }
            if not set(values) <= set(ROOTS):
                return None
            return values
        except (sqlite3.Error, Refused, OSError, Fault):
            return None

    def snapshot(self) -> Object:
        with self.lock:
            stale = self.completed is None or monotonic() - self.completed >= SCAN_TTL
            if stale and not self.stopped.is_set() and not (self.thread and self.thread.is_alive()):
                self.thread = Thread(target=self.scan, name="synapse-inventory", daemon=True)
                self.thread.start()
            busy = self.thread is not None and self.thread.is_alive()
            sizes, issues, measured = self.sizes, self.issues, self.measured_at
        limits = self.book.profile
        reserved = self.reservations()
        held = None if reserved is None else sum(reserved.values())
        free: int | None
        total: int | None
        try:
            if self.workspace.stat().st_dev != self.book.root.stat().st_dev:
                raise Refused("different project volumes")
            disk = shutil.disk_usage(self.workspace)
            free, total = byte_count(disk.free), byte_count(disk.total, positive=True)
            if free > total:
                raise Refused("invalid free-space counter")
        except (OSError, Refused):
            free = total = None
        projected = None if free is None or held is None else free - held
        categories = [
            {
                "category": k,
                "limit_bytes": n,
                "used_bytes": sizes.get(k),
                "held_bytes": None if reserved is None else reserved.get(k, 0),
                "issue": issues.get(k) if k in sizes else "pending",
            }
            for k, n in limits.limits.items()
        ]
        return {
            "schema": 1,
            "volume": "project",
            "observed_at": stamp(),
            "free_bytes": free,
            "total_bytes": total,
            "held_bytes": held,
            "projected_free_bytes": projected,
            "reserve_bytes": limits.reserve,
            "floor_bytes": limits.floor,
            "envelope_bytes": limits.envelope,
            "measured_at": measured,
            "scanning": busy,
            "stale": stale,
            "categories": categories,
        }
