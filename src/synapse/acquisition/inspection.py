"""One streaming pass for preview, a fresh pass and a disk reread for publication."""

from __future__ import annotations

import hashlib
import os
import re
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from time import monotonic
from typing import BinaryIO

from synapse.core.jobs.domain import Fault, identifier
from synapse.storage.files import directory, inspect_file

from .archive import Member, chunks, members
from .header import HEADER_LIMIT, Header, inspect_records, read_header
from .limits import LIMITS, Limits
from .selection import Input, opened, resolve

INTERRUPT = ("cancelled", "time_limit", "batch_limit", "worker_stopped")


@dataclass(frozen=True)
class Candidate:
    identity: str
    member: int
    size: int
    sha256: str | None = None
    header: Header | None = None
    reason: str | None = None


def _items(stream: BinaryIO, entry: Input, limits: Limits) -> list[Member]:
    if entry.suffix == ".dem":
        if not 0 < entry.size <= limits.member_bytes:
            raise Fault("member_size")
        return [Member(-1, entry.size, compressed=entry.size)]
    if entry.suffix == ".zip":
        return members(stream, entry.size, limits)
    raise Fault("adapter_disabled")


def _inspect(
    stream: BinaryIO, entry: Input, item: Member, limits: Limits, check: Callable[[], None]
) -> Candidate:
    """Keep a fixed prefix and the addressed footer, even on non-seekable member streams."""
    sha = hashlib.sha256()
    start = bytearray()
    end = bytearray()
    pos = 0
    for data in chunks(stream, item, limits, check):
        sha.update(data)
        start.extend(data[: HEADER_LIMIT + 32 - len(start)])
        if len(start) >= 12 and len(end) < 16:
            offset = int.from_bytes(start[8:12], "little")
            if not end and offset < pos:
                raise Fault("invalid_footer")
            left = max(0, offset - pos)
            end.extend(data[left : left + 16 - len(end)])
        pos += len(data)
    header = inspect_records(bytes(start), bytes(end), pos)
    return Candidate(entry.identity, item.index, pos, sha.hexdigest(), header)


def inspect_selection(
    root: Path, ids: list[str], limits: Limits = LIMITS, cancel: Callable[[], bool] = lambda: False
) -> list[Candidate]:
    deadline = monotonic() + limits.preview_seconds
    results: list[Candidate] = []
    total = 0

    def check() -> None:
        if cancel():
            raise Fault("cancelled")
        if monotonic() > deadline:
            raise Fault("time_limit")

    for entry in resolve(root, ids, limits):
        check()
        current: list[Candidate] = []
        try:
            with opened(root, entry) as stream:
                items = _items(stream, entry, limits)
                if len(results) + len(items) > limits.members:
                    raise Fault("batch_limit")
                for item in items:
                    check()
                    try:
                        if item.reason:
                            raise Fault(item.reason)
                        total += item.size
                        if total > limits.batch_bytes:
                            raise Fault("batch_limit")
                        current.append(_inspect(stream, entry, item, limits, check))
                    except Fault as exc:
                        if exc.code in INTERRUPT:
                            raise
                        current.append(
                            Candidate(entry.identity, item.index, item.size, reason=exc.code)
                        )
        except (Fault, OSError) as exc:
            code = exc.code if isinstance(exc, Fault) else "input_unavailable"
            if code in INTERRUPT:
                raise
            current = [Candidate(entry.identity, -1, entry.size, reason=code)]
        results.extend(current)
        if len(results) > limits.members:
            raise Fault("batch_limit")
    return results


def location(root: Path, attempt: str, *, create: bool = False) -> Path:
    return directory(root, "demos", "vault", create=create) / (identifier(attempt) + ".dem")


def verify(
    root: Path, attempt: str, candidate: Candidate, limits: Limits, check: Callable[[], None]
) -> None:
    path = location(root, attempt)
    if inspect_file(path, limit=limits.member_bytes) != candidate.size:
        raise Fault("copy_mismatch")
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        if read_header(stream, candidate.size) != candidate.header:
            raise Fault("copy_mismatch")
        stream.seek(0)
        left = candidate.size
        while left:
            check()
            data = stream.read(min(left, limits.chunk))
            if not data:
                raise Fault("copy_mismatch")
            sha.update(data)
            left -= len(data)
        if stream.read(1) or sha.hexdigest() != candidate.sha256:
            raise Fault("copy_mismatch")


def transfer(
    root: Path,
    candidate: Candidate,
    attempt: str,
    existing: str | None,
    progress: Callable[[int], None],
    limits: Limits = LIMITS,
) -> None:
    """A generated immutable object is private staging until the owner's catalog commit."""
    if (
        candidate.reason
        or not candidate.header
        or not candidate.sha256
        or not re.fullmatch("[0-9a-f]{64}", candidate.sha256)
    ):
        raise Fault("invalid_candidate")
    deadline = monotonic() + limits.item_seconds
    count = 0
    last = -1.0

    def check() -> None:
        nonlocal last
        now = monotonic()
        if now > deadline:
            raise Fault("time_limit")
        if now - last >= 0.25:
            progress(count)
            last = now

    check()
    entry = resolve(root, [candidate.identity], limits)[0]
    sha = hashlib.sha256()
    with opened(root, entry) as stream:
        items = _items(stream, entry, limits)
        selected = next((m for m in items if m.index == candidate.member), None)
        if not selected or selected.reason or selected.size != candidate.size:
            raise Fault("source_changed")
        output = None if existing else location(root, attempt, create=True).open("xb")
        try:
            for data in chunks(stream, selected, limits, check):
                if output:
                    output.write(data)
                count += len(data)
                sha.update(data)
            if sha.hexdigest() != candidate.sha256 or count != candidate.size:
                raise Fault("source_changed")
            if output:
                output.flush()
                os.fsync(output.fileno())
        finally:
            if output:
                output.close()
    progress(count)
    try:
        verify(root, existing or attempt, candidate, limits, check)
    except (Fault, OSError) as exc:
        if isinstance(exc, Fault) and exc.code in INTERRUPT:
            raise
        raise Fault("existing_copy_damaged" if existing else "copy_mismatch") from None
