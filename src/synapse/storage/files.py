"""Private generated names, process ownership and immutable small files."""

from __future__ import annotations

import os
import stat
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from synapse.core.jobs.domain import Fault, identifier
from synapse.core.resources import _check_path


def directory(root: Path, *parts: str, create: bool = True) -> Path:
    device = root.stat().st_dev
    target = root
    for part in parts:
        if (
            part in ("", ".", "..")
            or not part.replace("-", "").replace(".", "").replace("_", "").isalnum()
        ):
            raise Fault("unsafe_location", 503)
        target = target / part
        if create:
            target.mkdir(exist_ok=True)
        if not stat.S_ISDIR(_check_path(target, device).st_mode):
            raise Fault("unsafe_location", 503)
    return target


def inspect_file(path: Path, *, limit: int | None = None) -> int:
    info = _check_path(path, path.parent.stat().st_dev)
    if (
        not stat.S_ISREG(info.st_mode)
        or info.st_nlink != 1
        or (limit is not None and info.st_size > limit)
    ):
        raise Fault("unsafe_file", 503)
    return info.st_size


@contextmanager
def gate(root: Path, name: str) -> Iterator[None]:
    """The OS releases this lock when the owning process exits, even on hard kill."""
    if name not in ("owner", "worker"):
        raise Fault("unknown_gate")
    target = directory(root, ".runtime", "console") / (name + ".lock")
    if os.path.lexists(target):
        inspect_file(target)
    with target.open("a+b") as stream:
        stream.seek(0)
        try:
            if sys.platform == "win32":
                import msvcrt

                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise Fault(name + "_busy", 423) from None
        yield


def output_path(root: Path, artifact: str, *, staging: bool = False) -> Path:
    base = directory(root, ".runtime", "console", "outputs")
    return base / (identifier(artifact) + (".part" if staging else ".json"))


def write_new(path: Path, data: bytes) -> None:
    with path.open("xb") as file:
        file.write(data)
        file.flush()
        os.fsync(file.fileno())


def publish(root: Path, artifact: str, expected: bytes) -> None:
    part = output_path(root, artifact, staging=True)
    final = output_path(root, artifact)
    if inspect_file(part, limit=4096) != len(expected) or part.read_bytes() != expected:
        raise Fault("output_mismatch")
    # Native Windows rename refuses replacement. POSIX rename may overwrite an
    # existing file, so publish a link only when the destination does not exist.
    if sys.platform == "win32":
        part.rename(final)
    else:
        os.link(part, final)
        part.unlink()
    if inspect_file(final, limit=4096) != len(expected) or final.read_bytes() != expected:
        raise Fault("output_mismatch")
