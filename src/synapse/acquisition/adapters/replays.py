"""Stage approved local replay packages without using member names as destinations."""

from __future__ import annotations

import hashlib
import os
import re
import subprocess
import sys
import tempfile
import time
import zlib
from collections.abc import Generator, Iterator
from contextlib import closing
from pathlib import Path
from threading import Timer
from typing import BinaryIO

from synapse.acquisition.archive import Member, chunks, members
from synapse.acquisition.header import read_header
from synapse.acquisition.limits import LIMITS
from synapse.acquisition.selection import safe_part
from synapse.core.jobs.domain import Fault
from synapse.core.resources import Request, Reservations, _check_path
from synapse.storage.files import directory, inspect_file

# Authenticode-verified UnRAR 7.23 x64. The executable stays on the operator's machine.
UNRAR_SHA256 = "0d3715001790f0fd18d3e850f947b540530b2d2deb9a2e6a9e84f2ed7b234235"


def _check(deadline: float) -> None:
    if time.monotonic() >= deadline:
        raise Fault("time_limit")


def _reader() -> Path:
    if sys.platform != "win32" or not os.environ.get("ProgramFiles"):
        raise Fault("unrar_unavailable")
    path = Path(os.environ["ProgramFiles"]) / "WinRAR" / "UnRAR.exe"
    if not path.is_absolute() or not path.is_file():
        raise Fault("unrar_unavailable")
    inspect_file(path, limit=8 * 1024**2)
    if hashlib.sha256(path.read_bytes()).hexdigest() != UNRAR_SHA256:
        raise Fault("unreviewed_unrar")
    return path


def _pipe(folder: Path, deadline: float, limit: int, name: str | None = None) -> Generator[bytes]:
    """Only print bytes. No archive entry is ever extracted by the child."""
    _check(deadline)
    args = [
        str(_reader()),
        "lt" if name is None else "p",
        "-cfg-",
        "-@-",
        "-p-",
        "-c-",
        "-ierr" if name else "-idc",
        "--",
        "source.rar",
    ]
    if name:
        args.append(name)
    with subprocess.Popen(
        args,
        cwd=folder,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    ) as child:
        assert child.stdout is not None
        timer = Timer(max(0, deadline - time.monotonic()), child.kill)
        timer.start()
        try:
            while data := child.stdout.read(min(limit + 1, LIMITS.chunk)):
                _check(deadline)
                limit -= len(data)
                if limit < 0:
                    raise Fault("expansion_limit")
                yield data
            if child.wait() != 0:
                raise Fault("rar_reader_failed")
            _check(deadline)
        finally:
            timer.cancel()
            if child.poll() is None:
                child.kill()


def _listing(data: bytes) -> list[tuple[Member, str]]:
    """Accept only the reviewed English technical listing for simple RAR5 files."""
    try:
        text = data.decode("ascii").replace("\r", "")
    except UnicodeError:
        raise Fault("unsupported_rar") from None
    header, *records = re.split(r"(?m)^ +Name: ", text)
    if "Details: RAR 5\n" not in header or not 1 <= len(records) <= LIMITS.members:
        raise Fault("unsupported_rar")
    seen = set()
    result = []
    for index, record in enumerate(records):
        name, *lines = record.splitlines()
        if (
            not re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9._ ()-]*\.[dD][eE][mM]", name)
            or not safe_part(name)
            or name.lower() in seen
        ):
            raise Fault("unsafe_rar_member")
        seen.add(name.lower())
        fields = {}
        for line in lines:
            if not line.strip():
                continue
            key, sep, value = line.strip().partition(": ")
            if (
                not sep
                or key in fields
                or key
                not in {
                    "Type",
                    "Size",
                    "Packed size",
                    "Ratio",
                    "Modified",
                    "Attributes",
                    "CRC32",
                    "Host OS",
                    "Compression",
                }
            ):
                raise Fault("unsupported_rar")
            fields[key] = value
        if (
            fields.get("Type") != "File"
            or not re.fullmatch("[0-9A-F]{8}", fields.get("CRC32", ""))
            or not all(
                re.fullmatch("[0-9]{1,10}", fields.get(k, "")) for k in ("Size", "Packed size")
            )
        ):
            raise Fault("unsupported_rar")
        size, packed = int(fields["Size"]), int(fields["Packed size"])
        dictionary = re.fullmatch(
            r"RAR 5\.0\(v50\) -m[0-5] -md=(\d{1,6})([km])", fields.get("Compression", "")
        )
        if not dictionary or int(dictionary[1]) * (1024 if dictionary[2] == "m" else 1) > 262144:
            raise Fault("unsupported_rar_dictionary")
        if not 0 < size <= min(LIMITS.member_bytes, packed * LIMITS.ratio):
            raise Fault("expansion_limit")
        result.append((Member(index, size, compressed=packed, crc=int(fields["CRC32"], 16)), name))
    return result


def _stage(blocks: Iterator[bytes], path: Path, member: Member) -> str:
    digest = hashlib.sha256()
    crc = 0
    count = 0
    with path.open("xb") as dest:
        for data in blocks:
            count += len(data)
            if count > member.size:
                raise Fault("expansion_limit")
            crc = zlib.crc32(data, crc)
            digest.update(data)
            dest.write(data)
        dest.flush()
        os.fsync(dest.fileno())
    if count != member.size or (member.index >= 0 and crc != member.crc):
        raise Fault("damaged_member")
    with path.open("rb") as check:
        read_header(check, count)
        check.seek(0)
        if hashlib.file_digest(check, "sha256").digest() != digest.digest():
            raise Fault("output_mismatch")
    return digest.hexdigest()


