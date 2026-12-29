"""The browser sees short-lived choices, never a means to submit a filesystem path."""

from __future__ import annotations

import os
import re
import stat
import unicodedata
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from threading import Lock
from time import monotonic
from typing import BinaryIO

from synapse.core.jobs.domain import Fault, Object, digest, encoded, uid
from synapse.core.resources import Refused, _check_path
from synapse.storage.files import directory

from .limits import LIMITS, Limits

FORMATS = {".dem", ".zip", ".rar", ".7z", ".bz2", ".gz", ".zst"}
DEVICES = re.compile(r"(?i)(con|prn|aux|nul|clock\$|conin\$|conout\$|(?:com|lpt)[0-9¹²³])")


def safe_part(value: str) -> bool:
    return (
        0 < len(value) <= 160
        and not value.startswith((".", " "))
        and not value.endswith((" ", "."))
        and not DEVICES.fullmatch(value.split(".")[0].rstrip())
        and not any(c in '<>:"/\\|?*' or unicodedata.category(c)[0] == "C" for c in value)
    )


def fingerprint(relative: Path, info: os.stat_result) -> str:
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or not info.st_ino:
        raise Fault("linked_input")
    return digest(
        encoded(
            [
                relative.as_posix(),
                info.st_dev,
                info.st_ino,
                info.st_size,
                info.st_mtime_ns,
                # Windows 3.12 lstat and fstat disagree on legacy ctime.
                getattr(info, "st_birthtime_ns", info.st_ctime_ns)
                if os.name == "nt"
                else info.st_ctime_ns,
            ]
        )
    )


@dataclass(frozen=True)
class Input:
    relative: Path
    identity: str
    size: int
    modified_ms: int

    @property
    def suffix(self) -> str:
        return self.relative.suffix.lower()


def _location(inbox: Path, entry: Input) -> Path:
    if entry.relative.is_absolute() or not entry.relative.parts:
        raise Fault("invalid_selection")
    device = inbox.stat().st_dev
    path = inbox
    for part in entry.relative.parts:
        if not safe_part(part):
            raise Fault("invalid_selection")
        path /= part
        _check_path(path, device)
    if not path.resolve(strict=True).is_relative_to(inbox):
        raise Fault("invalid_selection")
    if fingerprint(entry.relative, path.lstat()) != entry.identity:
        raise Fault("source_changed")
    return path


@contextmanager
def opened(root: Path, entry: Input) -> Iterator[BinaryIO]:
    """Validate parents, the descriptor and the name before and after each use."""
    try:
        inbox = directory(root, "demos", "inbox", create=False)
        path = _location(inbox, entry)
        with path.open("rb") as stream:
            if fingerprint(entry.relative, os.fstat(stream.fileno())) != entry.identity:
                raise Fault("source_changed")
            _location(inbox, entry)
            yield stream
            if fingerprint(entry.relative, os.fstat(stream.fileno())) != entry.identity:
                raise Fault("source_changed")
            _location(inbox, entry)
    except PermissionError:
        raise Fault("input_locked") from None
    except FileNotFoundError:
        raise Fault("source_changed") from None
    except Refused:
        raise Fault("linked_input") from None


