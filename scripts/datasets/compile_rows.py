"""Build one group with the pinned isolated demoparser2 profile."""

from __future__ import annotations

import json
import math
import sys
from collections import Counter
from pathlib import Path

import polars as pl

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from synapse.datasets.windows.index import Frame, anchors, targets
from synapse.features.motion import CHANNELS, State, encode
from synapse.parsing.audit import Clock


def crosscheck(ref: dict, events: dict, df: pl.DataFrame, build: int) -> dict:
    first = ref["rounds"][0]
    _, start, end = first
    if ref["build"] != build or ref["rate"] != 64:
        raise ValueError("unsupported profile")
    if [r[1] for r in ref["rounds"]] != events["round_freeze_end"] or [
        r[2] for r in ref["rounds"]
    ] != [t for t in events["round_end"] if t > 0]:
        raise ValueError("disputed live boundaries")
    if ref["deaths"] != [
        [t, p]
        for t, p in zip(events["player_death"], events["victims"], strict=True)
        if start <= t < end
    ]:
        raise ValueError("disputed death order")
    live = df.filter(
        pl.col("tick").is_between(start, end - 1)
        & ((pl.col("tick") - start) % 64 == 0)
        & (pl.col("health") > 0)
    )
    sample = live.select("tick", "steamid", "team_num", "X", "Y", "Z").rows()
    if not sample or len(sample) != len(ref["samples"]) or len({s[1] for s in sample}) != 10:
        raise ValueError("disputed roster")
    distances = []
    for x, y in zip(sample, ref["samples"], strict=True):
        if list(x[:3]) != y[:3]:
            raise ValueError("disputed sample key")
        distances.append(math.dist(x[3:], y[3:]))
    if max(distances) != 0:
        raise ValueError("disputed position")
    return dict(
        samples=len(sample),
        max_distance=max(distances),
        deaths=len(ref["deaths"]),
        rounds=len(ref["rounds"]),
    )


def save(table: pl.DataFrame, folder: Path, name: str) -> int:
    if not table.height:
        raise ValueError("empty table")
    path = folder / (name + ".parquet")
    with path.open("xb") as out:
        table.write_parquet(out, compression="zstd", row_group_size=32768)
    return table.height


