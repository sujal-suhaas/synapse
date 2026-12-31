"""Read approved Mirage builds inside the isolated parser environment."""

import json
import runpy
import sys
from importlib.metadata import version
from pathlib import Path

import numpy as np
import polars as pl
from demoparser2 import DemoParser

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIELDS = [
    "X",
    "Y",
    "Z",
    "is_alive",
    "team_num",
    "game_time",
    "is_freeze_period",
    "is_warmup_period",
    "is_match_started",
    "is_waiting_for_resume",
    "health",
]


def project(path: str, build: int, protocol: int) -> None:
    config = json.loads((ROOT / "configs/evaluation/independent.json").read_bytes())
    if version("demoparser2") != "0.42.2" or [build, protocol] not in config["build_protocol"]:
        raise ValueError("unreviewed profile")
    parser = DemoParser(path)
    h = parser.parse_header()
    if h["map_name"] != "de_mirage" or int(h["patch_version"]) != protocol:
        raise ValueError("unexpected map or protocol")
    events = dict(
        parser.parse_events(
            [
                "round_start",
                "round_freeze_end",
                "round_end",
                "player_death",
                "player_disconnect",
                "player_connect",
            ]
        )
    )
    meta = {k: v.tick.astype(int).tolist() for k, v in events.items()}
    meta["victims"] = [int(s) for s in events["player_death"].user_steamid]
    raw = parser.parse_ticks(FIELDS)
    if len(raw) > 8_000_000:
        raise ValueError("tick budget")
    native_count = len(raw)
    df = pl.from_pandas(raw[["tick", "steamid", *FIELDS]])
    del raw, parser
    # Missing side metadata can widen the integer column to float. Test equality before casting.
    side = pl.col("team_num")
    df = (
        df.filter((pl.col("steamid") > 0) & ((side == 2) | (side == 3)))
        .with_columns(side.cast(pl.Int32))
        .sort(["tick", "steamid"])
    )
    if (
        df["steamid"].n_unique() != 10
        or df.select(pl.struct("steamid", "tick").is_duplicated().any()).item()
    ):
        raise ValueError("ambiguous roster")
    if (
        df.select((pl.col("game_time") - pl.col("tick") / 64).n_unique()).item() != 1
        or not np.isfinite(df["game_time"].to_numpy()).all()
    ):
        raise ValueError("nonuniform clock")
    ref = json.loads(Path("reference.json").read_bytes())
    check = runpy.run_path(str(HERE / "compile_rows.py"))["crosscheck"]
    from synapse.parsing.round_review import review

    freezes, ends, discarded = review(
        ref["rounds"], meta["round_start"], meta["round_freeze_end"], meta["round_end"]
    )
    checked = dict(meta, round_freeze_end=freezes, round_end=ends)
    comparison = check(ref, checked, df, build)
    actors = {p: i for i, p in enumerate(sorted(df["steamid"].unique().to_list()))}
    boundaries = sorted(set(meta.get("player_connect", []) + meta.get("player_disconnect", [])))
    intervals = [(a, b) for _, a, b in ref["rounds"]]
    if (
        not intervals
        or any(a >= b for a, b in intervals)
        or any(a[1] >= b[0] for a, b in zip(intervals, intervals[1:], strict=False))
    ):
        raise ValueError("ambiguous rounds")
    rounds = (
        pl.DataFrame(intervals, schema=["start", "end"], orient="row")
        .with_row_index("round")
        .with_columns(pl.col("start").cast(df.schema["tick"]))
    )
    live = (
        df.join_asof(rounds, left_on="tick", right_on="start", strategy="backward")
        .filter(
            (pl.col("tick") < pl.col("end"))
            & pl.col("is_alive")
            & (pl.col("health") > 0)
            & ~pl.col("is_warmup_period")
            & ~pl.col("is_freeze_period")
            & pl.col("is_match_started")
            & ~pl.col("is_waiting_for_resume")
        )
        .select(
            "round",
            pl.col("steamid").replace_strict(actors, return_dtype=pl.Int32).alias("actor"),
            "team_num",
            "tick",
            "X",
            "Y",
            "Z",
        )
        .sort(["round", "actor", "tick"])
    )
    if (
        live["round"].n_unique() != len(intervals)
        or sum(live.null_count().row(0))
        or not np.isfinite(live.select("X", "Y", "Z").to_numpy()).all()
    ):
        raise ValueError("missing live support")
    continuous = (
        (pl.col("tick").diff() == 1)
        & (pl.col("round").diff() == 0)
        & (pl.col("actor").diff() == 0)
        & (pl.col("team_num").diff() == 0)
        & ~pl.col("tick").is_in(boundaries)
    )
    jump = pl.any_horizontal([pl.col(k).diff().abs() > 64 for k in ("X", "Y", "Z")])
    replay = live.with_columns(
        (~(continuous & ~jump).fill_null(False)).cast(pl.Int32).cum_sum().alias("segment")
    )
    replay.write_parquet("replay.parquet", compression="zstd", row_group_size=32768)
    runpy.run_path(str(HERE / "team_rows.py"))["project"](Path("replay.parquet"))
    quality = dict(
        profile="mirage-64-v1",
        rate=64,
        error_us=0,
        raw_rows=native_count,
        excluded_freezes=discarded,
        native_rows=df.height,
        live_rows=live.height,
        rounds=len(intervals),
        comparison=comparison,
    )
    with Path("quality.json").open("x") as stream:
        json.dump(quality, stream, allow_nan=False, sort_keys=True)


if __name__ == "__main__":
    project(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
