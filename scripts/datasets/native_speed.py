"""Independent tick-level audit. Only return grid keys, side and horizontal speed."""

import sys
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq


def project(path: Path) -> None:
    source = pq.ParquetFile(path)
    if not 0 < source.metadata.num_rows <= 4_000_000:
        raise ValueError("replay size")
    table = source.read(columns=["segment", "tick", "team_num", "X", "Y"], use_threads=False)
    segment, tick, side, x, y = [c.to_numpy().astype(np.float64) for c in table.columns]
    first = np.r_[True, segment[1:] != segment[:-1]]
    if (
        (np.diff(segment) < 0).any()
        or (np.diff(tick)[~first[1:]] != 1).any()
        or (np.diff(side)[~first[1:]] != 0).any()
    ):
        raise ValueError("segment clock or side changed")
    offset = np.arange(len(tick)) - np.maximum.accumulate(np.where(first, np.arange(len(tick)), 0))
    j = np.flatnonzero((offset > 0) & (offset % 4 == 0))
    speed = 64 * np.hypot(x[j] - x[j - 1], y[j] - y[j - 1])
    data = np.column_stack([segment[j], tick[j] * 15625, side[j], speed])
    with Path("native.npy").open("xb") as stream:
        np.save(stream, data, allow_pickle=False)


if __name__ == "__main__":
    project(Path(sys.argv[1]))
