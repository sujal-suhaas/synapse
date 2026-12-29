"""Render the validated four-run comparison as a static SVG on standard output."""

from __future__ import annotations

import math
from html import escape
from statistics import fmean

TEXT = "#F0F4F6"
MUTED = "#AEBCC5"
CPU = "#F4BF68"
CUDA = "#62D8F4"


def _label(
    x: int,
    y: int,
    value: str,
    size: int = 17,
    color: str = MUTED,
    anchor: str = "start",
    weight: int = 400,
) -> str:
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
        f'text-anchor="{anchor}" font-weight="{weight}">{escape(value)}</text>'
    )


def chart(rates: dict[str, dict[int, tuple[float, float]]]) -> str:
    """Fixed public fields only. No host strings, private IDs or raw traces in the SVG."""
    values = [n for pair in rates.values() for row in pair.values() for n in row]
    if len(values) != 16 or not all(math.isfinite(v) and v > 0 for v in values):
        raise ValueError("need four pairs of positive finite rates for both devices")
    maximum = max(values)
    interval = 10 ** math.floor(math.log10(maximum / 5))
    tick = math.ceil(maximum / (5 * interval)) * interval
    left, span = 164, 640
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 548" role="img" '
        'aria-labelledby="title description">',
        '<title id="title">Synthetic throughput by batch size</title>',
        '<desc id="description">CPU and CUDA, two trials per batch. Bars show the arithmetic '
        "mean in sequences per second. Exact trials are listed to the right.</desc>",
        '<rect width="1100" height="548" fill="#101417"/>',
        '<g font-family="Segoe UI, Arial, sans-serif" style="font-variant-numeric:tabular-nums">',
        _label(35, 50, "Throughput by batch size", 30, TEXT, weight=650),
        _label(
            35,
            83,
            "FP32 forward and backward passes  ·  32 steps  ×  16 inputs  ·  two runs per device",
            19,
        ),
        _label(35, 132, "Batch", 17, TEXT, weight=600),
        _label(956, 132, "Run 1", 17, TEXT, "end", 600),
        _label(1064, 132, "Run 2", 17, TEXT, "end", 600),
    ]
    for i in range(6):
        x = left + span * i // 5
        out.append(f'<path d="M{x} 146V474" stroke="#36444D" stroke-width="1"/>')
        out.append(_label(x, 132, f"{i * tick:,g}", anchor="middle"))
    for i, batch in enumerate((1, 8, 16, 32)):
        top = 176 + i * 82
        out.append(_label(59, top + 16, str(batch), 22, TEXT, "middle", 600))
        if i:
            out.append(f'<path d="M35 {top - 30}H1064" stroke="#273239"/>')
        for offset, device, color in [(0, "cpu", CPU), (32, "cuda", CUDA)]:
            y = top + offset
            pair = rates[device][batch]
            width = span * fmean(pair) / (tick * 5)
            out.append(_label(left - 14, y, device.upper(), 16, color, "end", 600))
            out.append(
                f'<rect x="{left}" y="{y - 15}" width="{width:.3f}" height="16" fill="{color}"/>'
            )
            for x, number in zip((956, 1064), pair, strict=True):
                out.append(_label(x, y, f"{number:,.1f}", 19, TEXT, "end", 500))
    out.extend(
        [
            '<path d="M35 484H1064" stroke="#36444D"/>',
            _label(35, 522, "Sequences per second  ·  bars show the mean of both runs", 18),
            _label(1064, 522, "SYNAPSE    /    P1", 16, MUTED, "end", 600),
            "</g></svg>",
        ]
    )
    return "\n".join(out) + "\n"
