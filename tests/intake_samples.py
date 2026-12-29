"""Generated record envelopes only. No gameplay, map assets or external downloads."""

import zipfile
from io import BytesIO


def number(value: int) -> bytes:
    data = bytearray()
    while value > 127:
        data.append((value & 127) | 128)
        value >>= 7
    data.append(value)
    return bytes(data)


def field(index: int, value: bytes) -> bytes:
    return number(index * 8 + 2) + number(len(value)) + value


def demo(
    map_name: bytes = b"de_mirage",
    *,
    game: bytes = b"csgo",
    payload: bytes = b"generated",
    stamp: bytes = b"PBDEMS2\0",
    extra: bytes = b"",
) -> bytes:
    header = (
        field(1, stamp)
        + b"\x10"
        + number(14000)
        + field(3, b"private-server-canary")
        + field(5, map_name)
        + field(14, game)
        + extra
    )
    frames = b"\x01" + number(0xFFFFFFFF) + number(len(header)) + header + payload
    return (
        b"PBDEMS2\0"
        + (16 + len(frames)).to_bytes(4, "little")
        + bytes(4)
        + frames
        + b"\x02\x00\x02\x10\x01"
    )


def bundle(
    files: dict[str | zipfile.ZipInfo, bytes], compression: int = zipfile.ZIP_DEFLATED
) -> bytes:
    data = BytesIO()
    with zipfile.ZipFile(data, mode="w", compression=compression) as archive:
        for name, value in files.items():
            archive.writestr(name, value)
    return data.getvalue()
