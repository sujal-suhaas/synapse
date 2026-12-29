"""Read two small Source 2 envelope records without touching packets or identities."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import BinaryIO

from synapse.core.jobs.domain import Fault

MAGIC = b"PBDEMS2\0"
HEADER_LIMIT = 64 * 1024


@dataclass(frozen=True)
class Header:
    map_name: str | None
    protocol: int | None
    build: int | None


class Cursor:
    def __init__(self, data: bytes) -> None:
        self.data = data
        self.at = 0

    def take(self, size: int) -> bytes:
        end = self.at + size
        if end > len(self.data):
            raise Fault("truncated_demo")
        value = self.data[self.at : end]
        self.at = end
        return value

    def integer(self, bits: int = 32) -> int:
        value = 0
        for shift in range(0, bits, 7):
            unit = self.take(1)[0]
            value |= (unit & 127) << shift
            if unit < 128 and value < (1 << bits):
                return value
        raise Fault("invalid_varint")

    def fields(self) -> dict[int, bytes | int]:
        result: dict[int, bytes | int] = {}
        count = 0
        while self.at < len(self.data):
            count += 1
            number, kind = divmod(self.integer(), 8)
            if not number or count > 256:
                raise Fault("invalid_header")
            value: bytes | int
            if kind == 0:
                value = self.integer(64)
            elif kind == 2:
                value = self.take(self.integer())
            elif kind in (1, 5):
                value = self.take(8 if kind == 1 else 4)
            else:
                raise Fault("invalid_header")
            if number in (1, 2, 5, 6, 13, 14):
                if number in result or kind != (0 if number in (2, 13) else 2):
                    raise Fault("invalid_header")
                result[number] = value
        return result


def _number(value: int | bytes | None) -> int | None:
    if value is None or value == 0:
        return None
    if isinstance(value, int) and 0 < value < 2**31:
        return value
    raise Fault("invalid_header")


def read_header(stream: BinaryIO, size: int) -> Header:
    stream.seek(0)
    start = stream.read(min(HEADER_LIMIT + 32, size))
    footer = int.from_bytes(start[8:12], "little")
    stream.seek(min(footer, size))
    return inspect_records(start, stream.read(16), size)


def inspect_records(start: bytes, ending: bytes, size: int) -> Header:
    head = Cursor(start)
    if head.take(8) != MAGIC:
        raise Fault("invalid_signature")
    footer = int.from_bytes(head.take(4), "little")
    head.take(4)
    if head.integer() != 1:
        raise Fault("unsupported_header")
    head.integer()
    length = head.integer()
    if not 0 < length <= HEADER_LIMIT:
        raise Fault("invalid_header")
    fields = Cursor(head.take(length)).fields()
    if fields.get(1) != MAGIC:
        raise Fault("invalid_stamp")
    directory = fields.get(6, b"")
    game = fields.get(14, b"")
    if not isinstance(directory, bytes) or not isinstance(game, bytes):
        raise Fault("invalid_header")
    leaf = directory.replace(b"\\", b"/").rstrip(b"/").split(b"/")[-1].lower()
    if (game and game.lower() != b"csgo") or (not game and leaf != b"csgo"):
        raise Fault("unsupported_game")
    name = fields.get(5)
    map_name = (
        name.decode("ascii")
        if isinstance(name, bytes) and re.fullmatch(rb"(?:de|cs|ar|dz|gd)_[a-z0-9_]{1,48}", name)
        else None
    )
    # An incomplete recording can have a plausible header and still be cut short.
    if not head.at < footer < size:
        raise Fault("invalid_footer")
    end = Cursor(ending)
    if end.integer() not in (2, 66):
        raise Fault("invalid_footer")
    end.integer()
    info_size = end.integer()
    if not 0 < info_size <= HEADER_LIMIT or footer + end.at + info_size > size:
        raise Fault("invalid_footer")
    return Header(map_name, _number(fields.get(2)), _number(fields.get(13)))
