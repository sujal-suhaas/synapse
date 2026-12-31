"""Score complete recorded 2v2 moments, without simulating alternative actions."""

from typing import Any

from synapse.agents.team.recorded import Matrix, Rows, np


def groups(data: Rows) -> tuple[Matrix, int]:
    """Keep a tick only if both pairs have four continuous future endpoints."""
    i = np.flatnonzero(data.pairs)
    a = data.meta
    if not len(i):
        return np.empty((0, 4), dtype=int), 0
    i = i[np.lexsort((a[i, 2], a[i, 3], a[i, 4], a[i, 1]))]
    keys = a[i][:, [1, 4]]
    start = np.r_[0, np.flatnonzero(np.diff(keys, axis=0).any(axis=1)) + 1]
    n = np.diff(np.r_[start, len(i)])
    if (n > 4).any():
        raise ValueError("ambiguous roster")
    complete = i[start[n == 4, None] + np.arange(4)]
    if len(complete) and (
        not (a[complete, 3] == [2, 2, 3, 3]).all()
        or (np.diff(np.sort(a[complete, 2], axis=1), axis=1) == 0).any()
    ):
        raise ValueError("invalid side or duplicate actor")
    return complete, len(n)


def evaluate(data: Rows, predictions: dict[str, Matrix]) -> dict[str, Any]:
    ids, seen = groups(data)
    support = dict(
        labeled_players=int(data.pairs.sum()), partial_or_complete=seen, complete=len(ids)
    )
    if not len(ids):
        return dict(**support, rounds=0, metrics=None)
    rounds = data.meta[ids[:, 0], 1]
    unique = np.unique(rounds)
    metrics = {}
    for arm in ("velocity", "shared", "team", "delayed", "dropped"):
        p = predictions[arm]
        if p.shape != data.target.shape or not np.isfinite(p[ids]).all():
            raise ValueError("invalid forecast")
        # Error in predicted separation vectors. A shared translation cancels.
        residual = (p[ids] - data.target[ids]).reshape(len(ids), 2, 2, 2)
        gap = np.linalg.norm(residual[:, :, 0] - residual[:, :, 1], axis=2)
        if not np.isfinite(gap).all():
            raise ValueError("nonfinite error")
        per_round = [float(gap[rounds == r].mean()) for r in unique]
        metrics[arm] = dict(
            mean=float(gap.mean()),
            t=float(gap[:, 0].mean()),
            ct=float(gap[:, 1].mean()),
            equal_round=float(np.mean(per_round)),
        )
    return dict(**support, rounds=len(unique), metrics=metrics)
