"""Read a single, explicitly approved projection in the locked Parquet environment."""

import sys
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from synapse.features.motion import CHANNELS


def export(folder: Path, table: str) -> None:
    schema = {
        "observations": ["segment", "us", *CHANNELS],
        "rounds": ["start", "end"],
        "anchors": ["segment", "us"],
        "labels": ["segment", "us", "dx", "dy"],
    }[table]
    file = pq.ParquetFile(folder / f"{table}.parquet")
    if file.schema_arrow.names != schema or not 0 < file.metadata.num_rows <= 800000:
        raise ValueError("invalid table")
    data = np.column_stack([c.to_numpy() for c in file.read(use_threads=False).columns])
    if not np.isfinite(data).all():
        raise ValueError("nonfinite input")
    with Path(table + ".npy").open("xb") as stream:
        np.save(stream, data, allow_pickle=False)


if __name__ == "__main__":
    for name in sys.argv[2:]:
        export(Path(sys.argv[1]), name)
