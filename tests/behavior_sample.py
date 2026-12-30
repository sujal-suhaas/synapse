"""Synthetic API and rendering fixture. No recordings or torch imports."""


def example():
    folds = []
    deltas = []
    for i in (3, 0, 1, 2):
        score = dict(
            windows=100,
            movement_n=90,
            distance=8 + i,
            speed=dict(n=90, mae=4, bias=0),
            slow=dict(n=30, mae=2, bias=0),
            moving=dict(n=60, mae=5, bias=0),
        )
        trials = [
            dict(
                **score,
                arm=arm,
                seed=seed,
                steps=8,
                seconds=2,
                p95_ms=0.3,
                rss=500000000,
                parameters=2500 + seed,
            )
            for seed in (17, 41, 73)
            for arm in ("separate", "shared", "specialist")
        ]
        folds.append(
            dict(
                held=i,
                train=[1],
                history_digest="hidden",
                scores=trials,
                controls=dict(median=score, persistence=score),
            )
        )
        deltas.append(
            dict(
                held=i,
                speed_delta=0,
                movement_delta=0,
                sharing_speed_delta=0,
                sharing_movement_delta=0,
                passed=False,
            )
        )
    return dict(
        schema=1,
        permit="private",
        id="a" * 32,
        folds=folds,
        decision=dict(deltas=deltas, bounded=True, retain=False),
    )
