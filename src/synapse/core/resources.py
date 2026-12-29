"""Conservative resource limits for a single, explicitly selected local volume."""

from __future__ import annotations

import json
import os
import shutil
import sqlite3
import stat
from collections.abc import Callable, Iterator, Mapping
from contextlib import closing, contextmanager
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from uuid import uuid4

# Reviewed roots only. Neither a hardware profile nor a job can supply a path.
ROOTS = {
    "demos": ("demos",),
    "datasets": ("datasets",),
    "recordings": ("recordings", "captures"),
    "checkpoints": ("checkpoints",),
    "simulation": ("storage/simulation",),
    "dependencies": (
        ".venv",
        ".venv-cpu",
        ".venv-cuda",
        ".uv-cache",
        ".runtime/install",
        "frontend/node_modules",
        "frontend/dist",
    ),
    "temporary": (
        "logs",
        "tmp",
        ".runtime/diagnostics",
        ".runtime/reservations",
        ".runtime/console",
    ),
}


class Refused(ValueError):
    """A bounded request could not be admitted. Messages contain no host paths."""


def byte_count(value: object, *, positive: bool = False) -> int:
    if type(value) is not int or not int(positive) <= value < 2**63:
        raise Refused("invalid or unknown byte count")
    return value


@dataclass(frozen=True)
class Profile:
    envelope: int
    reserve: int
    floor: int
    limits: Mapping[str, int]
    ram_headroom: int
    process_limit: int
    gpu_headroom: int
    gpu_limit: int

    @classmethod
    def load(cls, path: Path) -> Profile:
        try:
            config = json.loads(path.read_text(encoding="utf-8-sig"))
            if not isinstance(config, dict) or config.get("schema") != 1:
                raise Refused("unknown profile schema")
            categories = config["categories"]
            if not isinstance(categories, dict) or set(categories) != set(ROOTS):
                raise Refused("unrecognized storage categories")
            limits = {k: byte_count(v, positive=True) for k, v in categories.items()}

            def size(key: str) -> int:
                return byte_count(config[key], positive=True)

            result = cls(
                size("envelope_bytes"),
                size("reserve_bytes"),
                size("floor_bytes"),
                MappingProxyType(limits),
                size("system_ram_headroom_bytes"),
                size("process_limit_bytes"),
                size("gpu_headroom_bytes"),
                size("gpu_limit_bytes"),
            )
        except (OSError, KeyError, UnicodeError, json.JSONDecodeError):
            raise Refused("profile unavailable or malformed") from None
        if result.floor < 50_000_000_000 or result.reserve < result.floor:
            raise Refused("invalid protective floor or reserve")
        if sum(limits.values()) + result.reserve != result.envelope:
            raise Refused("storage envelope does not balance")
        return result


@dataclass(frozen=True)
class Request:
    category: str
    final: int
    staging: int = 0
    recovery: int = 0

    @property
    def peak(self) -> int:
        return byte_count(
            byte_count(self.final) + byte_count(self.staging) + byte_count(self.recovery),
            positive=True,
        )


@dataclass(frozen=True)
class Decision:
    peak_bytes: int
    remaining_free_bytes: int
    category_remaining_bytes: int


def assess(
    profile: Profile,
    request: Request,
    *,
    free: int | None,
    used: int | None,
    held: Mapping[str, int],
) -> Decision:
    """Evaluate only the requested volume. Never add free bytes from another drive."""
    if request.category not in profile.limits or not set(held) <= set(profile.limits):
        raise Refused("unconfigured category")
    peak = request.peak
    projected = byte_count(free) - sum(byte_count(v) for v in held.values()) - peak
    if projected < profile.floor:
        raise Refused("protective floor")
    if projected < profile.reserve:
        raise Refused("recovery reserve")
    left = profile.limits[request.category] - byte_count(used) - held.get(request.category, 0)
    if peak > left:
        raise Refused("category quota")
    return Decision(peak, projected, left - peak)


