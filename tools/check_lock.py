"""Rebuild a clean base checkout offline, then reject drift without modifying the source."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    managed = root / ".runtime/install"
    tool = managed / "bootstrap/bin/uv.exe"
    uv = str(tool) if tool.is_file() else "uv"
    parent = managed / "tmp"
    parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=parent, prefix="lock-check-") as scratch:
        tree = Path(scratch)
        for name in ("pyproject.toml", "README.md", "uv.lock", ".python-version"):
            shutil.copyfile(root / name, tree / name)
        shutil.copytree(root / "src", tree / "src", ignore=shutil.ignore_patterns("__pycache__"))
        env = {k: v for k, v in os.environ.items() if not k.startswith(("UV_", "VIRTUAL_ENV"))}
        env.update(
            UV_OFFLINE="1",
            UV_PYTHON_DOWNLOADS="never",
            UV_CACHE_DIR=str(root / ".uv-cache"),
            UV_PROJECT_ENVIRONMENT=str(tree / ".venv"),
            UV_LINK_MODE="hardlink",
            PYTHONDONTWRITEBYTECODE="1",
        )
        subprocess.run(
            [uv, "sync", "--offline", "--locked", "--python", sys._base_executable],
            cwd=tree,
            check=True,
            env=env,
        )
        cli = tree / (".venv/Scripts/synapse.exe" if os.name == "nt" else ".venv/bin/synapse")
        for arg in ("--help", "--version", "doctor"):
            run = subprocess.run(
                [str(cli), arg],
                cwd=tree,
                check=True,
                capture_output=True,
                env=env,
                text=True,
            )
            if arg == "doctor":
                report = json.loads(run.stdout)
                if report["status"] != "ok" or report["torch_distribution"] is not None:
                    raise RuntimeError(
                        "clean base diagnostic failed or imported an optional profile"
                    )
        manifest = tree / "pyproject.toml"
        original = manifest.read_text(encoding="utf-8")
        lines = original.splitlines()
        # Use a package already present in the cached dev graph. A version-only edit
        # can leave the dependency set unchanged and pass a fast lock check.
        index = lines.index("dependencies = []")
        lines[index] = 'dependencies = ["typing-extensions==4.16.0"]'
        check = [uv, "lock", "--offline", "--check", "--python", sys._base_executable]
        # Reproduce cold CI resolution without sharing pending application downloads.
        env["UV_CACHE_DIR"] = str(tree / "empty-index")
        subprocess.run(check, cwd=tree, env=env, check=True)
        manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")
        drift = subprocess.run(check, cwd=tree, env=env, capture_output=True, text=True)
        if drift.returncode == 0:
            raise RuntimeError("the stale lock was accepted after changing a dependency")
        diagnostic = (drift.stderr + drift.stdout).lower()
        # CI has cached wheels, but uv may need new index metadata to re-resolve
        # the changed graph. The identical valid manifest must pass on both sides.
        if "not found in the cache" in diagnostic and "resolving dependencies" in diagnostic:
            print("Changed dependency required uncached metadata and was refused offline.")
        elif "lockfile" in diagnostic and "update" in diagnostic:
            print("Changed dependency required a lockfile update and was refused.")
        else:
            raise RuntimeError(f"lock test returned an unrelated error (exit {drift.returncode})")
        if (tree / "uv.lock").read_bytes() != (root / "uv.lock").read_bytes():
            raise RuntimeError("lock check modified the test lock")
        manifest.write_text(original, encoding="utf-8")
        subprocess.run(check, cwd=tree, env=env, check=True)
    print("Offline clean install, help, version, CPU diagnostic, lock drift and recovery passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
