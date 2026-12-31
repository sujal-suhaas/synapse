"""Read-only, aggregate-only disclosure for recorded clock sensitivity."""

import sqlite3
from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field

from synapse.api.models import Strict
from synapse.core.jobs.domain import Fault
from synapse.evaluation.transfer import MODELS
from synapse.evaluation.transfer.store import latest
from synapse.storage.policy import read

type RateCount = Annotated[int, Field(ge=0)]
type RateNonnegative = Annotated[float, Field(ge=0)]


class RateScore(Strict):
    model: Literal["velocity", "shared", "team"]
    reference: RateNonnegative
    probe: RateNonnegative
    round_gap: float
    worse: RateCount
    interval: Annotated[list[float], Field(min_length=2, max_length=2)] | None


class RateSlice(Strict):
    windows: RateCount
    rounds: RateCount
    scores: Annotated[list[RateScore], Field(max_length=3)]

    def check(self) -> None:
        if not self.windows and not self.rounds and not self.scores:
            return
        if not 0 < self.rounds <= self.windows or tuple(s.model for s in self.scores) != MODELS:
            raise ValueError("missing comparisons")
        for s in self.scores:
            if (
                s.worse > self.rounds
                or (s.interval is None) != (self.rounds == 1)
                or (s.interval and s.interval[0] > s.interval[1])
            ):
                raise ValueError("invalid paired score")


class TransferReport(Strict):
    candidates: RateCount
    eligible: RateCount
    overall: RateSlice
    pairs: RateSlice
    seconds: RateNonnegative
    peak_bytes: RateCount
    reference_seconds: RateNonnegative
    probe_seconds: RateNonnegative


def transfer_report(root: Path) -> TransferReport | None:
    try:
        folder = latest(root)
        if folder is None:
            return None
        report = TransferReport.model_validate(read(folder / "report.json"))
        report.overall.check()
        report.pairs.check()
        if (
            not 0 < report.overall.windows <= min(report.candidates, report.eligible)
            or report.pairs.windows > report.overall.windows
            or report.pairs.rounds > report.overall.rounds
        ):
            raise ValueError("invalid support")
        return report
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
