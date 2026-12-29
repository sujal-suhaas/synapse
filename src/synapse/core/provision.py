"""Windows-only project setup. Run from this checkout with a trusted bootstrap Python."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

from .profile import fresh_inventory, local_capacity, local_selection
from .resources import Profile, Refused, Request, Reservations, usage

PIN = "0.14.0"
RUNTIME = "cpython-3.12.16-windows-x86_64-none"
# Environment, conservative incremental reservation and uv arguments.
PROFILES = {
    "dev": (".venv", 1_500_000_000, ["--group", "dev"]),
    "cpu": (".venv-cpu", 1_500_000_000, ["--extra", "cpu"]),
    "cuda": (".venv-cuda", 11_000_000_000, ["--extra", "cuda"]),
}


def _run(args: list[str], env: dict[str, str]) -> None:
    subprocess.run(args, check=True, env=env)


def _preflight(root: Path) -> Profile:
    if sys.platform != "win32" or sys.maxsize <= 2**32 or sys.version_info < (3, 12):
        raise Refused("setup needs a Windows x64 bootstrap Python 3.12 or newer")
    if not local_capacity(root, fresh_inventory(root)).fits_full_plan:
        raise Refused("review the local capacity before provisioning")
    return Profile.load(root / "configs/hardware/laptop.json")


def _environment(root: Path, venv: str) -> dict[str, str]:
    install = root / ".runtime/install"
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.upper().startswith(("UV_", "PIP_", "PYTHON", "VIRTUAL_ENV", "CONDA_"))
    }
    env.update(
        UV_PROJECT_ENVIRONMENT=str(root / venv),
        UV_CACHE_DIR=str(root / ".uv-cache"),
        UV_PYTHON_INSTALL_DIR=str(install / "python"),
        UV_PYTHON_BIN_DIR=str(install / "bin"),
        UV_PYTHON_DOWNLOADS="never",
        UV_NO_PROGRESS="1",
        UV_LINK_MODE="hardlink",
        UV_CONCURRENT_DOWNLOADS="4",
        UV_CONCURRENT_INSTALLS="2",
        UV_HTTP_TIMEOUT="180",
        TEMP=str(install / "tmp"),
        TMP=str(install / "tmp"),
        PYTHONDONTWRITEBYTECODE="1",
    )
    return env


def _bootstrap(env: dict[str, str], install: Path, offline: bool) -> tuple[str, str]:
    uv = install / "bootstrap/bin/uv.exe"
    python = install / "python" / RUNTIME / "python.exe"
    if offline and not (uv.is_file() and python.is_file()):
        raise Refused("offline setup needs a previously installed local uv and Python")
    if not uv.is_file():
        _run(
            [
                "uv.exe",
                "pip",
                "install",
                "--no-config",
                "--target",
                str(install / "bootstrap"),
                "--python",
                sys.executable,
                "--index-url",
                "https://pypi.org/simple",
                "--only-binary",
                ":all:",
                "--require-hashes",
                "--no-deps",
                "-r",
                "scripts/uv-bootstrap.txt",
            ],
            env,
        )
    tool = subprocess.run([str(uv), "--version"], capture_output=True, check=True, env=env)
    if tool.stdout.split()[:2] != [b"uv", PIN.encode()]:
        raise Refused("wrong version of local uv")
    if not python.is_file():
        _run(
            [str(uv), "python", "install", "--no-registry", "--no-bin", "--no-config", RUNTIME],
            {**env, "UV_PYTHON_DOWNLOADS": "manual"},
        )
    return str(uv), str(python)


def _current(
    install: Path, env: dict[str, str], options: list[str], *, dependencies_only: bool = False
) -> bool:
    """Check an owned environment locally before reserving for an entire reinstall."""
    uv, python = _bootstrap(env, install, offline=True)
    checks = ["--no-install-project", "--inexact"] if dependencies_only else []
    result = subprocess.run(
        [uv, "sync", "--locked", "--check", "--offline", "--python", python, *options, *checks],
        env=env,
        capture_output=True,
    )
    return result.returncode == 0


def provision(root: Path, name: str, offline: bool) -> None:
    limits = _preflight(root)
    if name == "cuda" and local_selection(root)["device"] == "cpu":
        raise Refused("select a verified NVIDIA device before provisioning CUDA")
    venv, estimate, options = PROFILES[name]
    env = _environment(root, venv)
    install = root / ".runtime/install"
    marker = root / venv / ".synapse-profile"
    if (root / venv).exists() and (
        not marker.is_file() or marker.read_text(encoding="ascii").strip() != name
    ):
        raise Refused("unmanaged environment detected; use a separate checkout")
    doctor = [str(root / venv / "Scripts/synapse.exe"), "doctor"]
    if marker.is_file() and _current(install, env, options):
        _run(doctor, env)
        print("Locked environment already current.")
        return
    # An edited project manifest can stale only the editable package. If all required
    # dependencies are already present, budget for metadata and local cache writes.
    # The actual sync stays exact and offline, including verification of the lock.
    if marker.is_file() and offline and _current(install, env, options, dependencies_only=True):
        estimate = 128 * 1024**2
    book = Reservations(root, limits)
    token, _ = book.reserve(Request("dependencies", estimate))
    try:
        Path(env["TEMP"]).mkdir(exist_ok=True, parents=True)
        if offline:
            env["UV_OFFLINE"] = "1"
        uv, python = _bootstrap(env, install, offline)
        _run([uv, "sync", "--locked", "--python", python, *options], env)
        marker.write_text(name + "\n", encoding="ascii")
        _run(doctor, env)
    finally:
        # subprocess.run has stopped its child. Retain the hold on failed accounting.
        actual = usage(root, "dependencies")
        if actual > limits.limits["dependencies"]:
            raise Refused("dependency budget exceeded; review the hold before any further work")
        book.release(token)
        print(f"Managed dependency bytes: {actual}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=PROFILES)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    try:
        provision(Path.cwd(), args.name, args.offline)
    except Refused as error:
        print(f"Setup refused: {error}", file=sys.stderr)
        return 2
    except (OSError, subprocess.SubprocessError, UnicodeError, json.JSONDecodeError):
        print("Setup failed. Check the local tools, network, profile and lock.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
