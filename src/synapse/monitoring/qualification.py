"""Finite, independently checked FP32 arithmetic. Never load torch in the base CLI."""

from __future__ import annotations

import json
import math
import os
import subprocess
from dataclasses import dataclass
from datetime import UTC, datetime
from importlib import import_module
from pathlib import Path
from typing import Any

from synapse.core.profile import fresh_inventory, local_selection, select
from synapse.core.resources import Profile, Refused, byte_count

ABS_TOL = 1e-6
REL_TOL = 1e-5
EXPECTED = (
    -2.25,
    -2.0,
    7.75,
    -2.5,
    18.84375,
    10.5,
    -4.75,
    17.75,
    -3.0,
    2.75,
    -2.25,
    -0.8125,
    -0.40625,
    -0.71875,
    0.625,
)


class Unavailable(Exception):
    """An expected optional capability or resource is missing."""


@dataclass(frozen=True)
class Device:
    target: str
    index: int | None = None
    model: str | None = None
    framework_bytes: int | None = None
    capability: str | None = None


def checked_error(actual: tuple[float, ...], expected: tuple[float, ...] = EXPECTED) -> float:
    if len(actual) != len(expected) or not actual:
        raise ArithmeticError("shape mismatch")
    largest = 0.0
    for got, wanted in zip(actual, expected, strict=True):
        error = abs(got - wanted)
        if not math.isfinite(got) or not math.isfinite(wanted):
            raise ArithmeticError("nonfinite value")
        if error > ABS_TOL + REL_TOL * abs(wanted):
            raise ArithmeticError("out of tolerance")
        largest = max(largest, error)
    return largest


def load_torch() -> Any:
    try:
        return import_module("torch")
    except ModuleNotFoundError as exc:
        if exc.name == "torch":
            raise Unavailable("optional_profile_missing") from None
        raise Unavailable("framework_import_failed") from None
    except (ImportError, OSError, RuntimeError):
        raise Unavailable("framework_import_failed") from None


def select_device(torch: Any, requested: str, root: Path) -> Device:
    if requested == "cpu":
        return Device("cpu")
    if requested != "cuda":
        raise Unavailable("unknown_device")
    if torch.version.cuda is None:
        raise Unavailable("cpu_only_build")
    if not torch.cuda.is_available():
        raise Unavailable("cuda_unavailable")
    if "CUDA_VISIBLE_DEVICES" in os.environ:
        raise Unavailable("review_cuda_device_mapping")

    profile = Profile.load(root / "configs/hardware/laptop.json")
    inventory = fresh_inventory(root)
    selection = select(profile, inventory, local_selection(root))
    index = selection.nvidia_index
    if index is None or index >= torch.cuda.device_count():
        raise Unavailable("selected_gpu_unavailable")
    adapters: Any = inventory["adapters"]
    adapter = next(a for a in adapters if a["alias"] == selection.selected_device)
    if byte_count(adapter["available_bytes"]) < profile.gpu_headroom + 512 * 2**20:
        raise Unavailable("gpu_memory_pressure")
    if byte_count(adapter["temperature_c"]) >= 80:
        raise Unavailable("gpu_temperature")
    props = torch.cuda.get_device_properties(index)
    if (
        props.name != adapter["model"]
        or abs(props.total_memory - adapter["dedicated_bytes"]) > 256 * 2**20
    ):
        raise Unavailable("adapter_mismatch")
    capability = f"{props.major}.{props.minor}"
    return Device(f"cuda:{index}", index, adapter["model"], props.total_memory, capability)


def probe(torch: Any, target: str) -> tuple[float, ...]:
    x = torch.tensor([[1, -2], [3, 4]], dtype=torch.float32, device=target)
    w = torch.tensor(
        [[0.5, -1], [1.5, 0.25]], dtype=torch.float32, device=target, requires_grad=True
    )
    b = torch.tensor([0.25, -0.5], dtype=torch.float32, device=target, requires_grad=True)
    output = x @ w + b
    loss = output.square().mean()
    dw, db = torch.autograd.grad(loss, (w, b))
    updated = w.detach() - 0.125 * dw
    pieces = [output, loss, dw, db, updated]
    if any(str(t.device) != target or t.dtype != torch.float32 for t in pieces):
        raise ArithmeticError("unexpected dtype or device")
    packed = torch.cat([t.detach().reshape(-1) for t in pieces])
    if target != "cpu":
        torch.cuda.synchronize(target)
    return tuple(packed.cpu().tolist())


def qualify(requested: str, root: Path) -> tuple[int, dict[str, object]]:
    report: dict[str, object] = {
        "schema": 1,
        "captured_utc": datetime.now(UTC).isoformat(),
        "requested": requested,
        "dtype": "float32",
        "atol": ABS_TOL,
        "rtol": REL_TOL,
    }
    try:
        torch = load_torch()
        torch.set_num_threads(1)
        report.update(torch=str(torch.__version__), cuda_runtime=torch.version.cuda)
        device = select_device(torch, requested, root)
        report.update(
            device=device.target,
            model=device.model,
            framework_bytes=device.framework_bytes,
            capability=device.capability,
        )
        control = probe(torch, "cpu")
        report["cpu_max_absolute_error"] = checked_error(control)
        result = control if requested == "cpu" else probe(torch, device.target)
        report.update(
            max_absolute_error=checked_error(result),
            cpu_difference=checked_error(result, control),
            values_checked=len(result),
            values=result,
            status="passed",
        )
        return 0, report
    except Unavailable as error:
        report.update(status="unavailable", reason=str(error))
    except (
        OSError,
        Refused,
        subprocess.SubprocessError,
        KeyError,
        TypeError,
        json.JSONDecodeError,
    ):
        report.update(status="unavailable", reason="verify_host_selection")
    except (ArithmeticError, RuntimeError) as error:
        report.update(
            status="failed",
            reason="numerical_check"
            if isinstance(error, ArithmeticError)
            else "framework_operation",
        )
        return 1, report
    return 2, report
