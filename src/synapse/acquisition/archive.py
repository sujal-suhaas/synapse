"""Small classic ZIPs only. Member names are validated but never used as destinations."""

from __future__ import annotations

import stat
import struct
import unicodedata
import zipfile
import zlib
from collections import Counter
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from typing import BinaryIO

from synapse.core.jobs.domain import Fault

from .limits import Limits
from .selection import safe_part

ZIP_ERRORS = (
    zipfile.BadZipFile,
    zipfile.LargeZipFile,
    zlib.error,
    struct.error,
    UnicodeError,
    NotImplementedError,
    ValueError,
    EOFError,
    OverflowError,
)


@dataclass(frozen=True)
class Member:
    index: int
    size: int
    offset: int = 0
    compressed: int = 0
    method: int = 0
    crc: int = 0
    reason: str | None = None


def _directory(stream: BinaryIO, size: int, limits: Limits) -> int:
    """Bound the central directory before ZipFile creates any objects."""
    if size < 22 or size > limits.archive_bytes:
        raise Fault("archive_size")
    stream.seek(0)
    if stream.read(4) not in (b"PK\x03\x04", b"PK\x05\x06"):
        raise Fault("invalid_zip")
    stream.seek(-min(size, 65557), 2)
    tail = stream.read(65557)
    pos = tail.rfind(b"PK\x05\x06")
    if pos < 0 or pos + 22 > len(tail):
        raise Fault("invalid_zip")
    disk, start, here, total, length, offset, comment = struct.unpack_from("<4H2IH", tail, pos + 4)
    if disk or start or here != total:
        raise Fault("multi_volume")
    if pos + 22 + comment != len(tail):
        raise Fault("invalid_zip")
    if (
        total == 65535
        or offset + length != size - 22 - comment
        or pos >= 20
        and tail[pos - 20 : pos - 16] == b"PK\x06\x07"
    ):
        raise Fault("unsupported_zip_layout")
    if not total or total > limits.members or length > limits.central_bytes:
        raise Fault("archive_limit")
    stream.seek(offset)
    central = stream.read(length)
    at = 0
    for _ in range(total):
        if central[at : at + 4] != b"PK\x01\x02" or at + 46 > len(central):
            raise Fault("invalid_zip")
        name, extra, note, volume = struct.unpack_from("<4H", central, at + 28)
        if volume:
            raise Fault("multi_volume")
        if not 0 < name <= 1024 or extra > 4096:
            raise Fault("archive_limit")
        at += 46 + name + extra + note
    if at != len(central) or at != length:
        raise Fault("invalid_zip")
    return int(offset)


def _problem(info: zipfile.ZipInfo, conflicts: set[str], key: str, limits: Limits) -> str | None:
    value = info.orig_filename
    parts = value.removesuffix("/").split("/")
    if value != info.filename or len(parts) > limits.depth + 1 or not all(map(safe_part, parts)):
        return "unsafe_name"
    if key in conflicts:
        return "name_conflict"
    mode = stat.S_IFMT(info.external_attr >> 16)
    if info.external_attr & 0x400 or mode not in (
        0,
        stat.S_IFDIR if info.is_dir() else stat.S_IFREG,
    ):
        return "linked_input"
    if info.flag_bits & (1 | 64 | 8192):
        return "encrypted_member"
    if info.flag_bits & ~0x80E or info.compress_type not in (
        zipfile.ZIP_DEFLATED,
        zipfile.ZIP_STORED,
    ):
        return "unsupported_compression"
    if info.is_dir():
        return "invalid_zip" if info.file_size else "directory"
    if not value.lower().endswith(".dem"):
        return (
            "nested_archive"
            if value.lower().endswith((".zip", ".rar", ".7z", ".gz", ".bz2", ".zst"))
            else "unsupported_format"
        )
    if not 0 < info.file_size <= limits.member_bytes:
        return "member_size"
    if info.file_size > limits.ratio * info.compress_size:
        return "expansion_limit"
    if info.compress_type == zipfile.ZIP_STORED and info.compress_size != info.file_size:
        return "invalid_zip"
    return None


def members(stream: BinaryIO, size: int, limits: Limits) -> list[Member]:
    try:
        central = _directory(stream, size, limits)
        with zipfile.ZipFile(stream, "r", allowZip64=False) as archive:
            infos = archive.infolist()
            keys = [
                unicodedata.normalize("NFC", i.orig_filename.rstrip("/")).casefold() for i in infos
            ]
            conflicts = {k for k, count in Counter(keys).items() if count > 1}
            files = {key for key, info in zip(keys, infos, strict=True) if not info.is_dir()}
            for key in keys:
                parts = key.split("/")
                for n in range(1, len(parts)):
                    parent = "/".join(parts[:n])
                    if parent in files:
                        conflicts.update((parent, key))
            result = []
            for index, (key, info) in enumerate(zip(keys, infos, strict=True)):
                reason = _problem(info, conflicts, key, limits)
                if reason == "directory":
                    continue
                if reason is None:
                    try:
                        # Let the standard reader check local names and overlapping entries.
                        with archive.open(info, "r"):
                            start = stream.tell()
                        stream.seek(info.header_offset)
                        local = stream.read(30)
                        flags, method = struct.unpack_from("<HH", local, 6)
                        crc, packed, actual = struct.unpack_from("<III", local, 14)
                        if (
                            flags != info.flag_bits
                            or method != info.compress_type
                            or start + info.compress_size > central
                            or (
                                not flags & 8
                                and (crc, packed, actual)
                                != (info.CRC, info.compress_size, info.file_size)
                            )
                        ):
                            raise zipfile.BadZipFile()
                    except (*ZIP_ERRORS, RuntimeError):
                        reason = "invalid_zip"
                if reason:
                    result.append(Member(index, info.file_size, reason=reason))
                else:
                    result.append(
                        Member(
                            index,
                            info.file_size,
                            start,
                            info.compress_size,
                            info.compress_type,
                            info.CRC,
                        )
                    )
            if not result:
                raise Fault("empty_archive")
            return result
    except ZIP_ERRORS:
        raise Fault("invalid_zip") from None


def chunks(
    stream: BinaryIO, member: Member, limits: Limits, check: Callable[[], None]
) -> Iterator[bytes]:
    """Bound actual expansion independently of the header, including a dishonest length."""
    if member.reason:
        raise Fault(member.reason)
    stream.seek(member.offset)
    remaining = member.compressed
    crc = 0
    actual = 0
    decoder = zlib.decompressobj(-15) if member.method == zipfile.ZIP_DEFLATED else None
    try:
        while remaining or decoder and decoder.unconsumed_tail:
            check()
            if decoder and decoder.unconsumed_tail:
                data = decoder.unconsumed_tail
            else:
                data = stream.read(min(remaining, limits.chunk))
                if not data:
                    raise Fault("truncated_input")
                remaining -= len(data)
            if decoder:
                data = decoder.decompress(data, min(limits.chunk, member.size - actual + 1))
                if decoder.unused_data:
                    raise Fault("invalid_zip")
            if data:
                actual += len(data)
                if actual > member.size or actual > limits.member_bytes:
                    raise Fault("expansion_limit")
                crc = zlib.crc32(data, crc)
                yield data
    except zlib.error:
        raise Fault("damaged_member") from None
    if actual != member.size or (decoder and not decoder.eof):
        raise Fault("truncated_input")
    if member.index >= 0 and crc != member.crc:
        raise Fault("damaged_member")
