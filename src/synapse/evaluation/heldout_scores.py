"""Same-anchor displacement scores, paired inside each independent match."""

import hashlib

from synapse.agents.team.recorded import Matrix, Model, forecast, np
from synapse.evaluation.formation import evaluate
from synapse.evaluation.independent import DRAWS, SEED, Record
from synapse.evaluation.transfer import MODELS
from synapse.evaluation.transfer.paired import paired


def metrics(residual: Matrix) -> Record:
    if (
        residual.ndim != 2
        or residual.shape[1] != 2
        or not len(residual)
        or not np.isfinite(residual).all()
    ):
        raise ValueError("invalid residuals")
    err = np.linalg.norm(residual, axis=1)
    return dict(
        mean=float(err.mean()),
        median=float(np.median(err)),
        p90=float(np.quantile(err, 0.9)),
        axis_mae=np.abs(residual).mean(axis=0).tolist(),
        mae=float(np.abs(residual).mean()),
        rmse=float(np.sqrt(np.square(residual).mean())),
    )


def score(raw: Matrix, models: Model) -> Record:
    normal, slow, available = paired(raw)
    keys = normal.meta[:, [0, 1, 2, 4]].astype("<i8")
    out: Record = dict(
        anchors=hashlib.sha256(keys.tobytes()).hexdigest(),
        eligible=available,
        windows=len(keys),
        rounds=len(np.unique(keys[:, 1])),
        players_2v2=int(normal.pairs.sum()),
    )
    forecasts = {label: forecast(models, rows) for label, rows in (("hz8", normal), ("hz4", slow))}
    for label, rows in (("hz8", normal), ("hz4", slow)):
        pred = forecasts[label]
        values = {}
        for arm in MODELS:
            if pred[arm].shape != rows.target.shape:
                raise ValueError("mismatched prediction")
            error = pred[arm] - rows.target
            values[arm] = dict(
                overall=metrics(error),
                pairs=metrics(error[rows.pairs]) if rows.pairs.any() else None,
            )
        out[label] = dict(
            scores=values,
            formation=evaluate(rows, pred),
            predictions={
                arm: hashlib.sha256(pred[arm].astype("<f8").tobytes()).hexdigest() for arm in MODELS
            },
        )
    if out["hz8"]["formation"]["complete"] != out["hz4"]["formation"]["complete"]:
        raise ValueError("unmatched team support")
    return out


def summarize(matches: list[Record]) -> Record:
    if len(matches) != 5 or len({row["anchors"] for row in matches}) != 5:
        raise ValueError("five distinct timelines required")
    rng = np.random.default_rng(SEED)
    draws = rng.integers(5, size=(DRAWS, 5))

    def estimate(x: Matrix) -> Record:
        return dict(
            mean=float(x.mean()),
            interval=np.quantile(x[draws].mean(axis=1), [0.025, 0.975]).tolist(),
        )

    def cell(group: str, weight: str) -> Record | None:
        n = np.array([m[weight] for m in matches])
        if (n < 1).any():
            return None
        errors = np.array(
            [
                [[m[k]["scores"][arm][group]["mean"] for arm in MODELS] for k in ("hz8", "hz4")]
                for m in matches
            ]
        )
        if not np.isfinite(errors).all():
            raise ValueError("nonfinite scores")
        result: Record = dict(windows=int(n.sum()))
        for j, name in enumerate(MODELS):
            fast, slow = errors[:, :, j].T
            result[name] = dict(
                hz8=estimate(fast),
                hz4=estimate(slow),
                pooled8=float(np.average(fast, weights=n)),
                pooled4=float(np.average(slow, weights=n)),
                slower_minus_faster=estimate(slow - fast),
                worse_matches=int((slow > fast).sum()),
                gain_over_velocity=estimate(errors[:, 0, 0] - fast),
            )
        result["shared_minus_team"] = estimate(errors[:, 0, 1] - errors[:, 0, 2])
        return result

    return dict(
        overall=cell("overall", "windows"),
        pairs=cell("pairs", "players_2v2"),
        rounds=sum(m["rounds"] for m in matches),
        complete_2v2=sum(m["hz8"]["formation"]["complete"] for m in matches),
    )
