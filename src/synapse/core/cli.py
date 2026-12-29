"""Offline diagnostic entry point. Import no optional native package by default."""

from __future__ import annotations

import argparse
import json
import platform
import sqlite3
import struct
import sys
from importlib.metadata import PackageNotFoundError, version

from .profile import main as check_profile


def distribution(name: str) -> str | None:
    try:
        return version(name)
    except PackageNotFoundError:
        return None


def inspect_cpu() -> dict[str, object]:
    """A deterministic arithmetic and serialization control before tensor packages."""
    # Constant horizontal velocity in a synthetic half-second window.
    endpoint = (12.0 + 0.5 * 4.0, -2.0 + 0.5 * 6.0)
    bits = struct.calcsize("P") * 8
    python_supported = (
        platform.python_implementation() == "CPython"
        and (3, 12, 16) <= sys.version_info[:3] < (3, 13, 0)
        and bits == 64
    )
    arithmetic = json.loads(json.dumps(endpoint)) == [14.0, 1.0]
    return {
        "schema": 1,
        "status": "ok" if python_supported and arithmetic else "unsupported",
        "version": distribution("synapse-offline"),
        "python": platform.python_version(),
        "bits": bits,
        "architecture": platform.machine(),
        "sqlite": sqlite3.sqlite_version,
        "cpu_control": arithmetic,
        "torch_distribution": distribution("torch"),
        "accelerator": "not_probed",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="synapse", description="Offline SYNAPSE diagnostics")
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s " + (distribution("synapse-offline") or "source"),
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor", help="check the interpreter and CPU control without loading CUDA")
    commands.add_parser(
        "profile", help="check a fresh inventory JSON from stdin at the project root"
    )
    args = parser.parse_args(argv)
    if args.command == "profile":
        return check_profile()
    result = inspect_cpu()
    print(json.dumps(result, indent=2))
    if result["torch_distribution"] is None:
        print(
            "Optional PyTorch profile absent. Base CPU diagnostics remain available.",
            file=sys.stderr,
        )
    return 0 if result["status"] == "ok" else 2


if __name__ == "__main__":
    raise SystemExit(main())
