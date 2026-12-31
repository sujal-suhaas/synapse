"""Resample a verified live replay. The scorer alone sees the future endpoint."""

from time import perf_counter
from typing import Any

from synapse.agents.team.recorded import Matrix, Model, Rows, examples, np, pool, predict
from synapse.evaluation.transfer import DRAWS, MODELS, SEED


def paired(raw: Matrix) -> tuple[Rows, Rows, int]:
    reference = examples(raw)
    # Independent 4 Hz extraction. No 8 Hz intermediate positions in the slow inputs.
    a = raw[raw[:, 4] % 16 == 0]
    a = a[np.lexsort((a[:, 4], a[:, 0]))]
    if len(a) < 5:
        raise ValueError("missing slow track")
    xy = a[:, 5:7]
    known = np.r_[False, a[1:, 0] == a[:-1, 0]]
    velocity = np.zeros_like(xy)
    velocity[1:] = (xy[1:] - xy[:-1]) * 4
    velocity[~known] = 0
    team, pairs = pool(a, velocity, known)
    i = np.flatnonzero(a[2:, 0] == a[:-2, 0]) + 2
    i = i[team[i, 0] > 0]
    candidates = len(i)
    i = i[i + 2 < len(a)]
    i = i[a[i + 2, 0] == a[i, 0]]
    j = reference.meta[:, 4] % 16 == 0
    if not len(i) or not np.array_equal(a[i], reference.meta[j]):
        raise ValueError("unmatched anchors")
    normal = Rows(
        reference.meta[j],
        reference.own[j],
        reference.context[j],
        reference.delayed[j],
        reference.target[j],
        reference.pairs[j],
        candidates,
    )
    recent = velocity[i]
    speed = np.linalg.norm(recent, axis=1)
    # The two velocity slots now span the same 250 ms. Preserve the frozen input shape.
    own = np.column_stack(
        [recent, recent, velocity[i - 1], speed, recent * speed[:, None], xy[i], a[i, 3] == 3]
    )
    slow = Rows(a[i], own, team[i], team[i - 1], xy[i + 2] - xy[i], pairs[i], candidates)
    if (
        not np.array_equal(slow.target, normal.target)
        or not np.array_equal(slow.pairs, normal.pairs)
        or not np.array_equal(slow.context, normal.context)
        or not np.array_equal(slow.own[:, 2:6], normal.own[:, 2:6])
    ):
        raise ValueError("clock or support mismatch")
    return normal, slow, len(reference.meta)


def errors(models: Model, r: Rows) -> tuple[Matrix, float]:
    before = perf_counter()
    p = np.stack(
        [
            r.own[:, :2] * 0.5,
            predict(models["shared"], r.own),
            predict(models["team"], np.column_stack([r.own, r.context])),
        ],
        axis=1,
    )
    duration = perf_counter() - before
    return np.linalg.norm(p - r.target[:, None, :], axis=2), duration


def summarize(rnd: Matrix, fast: Matrix, slow: Matrix) -> dict[str, Any]:
    if (
        fast.shape != slow.shape
        or fast.shape != (len(rnd), len(MODELS))
        or not np.isfinite([fast, slow]).all()
    ):
        raise ValueError("unpaired errors")
    rounds = np.unique(rnd)
    result: dict[str, Any] = dict(windows=len(rnd), rounds=len(rounds), scores=[])
    if not len(rounds):
        return result
    # Collapse the correlated windows before resampling entire rounds together.
    d = np.stack([(slow[rnd == k] - fast[rnd == k]).mean(axis=0) for k in rounds])
    bands = None
    if len(rounds) > 1:
        rng = np.random.default_rng(SEED)
        indices = rng.integers(len(rounds), size=(DRAWS, len(rounds)))
        bands = np.quantile(d[indices].mean(axis=1), [0.025, 0.975], axis=0)
    for j, key in enumerate(MODELS):
        result["scores"].append(
            dict(
                model=key,
                reference=float(fast[:, j].mean()),
                probe=float(slow[:, j].mean()),
                round_gap=float(d[:, j].mean()),
                worse=int((d[:, j] > 0).sum()),
                interval=bands[:, j].tolist() if bands is not None else None,
            )
        )
    return result


def compare(raw: Matrix, models: Model) -> tuple[dict[str, Any], Matrix]:
    normal, probe, total = paired(raw)
    fast, first = errors(models, normal)
    slow, second = errors(models, probe)
    rnd = normal.meta[:, 1]
    mask = normal.pairs
    result = dict(
        eligible=total,
        candidates=normal.candidates,
        overall=summarize(rnd, fast, slow),
        pairs=summarize(rnd[mask], fast[mask], slow[mask]),
        reference_seconds=first,
        probe_seconds=second,
    )
    return result, normal.meta[:, [0, 1, 2, 4]].astype("<i8")
