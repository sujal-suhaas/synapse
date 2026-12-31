"""Ablations use identical rows and identical linear probe shapes."""

from typing import Any

from synapse.vision.fixture import Example


def inputs(torch: Any, rows: list[Example], features: Any, mode: str) -> Any:
    if len(rows) != len(features) or mode not in (
        "time",
        "structured",
        "visual",
        "fusion",
        "skip",
        "missing",
    ):
        raise ValueError("unmatched support")
    if not torch.isfinite(features).all():
        raise ValueError("corrupt embedding")
    # At odd ticks the skip arm has only the most recent even frame.
    indexes = list(range(len(rows)))
    if mode == "skip":
        for i, row in enumerate(rows):
            if row.tick % 2:
                if i == 0 or rows[i - 1].session != row.session or rows[i - 1].tick != row.tick - 1:
                    raise ValueError("absent predecessor")
                indexes[i] = i - 1
    pixels = (
        features[indexes] if mode in ("visual", "fusion", "skip") else torch.zeros_like(features)
    )
    cues = torch.tensor(
        [
            [
                r.tick / 31 if mode not in ("visual", "skip") else 0.0,
                r.cue if mode in ("structured", "fusion", "missing") else 0.0,
            ]
            for r in rows
        ],
        device=features.device,
    )
    return torch.cat([pixels, cues], dim=1)