def compile_rows(source: Path, out: Path, build: int, audit: bool) -> None:
    events = json.loads((source / "events.json").read_bytes())
    df = pl.read_parquet(source / "native.parquet")
    if df.height > 4_000_000 or df["steamid"].n_unique() != 10:
        raise ValueError("unexpected population")
    if df.select((pl.col("game_time") - pl.col("tick") / 64).n_unique()).item() != 1:
        raise ValueError("timebase change")
    points = [df.row(i, named=True) for i in (0, df.height // 2, -1)]
    clock = Clock(tuple((p["tick"], round(p["game_time"] * 1000000)) for p in points), 0)
    origin = points[0]["tick"]
    if clock.at(origin + 32) - clock.at(origin) != 500000:
        raise ValueError("unverified clock")
    report = {
        "profile": "mirage-64-v1",
        "rate": 64,
        "error_us": clock.error_us,
        "native_rows": df.height,
    }
    if audit:
        report["comparison"] = crosscheck(
            json.loads((source / "reference.json").read_bytes()), events, df, build
        )
    actors = {p: i for i, p in enumerate(sorted(df["steamid"].unique().to_list()))}
    excluded = Counter()
    freezes = events["round_freeze_end"]
    ends = events["round_end"]
    boundaries = sorted(set(events.get("player_connect", []) + events.get("player_disconnect", [])))
    live = []
    for start, stop in zip(freezes, [*freezes[1:], df["tick"].max() + 1], strict=True):
        matches = [t for t in ends if start < t < stop]
        if len(matches) != 1:
            excluded["ambiguous_round"] += 1
            continue
        live.append((start, matches[0]))
    if not live:
        raise ValueError("no live intervals")
    report["rounds"] = save(
        pl.DataFrame(live, schema=["start", "end"], orient="row"), out, "rounds"
    )
    # A per-file ordinal preserves order for simultaneous deaths.
    deaths = [
        (n, t, actors[p])
        for n, (t, p) in enumerate(zip(events["player_death"], events["victims"], strict=True))
        if p in actors
    ]
    report["deaths"] = save(
        pl.DataFrame(deaths, schema=["ordinal", "tick", "actor"], orient="row"), out, "deaths"
    )
    intervals = (
        pl.DataFrame(live, schema=["start", "end"], orient="row")
        .with_row_index("round")
        .with_columns(pl.col("start").cast(pl.Int32))
    )
    df = df.join_asof(intervals, left_on="tick", right_on="start", strategy="backward")
    valid = (
        (pl.col("tick") < pl.col("end"))
        & pl.col("is_alive")
        & (pl.col("health") > 0)
        & ~pl.col("is_warmup_period")
        & ~pl.col("is_freeze_period")
        & pl.col("is_match_started")
        & ~pl.col("is_waiting_for_resume")
    )
    excluded["outside_live_or_dead_rows"] = df.height - df.filter(valid).height
    live_rows = (
        df.filter(valid)
        .select(
            "round",
            pl.col("steamid").replace_strict(actors, return_dtype=pl.Int32).alias("actor"),
            "team_num",
            "tick",
            "X",
            "Y",
            "Z",
            "yaw",
            "pitch",
            "duck_amount",
            "is_airborne",
        )
        .sort(["round", "actor", "tick"])
    )
    del df
    continued = (
        (pl.col("tick").diff() == 1)
        & (pl.col("round").diff() == 0)
        & (pl.col("actor").diff() == 0)
        & (pl.col("team_num").diff() == 0)
        & ~pl.col("tick").is_in(boundaries)
    )
    jump = pl.any_horizontal([pl.col(k).diff().abs() > 64 for k in ("X", "Y", "Z")])
    excluded["jump_boundaries"] = live_rows.filter(continued & jump).height
    live_rows = live_rows.with_columns(
        (~(continued & ~jump).fill_null(False)).cast(pl.Int32).cum_sum().alias("segment")
    )
    report["live_rows"] = save(live_rows, out, "replay")
    # Only exact grid observations are admissible in this profile. A gap starts a new origin.
    live_rows = live_rows.with_columns(
        (pl.col("tick") - pl.col("tick").first().over("segment")).alias("offset")
    )
    compact = live_rows.filter(
        (pl.col("offset") > 0) & ((pl.col("offset") % 4).is_in([0, 3]))
    ).select(
        "segment", "offset", "tick", "X", "Y", "Z", "yaw", "pitch", "duck_amount", "is_airborne"
    )
    report["segments"] = live_rows["segment"].n_unique()
    del live_rows
    rows = []
    previous = None
    for segment, offset, tick, *raw in compact.iter_rows():
        state = State(tick * 15625, *raw)
        if offset % 4:
            previous = state
            continue
        if previous is None or state.us - previous.us != 15625:
            raise ValueError("missing causal predecessor")
        rows.append(Frame(segment, state.us, encode(previous, state)))
        previous = None
    observations = pl.DataFrame(
        [(r.segment, r.us, *r.features) for r in rows],
        schema=["segment", "us", *CHANNELS],
        orient="row",
    )
    report["observations"] = save(observations, out, "observations")
    report["anchors"] = save(
        pl.DataFrame(list(anchors(rows)), schema=["segment", "us"], orient="row"), out, "anchors"
    )
    report["labels"] = save(
        pl.DataFrame(
            [(v.key.segment, v.key.us, v.dx, v.dy) for v in targets(rows)],
            schema=["segment", "us", "dx", "dy"],
            orient="row",
        ),
        out,
        "labels",
    )
    excluded["anchors_without_future"] = report["anchors"] - report["labels"]
    report["excluded"] = dict(excluded)
    with (out / "quality.json").open("x") as f:
        json.dump(report, f, sort_keys=True, allow_nan=False)


if __name__ == "__main__":
    compile_rows(Path(sys.argv[3]), Path.cwd(), int(sys.argv[2]), sys.argv[4] == "audit")