def _check_path(path: Path, device: int) -> os.stat_result:
    status = path.lstat()
    # Reuse lstat for the file kind, identity, volume and Windows reparse flag.
    # Directory junction checks remain explicit, including on alternate Python builds.
    reparse = getattr(status, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    if (
        status.st_dev != device
        or stat.S_ISLNK(status.st_mode)
        or reparse
        or (stat.S_ISDIR(status.st_mode) and path.is_junction())
    ):
        raise Refused("link, junction or different volume under a managed root")
    return status


def _managed_python_alias(root: Path, path: Path) -> bool:
    """uv creates one minor-version junction. Count its real sibling exactly once."""
    if path.name != "cpython-3.12-windows-x86_64-none":
        return False
    directory = root / ".runtime/install/python"
    if path != directory / "cpython-3.12-windows-x86_64-none" or not path.is_junction():
        return False
    target = Path(os.readlink(path).removeprefix("\\\\?\\"))
    expected = directory / "cpython-3.12.16-windows-x86_64-none"
    return (
        target == expected
        and not expected.is_junction()
        and not expected.is_symlink()
        and expected.is_dir()
    )


def _entries(folder: Path) -> Iterator[Path]:
    with os.scandir(folder) as children:
        for entry in children:
            yield Path(entry.path)


def usage(root: Path, category: str, *, visit: Callable[[], None] | None = None) -> int:
    """Charge hard-linked cache and environment files once within a category."""
    if category not in ROOTS:
        raise Refused("unconfigured category")
    seen: set[tuple[int, int]] = set()
    size = 0
    try:
        device = root.stat().st_dev
        for folder in ROOTS[category]:
            base = root
            for part in Path(folder).parts:
                base = base / part
                try:
                    base_info = _check_path(base, device)
                except FileNotFoundError:
                    break
                if not stat.S_ISDIR(base_info.st_mode):
                    raise Refused("managed root is not a directory")
            else:
                stack = [base]
                while stack:
                    for path in _entries(stack.pop()):
                        if visit is not None:
                            visit()
                        if category == "dependencies" and _managed_python_alias(root, path):
                            continue
                        # The untrusted inbox picker rejects these entries. Charge no
                        # bytes from their targets, even during an unrelated import.
                        if (
                            category == "demos"
                            and root / "demos" / "inbox" in path.parents
                            and (path.is_symlink() or path.is_junction())
                        ):
                            continue
                        try:
                            status = _check_path(path, device)
                        except FileNotFoundError:
                            if path == root / ".runtime/reservations/holds.sqlite3-journal":
                                continue
                            raise
                        if stat.S_ISDIR(status.st_mode):
                            stack.append(path)
                        elif stat.S_ISREG(status.st_mode):
                            identity = (status.st_dev, status.st_ino)
                            if not status.st_ino or identity not in seen:
                                size += status.st_size
                                seen.add(identity)
                        else:
                            raise Refused("unsupported object under managed root")
    except OSError:
        raise Refused("cannot measure managed roots") from None
    return size


class Reservations:
    """One durable book per checkout. Reconcile interrupted holds before releasing them."""

    def __init__(self, root: Path, profile: Profile) -> None:
        self.root = root.resolve(strict=True)
        self.profile = profile
        self.directory = self.root / ".runtime" / "reservations"

    def _free(self) -> int:
        try:
            return shutil.disk_usage(self.root).free
        except OSError:
            raise Refused("project volume unavailable") from None

    @contextmanager
    def writer(self) -> Iterator[sqlite3.Connection]:
        """One transaction for cooperating reservations and job metadata."""
        try:
            device = self.root.stat().st_dev
            for folder in (self.directory.parent, self.directory):
                folder.mkdir(exist_ok=True)
                _check_path(folder, device)
            db = self.directory / "holds.sqlite3"
            for path in self.directory.iterdir():
                try:
                    status = _check_path(path, device)
                except FileNotFoundError:
                    # A concurrent commit can remove its own rollback journal.
                    if path.name == "holds.sqlite3-journal":
                        continue
                    raise
                if status.st_nlink != 1 or not path.is_file():
                    raise Refused("unsupported object in reservation book")
            with closing(sqlite3.connect(db, timeout=5, isolation_level=None)) as conn:
                if conn.execute("PRAGMA journal_mode").fetchone()[0] != "delete":
                    raise Refused("reservation journal mode must be DELETE")
                conn.execute("PRAGMA foreign_keys=ON")
                if conn.execute("PRAGMA foreign_keys").fetchone()[0] != 1:
                    raise Refused("foreign keys unavailable")
                conn.execute("PRAGMA synchronous=FULL")
                conn.execute("BEGIN IMMEDIATE")
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS holds("
                    "token TEXT PRIMARY KEY, category TEXT NOT NULL, "
                    "peak INTEGER NOT NULL CHECK(peak > 0))"
                )
                yield conn
                conn.execute("COMMIT")
        except (OSError, sqlite3.Error):
            raise Refused("reservation book unavailable or busy") from None

    def reserve(self, request: Request, *, exclusive: bool = False) -> tuple[str, Decision]:
        # Reject statically unsafe requests even before creating a reservation book.
        assess(self.profile, request, free=self._free(), used=0, held={})
        with self.writer() as conn:
            return self.reserve_in(conn, request, exclusive=exclusive)

    def reserve_in(
        self, conn: sqlite3.Connection, request: Request, *, exclusive: bool = False
    ) -> tuple[str, Decision]:
        if not conn.in_transaction:
            raise Refused("reservation requires a transaction")
        held = dict(conn.execute("SELECT category, SUM(peak) FROM holds GROUP BY category"))
        if exclusive and request.category in held:
            raise Refused("category already reserved")
        used = usage(self.root, request.category)
        decision = assess(self.profile, request, free=self._free(), used=used, held=held)
        token = uuid4().hex
        conn.execute(
            "INSERT INTO holds VALUES (?, ?, ?)", (token, request.category, decision.peak_bytes)
        )
        return token, decision

    def release(self, token: str) -> None:
        """Only the holder reconciles its own write or stopped job. Never delete artifacts."""
        with self.writer() as conn:
            if conn.execute("DELETE FROM holds WHERE token = ?", (token,)).rowcount != 1:
                raise Refused("unknown reservation")
