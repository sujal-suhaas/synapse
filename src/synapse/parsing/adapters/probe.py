"""Run as an isolated interpreter script. No external input path or catalog access."""

from __future__ import annotations

import json
import struct
import sys
from importlib import import_module
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory
from time import process_time_ns

VERSIONS = {"awpy": "3.7.0", "demoparser2": "0.42.2"}


def fixture() -> bytes:
    """One generated header, sync at zero, stop at tick 64 and one file-info record."""
    header = (
        b"\x0a\x08PBDEMS2\0\x10\xb0\x6d"  # patch 14000
        b"\x2a\x07de_grid\x32\x04csgo\x68\x91\x4e\x72\x04csgo"
    )
    frames = b"\x01\xff\xff\xff\xff\x0f" + bytes([len(header)]) + header + b"\x03\0\0\0\x40\0"
    footer = b"\x02\x40\x09\x0d" + struct.pack("<f", 1.0) + b"\x10\x40\x18\x01"
    return b"PBDEMS2\0" + struct.pack("<II", 16 + len(frames), 0) + frames + footer


def run(name: str) -> None:
    if name not in VERSIONS or version(name) != VERSIONS[name]:
        raise ValueError("unsupported_reader")
    with TemporaryDirectory(dir=Path.cwd()) as tmp:
        path = Path(tmp) / "grid.dem"
        data = fixture()
        with path.open("xb") as f:
            f.write(data)
        package = import_module(name)
        if name == "awpy":
            parser = package.Demo(str(path))
            header = parser.header
            ticks = parser.ticks
        else:
            parser = package.DemoParser(str(path))
            header = parser.parse_header()
            ticks = parser.parse_ticks
        if header.get("map_name") != "de_grid" or header.get("game_directory") != "csgo":
            raise ValueError("header_disagreement")
        reason = None
        try:
            ticks(["X", "Y", "Z"])
        except Exception as exc:
            expected = {
                "awpy": "flattened serializers",
                "demoparser2": "ClassMapperNotFoundFirstPass",
            }
            if expected[name] not in str(exc):
                raise
            reason = "missing_serializers" if name == "awpy" else "missing_class_mapper"
        if reason is None or path.read_bytes() != data:
            raise ValueError("unexpected_parser_result")
        values = {
            k: header.get(k)
            for k in (
                "map_name",
                "game_directory",
                "build_num",
                "patch_version",
                "playback_ticks",
                "playback_time",
            )
        }
        if values["patch_version"] is not None:
            values["patch_version"] = int(values["patch_version"])
        expected_fields = {
            "awpy": (10001, None, 64, 1.0),
            "demoparser2": (None, 14000, None, None),
        }
        if (
            tuple(
                values[k] for k in ("build_num", "patch_version", "playback_ticks", "playback_time")
            )
            != expected_fields[name]
        ):
            raise ValueError("header_coverage_changed")
        print(
            json.dumps(
                {
                    "reader": name,
                    "version": version(name),
                    "header": values,
                    "xyz": reason,
                    "cpu_ns": process_time_ns(),
                    "input_bytes": len(data),
                },
                allow_nan=False,
            )
        )


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in VERSIONS or not sys.flags.isolated:
        raise SystemExit("Use scripts/check_parsers.py")
    run(sys.argv[1])