def scan(
    root: Path, limits: Limits = LIMITS, cancel: Callable[[], bool] = lambda: False
) -> tuple[list[Input], dict[str, int]]:
    """Enumerate only names and filesystem identity. Do not open data at this point."""
    deadline = monotonic() + limits.scan_seconds
    try:
        inbox = directory(root, "demos", "inbox", create=False)
    except FileNotFoundError:
        return [], {}
    device = root.stat().st_dev
    found: list[Input] = []
    problems: dict[str, int] = {}
    seen = 0

    def flag(code: str) -> None:
        problems[code] = problems.get(code, 0) + 1

    def visit(folder: Path, depth: int) -> None:
        nonlocal seen
        _check_path(folder, device)
        if not folder.resolve(strict=True).is_relative_to(inbox):
            raise Fault("invalid_selection")
        with os.scandir(folder) as entries:
            for entry in entries:
                seen += 1
                if cancel():
                    raise Fault("cancelled")
                if monotonic() > deadline or seen > limits.directory_entries:
                    raise Fault("scan_limit")
                path = Path(entry.path)
                if not safe_part(path.name):
                    flag("unsafe_name")
                    continue
                try:
                    info = _check_path(path, device)
                    if stat.S_ISDIR(info.st_mode):
                        if depth == limits.depth:
                            flag("depth_limit")
                        else:
                            visit(path, depth + 1)
                    elif path.suffix.lower() in FORMATS:
                        relative = path.relative_to(inbox)
                        identity = fingerprint(relative, info)
                        found.append(
                            Input(relative, identity, info.st_size, info.st_mtime_ns // 1_000_000)
                        )
                except Refused:
                    flag("linked_input")
                except OSError:
                    flag("input_unavailable")
                except Fault as exc:
                    if exc.code != "linked_input":
                        raise
                    flag(exc.code)

    visit(inbox, 0)
    return sorted(found, key=lambda i: i.relative.as_posix().casefold()), problems


def scope_of(identities: list[str]) -> str:
    return digest(encoded(sorted(identities)))


def resolve(root: Path, ids: list[str], limits: Limits = LIMITS) -> list[Input]:
    if not ids or len(ids) > limits.files or len(set(ids)) != len(ids):
        raise Fault("invalid_selection", 422)
    entries = {item.identity: item for item in scan(root, limits)[0]}
    if not all(key in entries for key in ids):
        raise Fault("source_changed")
    return [entries[key] for key in ids]


@dataclass(frozen=True)
class Listing:
    until: float
    owner: str
    choices: dict[str, list[str]]


class Picker:
    def __init__(self, root: Path, limits: Limits = LIMITS) -> None:
        self.root = root
        self.limits = limits
        self._lock = Lock()
        self._listings: dict[str, Listing] = {}

    def choices(self, owner: str) -> Object:
        items, warnings = scan(self.root, self.limits)
        choices: dict[str, list[str]] = {}
        rows: list[Object] = []
        folders: dict[Path, list[Input]] = {}
        for entry in items:
            for folder in entry.relative.parents:
                if folder.parts:
                    folders.setdefault(folder, []).append(entry)

        def offer(label: str, directory: bool, files: list[Input]) -> None:
            handle = uid()
            choices[handle] = [item.identity for item in files]
            rows.append(
                {
                    "handle": handle,
                    "label": label,
                    "folder": directory,
                    "count": len(files),
                    "bytes": sum(item.size for item in files),
                    "modified_ms": None if directory else files[0].modified_ms,
                }
            )

        for folder, files in folders.items():
            offer(folder.name, True, files)
        for item in items:
            offer(item.relative.name, False, [item])
        listing = uid()
        now = monotonic()
        with self._lock:
            self._listings = {k: v for k, v in self._listings.items() if v.until > now}
            if len(self._listings) >= 32:
                self._listings.pop(next(iter(self._listings)))
            self._listings[listing] = Listing(now + self.limits.selection_seconds, owner, choices)
        return {
            "listing": listing,
            "ttl_seconds": self.limits.selection_seconds,
            "choices": rows,
            "warnings": warnings,
            "file_limit": self.limits.files,
        }

    def choose(self, owner: str, listing: str, handles: list[str]) -> list[str]:
        with self._lock:
            view = self._listings.get(listing)
            if not view or view.owner != owner or view.until <= monotonic():
                raise Fault("selection_expired", 410)
            if (
                not handles
                or len(handles) > self.limits.files
                or any(h not in view.choices for h in handles)
            ):
                raise Fault("invalid_selection", 422)
            ids = sorted({key for handle in handles for key in view.choices[handle]})
        resolve(self.root, ids, self.limits)
        return ids
