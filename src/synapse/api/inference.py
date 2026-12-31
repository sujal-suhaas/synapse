"""Validate all paired timings before returning private aggregate CPU evidence."""

import sqlite3
from itertools import product
from math import isclose
from pathlib import Path
from statistics import median, quantiles
from typing import Annotated, Literal

from pydantic import Field

from synapse.api.models import Strict
from synapse.core.jobs.domain import Fault
from synapse.evaluation.inference import (
    BATCHES,
    MODELS,
    RATES,
    REPEATS,
    SPEEDUP,
    TAIL,
    TOLERANCE,
    current,
)
from synapse.storage.policy import read

type CpuMicros = Annotated[float, Field(gt=0)]
type CoordinateDrift = Annotated[float, Field(ge=0, le=TOLERANCE)]


class InferenceRow(Strict):
    model: Literal["shared", "team"]
    rate: Literal[8, 4]
    batch: Literal[1, 256]
    setup_us: CpuMicros
    reference_us: CpuMicros
    reference_p95_us: CpuMicros
    folded_us: CpuMicros
    folded_p95_us: CpuMicros
    full_error: CoordinateDrift
    max_error: CoordinateDrift

    def check(self, times: list[list[int]]) -> bool:
        if not isinstance(times, list) or len(times) != 2:
            raise ValueError("missing paired timings")
        for trace, mid, tail in (
            (times[0], self.reference_us, self.reference_p95_us),
            (times[1], self.folded_us, self.folded_p95_us),
        ):
            if (
                not isinstance(trace, list)
                or len(trace) != REPEATS
                or any(type(t) is not int or t <= 0 for t in trace)
            ):
                raise ValueError("invalid samples")
            if not isclose(median(trace) / 1000, mid) or not isclose(
                quantiles(trace, n=20, method="inclusive")[-1] / 1000, tail
            ):
                raise ValueError("incorrect percentiles")
        return (
            self.reference_us >= SPEEDUP * self.folded_us
            and self.folded_p95_us <= TAIL * self.reference_p95_us
        )


class InferenceStudy(Strict):
    windows: Annotated[int, Field(ge=256)]
    rows: Annotated[list[InferenceRow], Field(min_length=8, max_length=8)]
    seconds: Annotated[float, Field(gt=0)]
    peak_bytes: Annotated[int, Field(gt=0)]


class InferenceSummary(Strict):
    study: InferenceStudy
    repeats: int
    retained: bool


def inference_report(root: Path) -> InferenceSummary | None:
    try:
        folder = current(root)
        if folder is None:
            return None
        data = InferenceStudy.model_validate(read(folder / "report.json"))
        times = read(folder / "timings.json")["nanoseconds"]
        if not isinstance(times, list) or [(r.rate, r.model, r.batch) for r in data.rows] != list(
            product(RATES, MODELS, BATCHES)
        ):
            raise ValueError("unexpected comparisons")
        decisions = [r.check(t) for r, t in zip(data.rows, times, strict=True)]
        return InferenceSummary(study=data, repeats=REPEATS, retained=all(decisions))
    except (
        ValueError,
        KeyError,
        TypeError,
        IndexError,
        OverflowError,
        RuntimeError,
        Fault,
        sqlite3.Error,
        OSError,
    ):
        raise Fault("output_mismatch", 409) from None