def _items(
    src: BinaryIO, folder: Path, suffix: str, size: int, deadline: float
) -> list[tuple[Member, str | None]]:
    if suffix == ".zip":
        items = members(src, size, LIMITS)
        if not items or any(m.reason for m in items):
            raise Fault("unsupported_zip_member")
        return [(m, None) for m in items]
    if suffix == ".dem":
        if not 0 < size <= LIMITS.member_bytes:
            raise Fault("member_size")
        return [(Member(-1, size, compressed=size), None)]
    if suffix != ".rar" or src.read(8) != b"Rar!\x1a\x07\x01\x00":
        raise Fault("unsupported_package")
    src.seek(0)
    with (folder / "source.rar").open("xb") as copy:
        left = size
        while left:
            _check(deadline)
            data = src.read(min(left, LIMITS.chunk))
            if not data:
                raise Fault("truncated_input")
            copy.write(data)
            left -= len(data)
    return [(m, n) for m, n in _listing(b"".join(_pipe(folder, deadline, LIMITS.central_bytes)))]


def prepare(book: Reservations, source: Path, replays: Path | None = None) -> tuple[int, int]:
    """One package per transaction. Repeated content is verified and skipped."""
    added, _, count = _prepare(book, source, replays, None)
    return added, count - added


def prepare_member(book: Reservations, source: Path, name: str, archive_digest: str) -> str:
    """Publish one exact RAR member after checking the entire directory and archive."""
    if source.suffix.lower() != ".rar" or not name:
        raise Fault("unsupported_package")
    _, digests, _ = _prepare(book, source, None, (name, archive_digest))
    (digest,) = digests
    return digest


def _prepare(
    book: Reservations, source: Path, replays: Path | None, selection: tuple[str, str] | None
) -> tuple[int, tuple[str, ...], int]:
    root = book.root
    if not source.is_absolute():
        source = source.absolute()
    if (
        source.anchor.startswith(("\\\\", "//"))
        or ".." in source.parts
        or not safe_part(source.name)
    ):
        raise Fault("unsafe_location")
    for parent in reversed(source.parents):
        _check_path(parent, source.parent.stat().st_dev)
    size = inspect_file(source, limit=LIMITS.archive_bytes)
    suffix = source.suffix.lower()
    if suffix not in {".dem", ".zip", ".rar"}:
        raise Fault("unsupported_package")
    if replays is None:
        dest = directory(root, "demos", "inbox")
    else:
        dest = replays.absolute()
        if (
            dest.anchor.startswith(("\\\\", "//"))
            or ".." in dest.parts
            or dest.name.lower() != "replays"
            or dest.parent.name.lower() != "csgo"
            or not dest.is_dir()
        ):
            raise Fault("expected_csgo_replays")
        for parent in (*reversed(dest.parents), dest):
            _check_path(parent, root.stat().st_dev)
    scratch = directory(root, ".runtime", "diagnostics", "replay-staging")
    deadline = time.monotonic() + LIMITS.item_seconds
    token, _ = book.reserve(
        Request("temporary", size if suffix == ".rar" else 4096), exclusive=True
    )
    try:
        with tempfile.TemporaryDirectory(dir=scratch) as tmp, source.open("rb") as src:
            if not os.path.samestat(os.fstat(src.fileno()), source.lstat()):
                raise Fault("changed_input")
            folder = Path(tmp)
            items = _items(src, folder, suffix, size, deadline)
            total = sum(m.size for m, _ in items)
            if not 0 < total <= LIMITS.batch_bytes:
                raise Fault("batch_limit")
            if selection is not None:
                target, expected = selection
                with (folder / "source.rar").open("rb") as archive:
                    if hashlib.file_digest(archive, "sha256").hexdigest() != expected:
                        raise Fault("changed_input")
                items = [(m, n) for m, n in items if n == target]
                if len(items) != 1:
                    raise Fault("missing_member")
                total = items[0][0].size
            hold, _ = book.reserve(Request("demos", total), exclusive=True)
            try:
                ready: dict[str, Path] = {}
                for i, (m, name) in enumerate(items):
                    _check(deadline)
                    path = folder / f"{i}.part"
                    if name:
                        with closing(_pipe(folder, deadline, m.size, name)) as stream:
                            sha = _stage(stream, path, m)
                    else:
                        sha = _stage(chunks(src, m, LIMITS, lambda: _check(deadline)), path, m)
                    ready[sha] = path
                added = 0
                for sha, part in ready.items():
                    final = dest / f"synapse-{sha}.dem"
                    if os.path.lexists(final):
                        inspect_file(final, limit=LIMITS.member_bytes)
                        with final.open("rb") as existing:
                            if hashlib.file_digest(existing, "sha256").hexdigest() != sha:
                                raise Fault("name_conflict")
                        continue
                    if sys.platform == "win32":
                        part.rename(final)
                    else:
                        os.link(part, final)
                        part.unlink()
                    added += 1
                return added, tuple(ready), len(items)
            finally:
                book.release(hold)
    finally:
        book.release(token)
