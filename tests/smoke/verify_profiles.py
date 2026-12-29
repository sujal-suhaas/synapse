"""Manual Windows integration check. A CPU-only run cannot qualify CUDA."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

from synapse.monitoring.qualification import checked_error

ROOT = Path(__file__).resolve().parents[2]


def inspect(
    folder: str, device: str, *, reason: str | None = None, hide_gpu: bool = False
) -> dict[str, Any]:
    executable = ROOT / folder / "Scripts/synapse.exe"
    if not executable.is_file():
        raise RuntimeError(f"{folder} is missing. Provision this profile first.")
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    if hide_gpu:
        env["CUDA_VISIBLE_DEVICES"] = "-1"
    try:
        call = subprocess.run(
            [str(executable), "qualify", "--device", device],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            timeout=120,
        )
        result = json.loads(call.stdout)
    except (OSError, subprocess.SubprocessError, json.JSONDecodeError):
        raise RuntimeError(f"{folder} could not return a diagnostic") from None
    if reason:
        if (
            call.returncode != 2
            or result.get("status") != "unavailable"
            or result.get("reason") != reason
        ):
            raise RuntimeError(f"{folder} failed the {reason} negative control")
    else:
        if call.returncode or result.get("status") != "passed":
            raise RuntimeError(f"{folder} failed. Run the selected profile's qualify command.")
        if result["device"].split(":")[0] != device:
            raise RuntimeError("device fallback is not permitted")
        checked_error(tuple(result["values"]))
    return result


def verify(cuda: bool) -> dict[str, Any]:
    inspect(".venv", "cpu", reason="optional_profile_missing")
    inspect(".venv-cpu", "cuda", reason="cpu_only_build")
    cpu = inspect(".venv-cpu", "cpu")
    if cpu["torch"] != "2.16.0+cpu" or cpu["cuda_runtime"] is not None:
        raise RuntimeError("CPU build mismatch")
    summary: dict[str, Any] = {
        "cpu": cpu["torch"],
        "cpu_checked": cpu["values_checked"],
        "cpu_max_absolute_error": cpu["max_absolute_error"],
        "cuda": "not_requested",
    }
    if cuda:
        inspect(".venv-cuda", "cuda", reason="cuda_unavailable", hide_gpu=True)
        gpu = inspect(".venv-cuda", "cuda")
        if gpu["torch"] != "2.16.0+cu134" or gpu["cuda_runtime"] != "13.4":
            raise RuntimeError("CUDA build mismatch")
        difference = checked_error(tuple(gpu["values"]), tuple(cpu["values"]))
        summary.update(
            cuda=gpu["torch"],
            cuda_runtime=gpu["cuda_runtime"],
            cuda_checked=gpu["values_checked"],
            model=gpu["model"],
            capability=gpu["capability"],
            framework_bytes=gpu["framework_bytes"],
            cuda_max_absolute_error=gpu["max_absolute_error"],
            max_difference_between_wheels=difference,
            hidden_device="refused",
            captured_utc=gpu["captured_utc"],
        )
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cuda", action="store_true", help="include hidden and real GPU checks")
    try:
        print(json.dumps(verify(parser.parse_args().cuda), indent=2, allow_nan=False))
    except (RuntimeError, ArithmeticError) as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1) from None
