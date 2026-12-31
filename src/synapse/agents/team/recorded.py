"""Offline displacement regressions. No actor IDs, enemy features or outcomes in inputs."""

from dataclasses import dataclass
from importlib import import_module
from typing import Any

np = import_module("numpy")
type Matrix = Any
type Model = dict[str, Any]


@dataclass(frozen=True)
class Rows:
    meta: Matrix
    own: Matrix
    context: Matrix
    delayed: Matrix
    target: Matrix
    pairs: Matrix
    candidates: int


def pool(a: Matrix, velocity: Matrix, known: Matrix) -> tuple[Matrix, Matrix]:
    """Pool the other living members of the same side before filtering target availability."""
    # Group by round, tick and side. Sort by physical state for stable reductions.
    order = np.lexsort(
        (velocity[:, 1], velocity[:, 0], known, a[:, 6], a[:, 5], a[:, 3], a[:, 4], a[:, 1])
    )
    keys = a[order][:, [1, 4, 3]]
    start = np.r_[0, np.flatnonzero(np.any(np.diff(keys, axis=0), axis=1)) + 1]
    n = np.diff(np.r_[start, len(a)])
    if n.max() > 5:
        raise ValueError("invalid team size")
    by_row = np.empty(len(a), dtype=int)
    by_row[order] = np.repeat(np.arange(len(n)), n)
    signals = np.column_stack([a[:, 5:7], velocity, known])
    other = np.add.reduceat(signals[order], start, axis=0)[by_row] - signals
    count = n[by_row] - 1
    offset = other[:, :2] / np.maximum(count[:, None], 1) - a[:, 5:7]
    offset[count == 0] = 0
    speed = other[:, 2:4] / np.maximum(other[:, 4:5], 1)
    distance = np.linalg.norm(offset, axis=1)
    near = np.exp(-distance / 500)
    features = np.column_stack(
        [
            count,
            offset,
            distance,
            speed,
            other[:, 4],
            near,
            near[:, None] * speed,
            near[:, None] * offset,
        ]
    )
    # Opponent count defines the study subset only. It is never an input.
    clocks = keys[start, :2]
    paired = (np.diff(clocks, axis=0) == 0).all(axis=1) & (n[:-1] == 2) & (n[1:] == 2)
    return features, (np.r_[paired, False] | np.r_[False, paired])[by_row]


def examples(a: Matrix) -> Rows:
    if (
        a.ndim != 2
        or a.shape[1] != 7
        or len(a) < 9
        or not np.isfinite(a).all()
        or not np.equal(a[:, :5], np.floor(a[:, :5])).all()
        or not np.isin(a[:, 3], [2, 3]).all()
        or (a[:, 4] % 8).any()
    ):
        raise ValueError("invalid track")
    a = a[np.lexsort((a[:, 4], a[:, 0]))]
    same = np.diff(a[:, 0]) == 0
    if (np.diff(a[:, 4])[same] != 8).any() or np.diff(a[:, 1:4], axis=0)[same].any():
        raise ValueError("clock or identity changed")
    if len(np.unique(a[:, [1, 2, 4]], axis=0)) != len(a):
        raise ValueError("duplicate actor")
    xy = a[:, 5:7]
    known = np.r_[False, False, a[2:, 0] == a[:-2, 0]]
    v = np.zeros_like(xy)
    v[2:] = (xy[2:] - xy[:-2]) * 4
    v[~known] = 0
    ctx, pair = pool(a, v, known)
    i = np.flatnonzero(a[4:, 0] == a[:-4, 0]) + 4
    i = i[ctx[i, 0] > 0]
    candidates = len(i)
    i = i[i + 4 < len(a)]
    i = i[a[i + 4, 0] == a[i, 0]]
    if not len(i):
        raise ValueError("no continuous team windows")
    recent = (xy[i] - xy[i - 1]) * 8
    speed = np.linalg.norm(recent, axis=1)
    own = np.column_stack(
        [recent, v[i], v[i - 2], speed, recent * speed[:, None], xy[i], a[i, 3] == 3]
    )
    return Rows(a[i], own, ctx[i], ctx[i - 2], xy[i + 4] - xy[i], pair[i], candidates)


def fit(x: Matrix, y: Matrix) -> Model:
    mean = x.mean(axis=0)
    scale = x.std(axis=0)
    scale[scale < 1e-8] = 1
    z = (x - mean) / scale
    bias = y.mean(axis=0)
    weights = np.linalg.solve(z.T @ z + np.eye(z.shape[1]) * 100, z.T @ (y - bias))
    return dict(
        mean=mean.tolist(), scale=scale.tolist(), weights=weights.tolist(), bias=bias.tolist()
    )


def predict(model: Model, x: Matrix) -> Matrix:
    return ((x - model["mean"]) / model["scale"]) @ model["weights"] + model["bias"]


def train(matches: list[Rows], *, pairs_only: bool = False) -> Model:
    x = np.vstack([r.own for r in matches])
    y = np.vstack([r.target for r in matches])
    team = np.vstack([r.context for r in matches])
    if pairs_only:
        selected = np.concatenate([r.pairs for r in matches])
        if not selected.any():
            raise ValueError("missing 2v2 support")
        x, y, team = x[selected], y[selected], team[selected]
    models = dict(shared=fit(x, y), team=fit(np.column_stack([x, team]), y))
    for side, mask in (("t", x[:, -1] == 0), ("ct", x[:, -1] == 1)):
        if not mask.any():
            raise ValueError("missing side")
        models[side] = fit(x[mask], y[mask])
    return models


def forecast(models: Model, r: Rows) -> dict[str, Matrix]:
    x = r.own
    independent = np.where(x[:, -1:] == 1, predict(models["ct"], x), predict(models["t"], x))
    return dict(
        velocity=x[:, :2] * 0.5,
        independent=independent,
        shared=predict(models["shared"], x),
        team=predict(models["team"], np.column_stack([x, r.context])),
        delayed=predict(models["team"], np.column_stack([x, r.delayed])),
        dropped=predict(
            models["team"],
            np.column_stack(
                [x, np.broadcast_to(models["team"]["mean"][x.shape[1] :], r.context.shape)]
            ),
        ),
    )


def evaluate(r: Rows, predictions: dict[str, Matrix], mask: Matrix) -> Model:
    errors = {k: np.linalg.norm(p[mask] - r.target[mask], axis=1) for k, p in predictions.items()}
    rnd = r.meta[mask, 1]
    delta = errors["team"] - errors["shared"]
    differences = [float(delta[rnd == key].mean()) for key in np.unique(rnd)]
    return dict(
        windows=len(rnd),
        rounds=len(differences),
        improved=sum(d < 0 for d in differences),
        mean={k: float(e.mean()) for k, e in errors.items()} if len(rnd) else None,
        round_delta=float(np.mean(differences)) if differences else None,
    )
