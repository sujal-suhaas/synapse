"""Check every generated anchor and target without opening holdout labels in a training loader."""

from __future__ import annotations

import json
import sys
from dataclasses import asdict
from itertools import zip_longest
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from synapse.datasets.windows.index import FUTURE, HISTORY, STEP, Frame, windows
from synapse.features.motion import CHANNELS, Moments, Scale


def frames(folder: Path, size: int):
    table = pq.ParquetFile(folder / "observations.parquet")
    if table.schema_arrow.names != ["segment", "us", *CHANNELS]:
        raise ValueError("observation schema")
    for batch in table.iter_batches(batch_size=size, use_threads=False):
        for key, us, *row in zip(*(col.to_pylist() for col in batch.columns), strict=True):
            yield Frame(key, us, tuple(row))


def verify(folder: Path, scale: Scale) -> dict:
    # Independent direct reference. A single match is capped by the native reader.
    obs = pq.read_table(folder / "observations.parquet").to_pandas()
    keys = obs[["segment", "us"]].to_numpy()
    x = obs[list(CHANNELS)].to_numpy(copy=True)
    if not np.isfinite(x).all():
        raise ValueError("invalid values")
    start = np.r_[0, np.flatnonzero((np.diff(keys[:, 0]) != 0) | (np.diff(keys[:, 1]) != STEP)) + 1]
    end = np.r_[start[1:], len(x)]
    a = np.concatenate([np.arange(i + HISTORY - 1, j) for i, j in zip(start, end, strict=True)])
    b = np.concatenate(
        [np.arange(i + HISTORY - 1, j - FUTURE) for i, j in zip(start, end, strict=True)]
    )
    expected = x[b + FUTURE, :2] - x[b, :2]
    past = pq.read_table(folder / "anchors.parquet").to_pandas()
    truth = pq.read_table(folder / "labels.parquet").to_pandas()
    if (
        not np.array_equal(keys[a], past.to_numpy())
        or not np.array_equal(keys[b], truth[["segment", "us"]].to_numpy())
        or not np.array_equal(expected, truth[["dx", "dy"]].to_numpy())
    ):
        raise ValueError("key or label mismatch")
    x[:, :6] = (x[:, :6] - scale.mean) / scale.scale
    # Every normalized frame is checked against a separate vectorized transform.
    # Check every streamed key, plus full tensors at batch edges and segment starts.
    compared = 0
    for i, (index, item) in enumerate(zip_longest(a, windows(frames(folder, 4093), scale))):
        if item is None or index is None or item[0] != tuple(keys[index]):
            raise ValueError("stream order")
        if not np.array_equal(item[1][-1], x[index]):
            raise ValueError("transform mismatch")
        if i == 0 or index != a[i - 1] + 1 or index % 4093 < HISTORY:
            if not np.array_equal(item[1], x[index - HISTORY + 1 : index + 1]):
                raise ValueError("window mismatch")
            compared += 1
    return {"anchors": len(a), "labels": len(b), "full_windows_checked": compared}


def main(base: Path) -> None:
    spec = json.loads((base / "split.json").read_bytes())
    groups = spec["groups"]
    train = [g["group"] for g in groups if g["partition"] == "train"]
    moments = Moments()
    for key in train:
        for row in frames(base / key, 8192):
            moments.add("train", row.features)
    scale = moments.finish()
    checks = {g["group"]: verify(base / g["group"], scale) for g in groups}
    document = json.dumps(
        {"channels": CHANNELS, "train": train, "scale": asdict(scale), "checks": checks},
        allow_nan=False,
        sort_keys=True,
    )
    path = base / "transform.json"
    if path.exists():
        if path.read_text() != document:
            raise ValueError("changed training transform")
    else:
        with path.open("x") as out:
            out.write(document)


if __name__ == "__main__":
    main(Path.cwd())
