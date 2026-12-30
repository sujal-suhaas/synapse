"""Isolated Awpy reference. Called only by the private cohort runner."""

import json
import sys
from importlib.metadata import version
from pathlib import Path

import polars as pl
from awpy import Demo


def reference(path: str, build: int) -> dict:
    if version("awpy") != "3.7.0":
        raise ValueError("reader revision")
    demo = Demo(path)
    h = demo.header
    if (
        h["map_name"] != "de_mirage"
        or h["build_num"] != build
        or demo.tick_rate != 64
        or abs(h["playback_ticks"] - 64 * h["playback_time"]) > 1
    ):
        raise ValueError("unverified clock or build")
    rounds = demo.rounds.select(["start_tick", "freeze_end_tick", "end_tick"]).rows()
    if not rounds or any(not (a <= b < c) for a, b, c in rounds):
        raise ValueError("round boundary")
    _, start, end = rounds[0]
    samples = (
        demo.ticks(["X", "Y", "Z", "team_num", "health"])
        .filter(
            (pl.col("tick").is_between(start, end - 1))
            & ((pl.col("tick") - start) % 64 == 0)
            & (pl.col("steamid") > 0)
            & (pl.col("health") > 0)
            & pl.col("team_num").is_in([2, 3])
        )
        .select(["tick", "steamid", "team_num", "X", "Y", "Z"])
        .sort(["tick", "steamid"])
    )
    kills = (
        demo.kills.filter(pl.col("tick").is_between(start, end - 1))
        .select(["tick", "victim_steamid"])
        .rows()
    )
    return {
        "rounds": rounds,
        "samples": samples.rows(),
        "deaths": kills,
        "build": build,
        "rate": 64,
    }


if __name__ == "__main__":
    with Path("reference.json").open("x", encoding="utf8") as file:
        json.dump(reference(sys.argv[1], int(sys.argv[2])), file, allow_nan=False)
