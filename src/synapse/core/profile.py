"""Match a private device selection to a fresh host report before provisioning."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

from .resources import ROOTS, Profile, Refused, byte_count, usage


@dataclass(frozen=True)
class Capacity:
    storage: str
    selected_device: str
    nvidia_index: int | None
    available_bytes: int
    plan_bytes: int
    reserve_bytes: int
    surplus_bytes: int
    fits_full_plan: bool


def select(
    profile: Profile, inventory: object, selection: object, *, existing: int = 0
) -> Capacity:
    """Read-only capacity estimate. Re-read live space and holds for every admission."""
    if not isinstance(inventory, dict) or inventory.get("schema") != 1:
        raise Refused("unknown inventory schema")
    if inventory.get("complete") is not True:
        raise Refused("incomplete host inventory")
    if not isinstance(selection, dict) or selection.get("schema") != 1:
        raise Refused("invalid local selection")
    if selection.get("storage") != "project" or set(selection) - {
        "schema",
        "storage",
        "device",
        "expected_model",
        "minimum_dedicated_bytes",
    }:
        raise Refused("only the reviewed project volume is supported")
    try:
        free = byte_count(inventory["volumes"]["project"]["available_bytes"])
        total = byte_count(inventory["volumes"]["project"]["total_bytes"], positive=True)
        if free > total:
            raise Refused("invalid project counters")
        device = selection["device"]
        if not isinstance(device, str) or inventory["selected_device"] != device:
            raise Refused("device selection changed")
        index = None
        if device != "cpu":
            if not device.startswith("gpu-") or not device[4:].isdecimal():
                raise Refused("unknown adapter alias")
            adapters = [item for item in inventory["adapters"] if item["alias"] == device]
            if (
                len(adapters) != 1
                or not adapters[0]["model"]
                or (adapters[0]["model"] != selection["expected_model"])
            ):
                raise Refused("adapter changed or ambiguous")
            if byte_count(adapters[0]["dedicated_bytes"]) < byte_count(
                selection["minimum_dedicated_bytes"], positive=True
            ):
                raise Refused("insufficient dedicated memory")
            index = byte_count(adapters[0]["nvidia_index"])
    except (KeyError, TypeError):
        raise Refused("incomplete local selection or inventory") from None
    total_plan = sum(profile.limits.values())
    if byte_count(existing) > total_plan:
        raise Refused("existing allocation exceeds the plan")
    surplus = free - (total_plan - existing) - profile.reserve
    return Capacity(
        "project", device, index, free, total_plan, profile.reserve, surplus, surplus >= 0
    )


def local_selection(root: Path) -> dict[str, object]:
    try:
        choice = json.loads((root / "configs/local/host.json").read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        raise Refused("local selection missing or invalid") from None
    if not isinstance(choice, dict):
        raise Refused("invalid selection")
    return choice


def local_capacity(root: Path, inventory: object) -> Capacity:
    profile = Profile.load(root / "configs/hardware/laptop.json")
    choice = local_selection(root)
    consumed = 0
    for name in ROOTS:
        size = usage(root, name)
        if size > profile.limits[name]:
            raise Refused("managed category exceeds its quota")
        consumed += size
    return select(profile, inventory, choice, existing=consumed)


def fresh_inventory(root: Path) -> dict[str, object]:
    device = local_selection(root).get("device")
    if not isinstance(device, str) or not re.fullmatch("cpu|gpu-[0-9]{1,3}", device):
        raise Refused("select a local adapter or cpu")
    host = subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-File",
            "scripts/inspect-host.ps1",
            "-Adapter",
            device,
            "-RequireComplete",
        ],
        cwd=root,
        capture_output=True,
        timeout=90,
        check=True,
    )
    report = json.loads(host.stdout)
    if not isinstance(report, dict):
        raise Refused("invalid host report")
    return report


def main() -> int:
    try:
        result = local_capacity(Path.cwd(), json.load(sys.stdin))
    except (Refused, UnicodeError, json.JSONDecodeError):
        print(
            "Profile unavailable. Check the local selection and fresh inventory.", file=sys.stderr
        )
        return 2
    print(json.dumps(asdict(result), indent=2))
    return 0 if result.fits_full_plan else 2


if __name__ == "__main__":
    raise SystemExit(main())
