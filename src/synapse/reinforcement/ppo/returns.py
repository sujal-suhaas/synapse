"""One independent rollout. Never propagate GAE across an episode reset."""

from math import isfinite
from typing import NamedTuple


class Sample(NamedTuple):
    reward: float
    value: float
    following: float
    terminal: bool
    truncated: bool
    start: bool


def advantages(rows: list[Sample]) -> list[float]:
    carry = 0.0
    result = []
    if not rows or not (rows[-1].terminal or rows[-1].truncated):
        raise ValueError("incomplete rollout")
    for i in reversed(range(len(rows))):
        r = rows[i]
        if (r.terminal and r.truncated) or r.start != (
            i == 0 or rows[i - 1].terminal or rows[i - 1].truncated
        ):
            raise ValueError("bad reset")
        delta = r.reward - r.value + (0 if r.terminal else 0.99 * r.following)
        carry = delta + (0 if r.terminal or r.truncated else 0.99 * 0.95 * carry)
        if not isfinite(carry):
            raise ValueError("nonfinite return")
        result.append(carry)
    return result[::-1]
