"""Project only the live, pseudonymous pilot replay at a shared 8 Hz clock."""

import sys
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq


def project(path: Path) -> None:
    table = pq.ParquetFile(path)
    if not 0 < table.metadata.num_rows <= 4_000_000:
        raise ValueError("replay size")
    names = ["segment", "round", "actor", "team_num", "tick", "X", "Y"]
    cols = table.read(columns=names, use_threads=False)
    if any(c.null_count for c in cols.columns):
        raise ValueError("missing live values")
    segment, rnd, actor, side, tick, x, y = [c.to_numpy().astype(np.float64) for c in cols.columns]
    same = np.diff(segment) == 0
    if (
        (np.diff(segment) < 0).any()
        or (np.diff(tick)[same] != 1).any()
        or any(np.diff(c)[same].any() for c in (actor, side, rnd))
    ):
        raise ValueError("broken live segment")
    sample = tick % 8 == 0
    rows = np.column_stack([c[sample] for c in (segment, rnd, actor, side, tick, x, y)])
    with Path("rows.npy").open("xb") as stream:
        np.save(stream, rows, allow_pickle=False)


if __name__ == "__main__":
    project(Path(sys.argv[1]))
