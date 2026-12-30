"""Write two pseudonymous, continuously observed players from one training round."""

import json
import sys
from pathlib import Path

import polars as pl


def extract(folder: Path) -> dict:
    start, end = pl.read_parquet(folder / "rounds.parquet").row(0)
    if not 32 <= end - start <= 64 * 180:
        raise ValueError("unbounded preview")
    table = pl.read_parquet(folder / "replay.parquet").filter(pl.col("round") == 0)
    tracks = []
    for player in table.partition_by("actor", maintain_order=True):
        if player.height != end - start or player["segment"].n_unique() != 1:
            continue
        if player["tick"].to_list() != list(range(start, end)):
            raise ValueError("noncontinuous preview")
        tracks.append(player.gather_every(4).select("X", "Y", "Z", "yaw").rows())
        if len(tracks) == 2:
            break
    if len(tracks) != 2:
        raise ValueError("no matched full round pair")
    deaths = pl.read_parquet(folder / "deaths.parquet")["tick"].to_list()
    return {
        "tracks": tracks,
        "ticks": end - start,
        "deaths": [t - start for t in deaths if start <= t < end],
    }


if __name__ == "__main__":
    with Path("preview.json").open("x") as f:
        json.dump(extract(Path(sys.argv[1])), f, allow_nan=False, separators=(",", ":"))
