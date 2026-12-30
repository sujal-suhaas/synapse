"""Isolated demoparser2 reader. Only the coordinator selects the source and directory."""

from __future__ import annotations

import json
import sys
from importlib.metadata import version
from pathlib import Path

import numpy as np
import polars as pl
from demoparser2 import DemoParser

COLUMNS = [
    "X",
    "Y",
    "Z",
    "yaw",
    "pitch",
    "is_alive",
    "team_num",
    "duck_amount",
    "is_airborne",
    "game_time",
    "is_freeze_period",
    "is_warmup_period",
    "is_match_started",
    "is_waiting_for_resume",
    "health",
]
EVENTS = [
    "round_start",
    "round_freeze_end",
    "round_end",
    "player_death",
    "player_disconnect",
    "player_connect",
]


def read(path: str) -> None:
    if version("demoparser2") != "0.42.2":
        raise ValueError("reader revision")
    parser = DemoParser(path)
    header = parser.parse_header()
    if header["map_name"] != "de_mirage" or int(header["patch_version"]) != 14141:
        raise ValueError("unknown replay profile")
    events = dict(parser.parse_events(EVENTS))
    death = events["player_death"]
    report = {key: events[key].tick.astype(int).tolist() for key in EVENTS if key in events}
    report["victims"] = [int(s) for s in death.user_steamid]
    with open("events.json", "x") as out:
        json.dump(report, out)
    raw = parser.parse_ticks(COLUMNS)
    if any(k not in raw.columns for k in COLUMNS) or len(raw) > 4_000_000:
        raise ValueError("incomplete or excessive input")
    df = pl.from_pandas(raw[["tick", "steamid", *COLUMNS]])
    del raw
    df = df.filter((pl.col("steamid") > 0) & pl.col("team_num").is_in([2, 3]))
    if df.select(pl.struct("steamid", "tick").is_duplicated().any()).item():
        raise ValueError("ambiguous identities")
    if not np.isfinite(df["game_time"].to_numpy()).all():
        raise ValueError("missing clock")
    df.sort(["tick", "steamid"]).write_parquet(
        "native.parquet", compression="zstd", row_group_size=32768
    )
    Path("summary.json").write_text(
        json.dumps({"rows": df.height, "columns": df.columns, "nulls": df.null_count().row(0)})
    )


if __name__ == "__main__":
    read(sys.argv[1])
