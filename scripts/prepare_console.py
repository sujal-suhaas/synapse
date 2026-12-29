"""Review the frontend lock. On Windows install in a managed project directory."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

from synapse.core.jobs.domain import Fault
from synapse.core.resources import Profile, Refused, Request, Reservations, usage
from synapse.storage.files import directory, inspect_file


def check(frontend: Path) -> int:
    manifest = json.loads((frontend / "package.json").read_text(encoding="utf8"))
    lock = json.loads((frontend / "package-lock.json").read_text(encoding="utf8"))
    packages = lock["packages"]
    if (
        lock["lockfileVersion"] != 3
        or manifest["private"] is not True
        or packages[""]["engines"] != manifest["engines"]
        or lock["version"] != manifest["version"]
        or lock["name"] != manifest["name"]
    ):
        raise Refused("expected a private package and npm lock version 3")
    for section in ("dependencies", "devDependencies"):
        if packages[""][section] != manifest[section]:
            raise Refused("the package manifest and lock differ")
        for name, version in manifest[section].items():
            if (
                not re.fullmatch(r"\d+\.\d+\.\d+", version)
                or packages["node_modules/" + name]["version"] != version
            ):
                raise Refused("unverified direct dependency")
    for name, entry in packages.items():
        if not name:
            continue
        url = urlsplit(entry.get("resolved", ""))
        if (
            not name.startswith("node_modules/")
            or "\\" in name
            or "" in name.split("/")
            or ".." in name.split("/")
            or url.scheme != "https"
            or url.netloc != "registry.npmjs.org"
            or url.query
            or url.fragment
            or not url.path.endswith(".tgz")
            or not re.fullmatch(r"sha512-[a-zA-Z0-9+/]{86}==", entry.get("integrity", ""))
        ):
            raise Refused("unexpected npm package or source")
    return len(packages) - 1


def prepare(root: Path, offline: bool) -> None:
    if sys.platform != "win32":
        raise Refused("use the locked npm CI procedure on non-Windows hosts")
    frontend = directory(root, "frontend", create=False)
    limits = Profile.load(root / "configs/hardware/laptop.json")
    book = Reservations(root, limits)
    target = frontend / "node_modules"
    marker = target / ".synapse-console"
    if os.path.lexists(target):
        directory(frontend, "node_modules", create=False)
        if (
            not marker.is_file()
            or inspect_file(marker, limit=32) != len(b"synapse-v1")
            or (marker.read_bytes() != b"synapse-v1")
        ):
            raise Refused("preserve the existing unrecognized frontend installation")
    if os.path.lexists(frontend / ".npmrc"):
        raise Refused("review local npm settings in a clean checkout")
    node = shutil.which("node.exe")
    if not node:
        raise Refused("Node is missing")
    cli = Path(node).parent / "node_modules/npm/bin/npm-cli.js"
    if not cli.is_file():
        raise Refused("npm is missing from the selected Node installation")
    if (
        subprocess.check_output([node, "--version"], text=True).strip()
        != "v" + (frontend / ".node-version").read_text(encoding="ascii").strip()
    ):
        raise Refused("select the pinned Node runtime")
    manager = json.loads((frontend / "package.json").read_text(encoding="utf8"))["packageManager"]
    if (
        "npm@"
        + subprocess.check_output([node, str(cli), "--version"], text=True, cwd=frontend).strip()
        != manager
    ):
        raise Refused("select the pinned npm runtime")
    token, _ = book.reserve(Request("dependencies", 600_000_000))
    try:
        cache = directory(root, ".runtime", "install", "npm")
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("NPM_", "NODE_"))}
        args = [
            node,
            str(cli),
            "--prefix",
            str(frontend),
            "--cache",
            str(cache),
            "--userconfig",
            str(cache / "empty.npmrc"),
            "--no-update-notifier",
            "--registry=https://registry.npmjs.org/",
            "--ignore-scripts",
            "--no-audit",
            "--no-fund",
            "--strict-peer-deps",
            "--engine-strict",
        ]
        if offline:
            args.append("--offline")
        subprocess.run([*args, "ci"], cwd=frontend, env=env, check=True)
        marker.write_bytes(b"synapse-v1")
    finally:
        if usage(root, "dependencies") > limits.limits["dependencies"]:
            raise Refused("dependency usage needs review")
        book.release(token)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--install", action="store_true")
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    root = Path.cwd().resolve()
    try:
        total = check(directory(root, "frontend", create=False))
        print(f"Reviewed {total} registry packages with integrity pins.")
        if args.install:
            prepare(root, args.offline)
    except (Fault, OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        print(
            str(exc) if isinstance(exc, Refused) else "Check the frontend lock, tools and budget.",
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
