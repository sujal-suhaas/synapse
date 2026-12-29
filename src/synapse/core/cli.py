"""Offline diagnostic entry point. Import no optional native package by default."""

from __future__ import annotations

import argparse
import json
import platform
import sqlite3
import struct
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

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
    serve = commands.add_parser("console", help="launch the local command center")
    serve.add_argument("--port", type=int, default=8765)
    catalog = commands.add_parser("catalog", help="back up or verify a separate catalog restore")
    catalog.add_argument("operation", choices=("backup", "restore-check"))
    catalog.add_argument("backup_id", nargs="?")
    commands.add_parser("doctor", help="check the interpreter and CPU control without loading CUDA")
    commands.add_parser(
        "profile", help="check a fresh inventory JSON from stdin at the project root"
    )
    qualify_cmd = commands.add_parser(
        "qualify", help="test optional tensor arithmetic and gradients"
    )
    qualify_cmd.add_argument("--device", choices=("cpu", "cuda"), required=True)
    bench_cmd = commands.add_parser("benchmark", help="time a bounded synthetic workload")
    bench_cmd.add_argument("--device", choices=("cpu", "cuda"), required=True)
    bench_cmd.add_argument("--mode", choices=("sweep", "pressure", "sustained"), default="sweep")
    bench_cmd.add_argument(
        "--batch",
        type=int,
        choices=(1, 8, 16, 32),
        help="required only in sustained mode (600 seconds)",
    )
    args = parser.parse_args(argv)
    if args.command == "console":
        try:
            from synapse.api.launcher import launch
        except ImportError:
            print("The console needs the development profile.", file=sys.stderr)
            return 2
        return launch(Path.cwd(), args.port)
    if args.command == "catalog":
        from synapse.storage.recovery import maintenance

        return maintenance(Path.cwd(), args.operation, args.backup_id)
    if args.command == "benchmark":
        from synapse.monitoring.benchmark import benchmark

        status, report = benchmark(Path.cwd(), args.device, args.mode, args.batch)
        print(json.dumps(report, indent=2, allow_nan=False))
        return status
    if args.command == "qualify":
        from synapse.monitoring.qualification import qualify

        status, report = qualify(args.device, Path.cwd())
        print(json.dumps(report, indent=2, allow_nan=False))
        return status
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
