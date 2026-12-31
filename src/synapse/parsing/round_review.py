"""Reconcile complete round intervals before projecting any observations."""


def review(
    rounds: list[list[int]], starts: list[int], freezes: list[int], ends: list[int]
) -> tuple[list[int], list[int], int]:
    if not rounds or not freezes or sorted(set(freezes)) != freezes:
        raise ValueError("invalid freezes")
    accepted = []
    for i, start in enumerate(freezes):
        stop = freezes[i + 1] if i + 1 < len(freezes) else None
        boundaries = [end for end in ends if end > start and (stop is None or end < stop)]
        if len(boundaries) != 1 or any(start < s < boundaries[0] for s in starts):
            continue
        accepted.append((start, boundaries[0]))
    if not accepted or accepted != [(a, b) for _, a, b in rounds]:
        raise ValueError("disputed live boundaries")
    for _, a, b in rounds:
        if a >= b or any(a < t < b for t in freezes):
            raise ValueError("overlap")
    return [a for a, _ in accepted], [b for _, b in accepted], len(freezes) - len(accepted)
