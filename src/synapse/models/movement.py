"""Two independent-window displacements with the same feature and output contracts."""

from importlib import import_module
from typing import Any

torch = import_module("torch")
nn = torch.nn
COUNTS = {
    "feedforward": 513 * 128 + 129 * 2,
    "gru": 256 * 17 + 512 + 257 * 128 + 3 * 128 * 258 + 129 * 2,
}


def build(name: str, dropout: float) -> Any:
    if name not in COUNTS or not 0 <= dropout < 1:
        raise ValueError("architecture")
    parts = {}
    if name == "feedforward":
        parts["encoder"] = nn.Sequential(nn.Flatten(), nn.Linear(512, 128), nn.SiLU())
    else:
        parts["encoder"] = nn.Sequential(
            nn.Linear(16, 256), nn.LayerNorm(256), nn.SiLU(), nn.Linear(256, 128)
        )
        parts["memory"] = nn.GRU(128, 128, batch_first=True)
    parts["head"] = nn.Sequential(nn.Dropout(dropout), nn.Linear(128, 2))
    net = nn.ModuleDict(parts)
    if sum(p.numel() for p in net.parameters()) != COUNTS[name]:
        raise ValueError("parameter mismatch")
    return net


def forward(net: Any, x: Any) -> Any:
    if (
        x.dtype != torch.float32
        or x.ndim != 3
        or not len(x)
        or x.shape[1:] != (32, 16)
        or not torch.isfinite(x).all()
    ):
        raise ValueError("history shape or values")
    hidden = net["encoder"](x)
    if "memory" in net:
        _, state = net["memory"](hidden)
        hidden = state[0]
    result = net["head"](hidden)
    if result.shape != (len(x), 2) or not torch.isfinite(result).all():
        raise ArithmeticError("prediction shape or values")
    return result
