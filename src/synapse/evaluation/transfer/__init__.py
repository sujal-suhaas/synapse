"""Closed offline comparison contract. Never translate an action or control a client."""

from dataclasses import dataclass, replace
from pathlib import Path

from synapse.datasets.artifacts import encode
from synapse.storage.policy import read

CONFIG = "configs/evaluation/transfer.json"
MODELS = ("velocity", "shared", "team")
SEED = 1401
DRAWS = 2000


@dataclass(frozen=True)
class Domain:
    source: str
    frame: str
    unit: str
    perspective: str
    clock_hz: int | None
    fields: frozenset[str]
    available: bool
    authorized: bool


DEMO = Domain(
    "hltv",
    "mirage-x-right-y-up",
    "world",
    "observer",
    64,
    frozenset({"segment", "round", "actor", "team_num", "tick", "X", "Y"}),
    True,
    True,
)
VIDEO = Domain(
    "recording", "screen", "pixels", "first-person", None, frozenset({"luma", "pts"}), False, False
)
RELAY = Domain(
    "simulation",
    "relay-x-right-y-down",
    "metres",
    "local",
    16,
    frozenset({"range", "bearing"}),
    True,
    True,
)


def require(domain: Domain, target: str, rate: int, horizon_ms: int) -> None:
    if domain.authorized is not True or domain.available is not True:
        raise PermissionError("offline source unavailable")
    if target != "displacement" or domain != DEMO:
        raise ValueError("unsupported frame, viewpoint, source or fields")
    if (
        type(rate) is not int
        or rate not in (4, 8)
        or type(horizon_ms) is not int
        or horizon_ms != 500
    ):
        raise ValueError("unsupported sampling clock")


def protocol(root: Path) -> None:
    expected = dict(
        profile="mirage-private-v1",
        partition="validation",
        source_hz=64,
        reference_hz=8,
        probe_hz=4,
        phase_ticks=0,
        horizon_ms=500,
        bootstrap_rounds=DRAWS,
        seed=SEED,
        models=MODELS,
    )
    if encode(read(root / CONFIG)) != encode(expected):
        raise ValueError("unreviewed protocol")


def validate_recording(quality: dict[str, object]) -> None:
    if quality.get("profile") != "mirage-64-v1" or quality.get("error_us") != 0:
        raise ValueError("unverified frame or clock calibration")
    rate = quality.get("rate")
    if type(rate) is not int:
        raise ValueError("missing clock")
    for hz in (8, 4):
        require(replace(DEMO, clock_hz=rate), "displacement", hz, 500)


def validate_groups(groups: list[dict[str, object]], origins: list[dict[str, object]]) -> None:
    if len(groups) != 5 or len(origins) != 5:
        raise ValueError("incomplete cohort")
    for field in ("match", "sha256", "group"):
        if len({o[field] for o in origins}) != len(origins):
            raise ValueError("overlapping cohort")
    for g, origin in zip(groups, origins, strict=True):
        members = g["members"]
        if not isinstance(members, list) or len(members) != 1:
            raise ValueError("expected one recording")
        member = members[0]
        if (
            member["match"] != origin["match"]
            or member["digest"] != origin["sha256"]
            or member["group"] != origin["group"]
            or g["group"] != origin["group"]
        ):
            raise ValueError("changed split")
