"""Causal kinematics only. No identifiers, positions, annotations or future masks."""

from __future__ import annotations

import copy
from typing import Any

from synapse.models.movement import nn, torch

ARMS = ("separate", "shared", "specialist")


def build(arm: str, width: int, seed: int) -> Any:
    if arm not in ARMS or width <= 0:
        raise ValueError("unknown architecture")
    torch.manual_seed(seed)
    trunk = nn.Sequential(nn.Flatten(), nn.Linear(32 * 6, width), nn.SiLU())
    layers = {"trunk": trunk, "xy": nn.Linear(width, 2), "speed": nn.Linear(width, 2)}
    if arm == "separate":
        layers["independent"] = copy.deepcopy(trunk)
    for key in ("xy", "speed"):
        nn.init.zeros_(layers[key].bias)
        nn.init.zeros_(layers[key].weight)
    return nn.ModuleDict(layers)


def forward(net: Any, x: Any, specialize: bool, threshold: float) -> tuple[Any, Any]:
    if x.ndim != 3 or x.shape[1:] != (32, 6) or x.dtype != torch.float32:
        raise ValueError("kinematics shape")
    h = net["trunk"](x)
    z = net["independent"](x) if "independent" in net else h
    experts = net["speed"](z)
    correction = (
        torch.where(x[:, -1, 2] < threshold, experts[:, 0], experts[:, 1])
        if specialize
        else experts.mean(dim=1)
    )
    # Normalized velocity is also the half-second displacement in 100-unit space.
    return x[:, -1, :2] + net["xy"](h), x[:, -1, 2] + correction


def loss(out: tuple[Any, Any], xy: Any, speed: Any, valid: Any, beta: float) -> Any:
    pred, estimate = out
    terms = []
    for value, target, mask in [(pred, xy, valid[:, 0]), (estimate, speed, valid[:, 1])]:
        if mask.any():
            terms.append(nn.functional.smooth_l1_loss(value[mask], target[mask], beta=beta))
    if not terms:
        return None
    return sum(terms)
