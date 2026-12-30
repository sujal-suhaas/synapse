"""Read only the selected local excerpt. Never open tensors or test labels here."""

import json
import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from synapse.acquisition.rights.ledger import Grant, recheck
from synapse.core.jobs.domain import Fault
from synapse.datasets.artifacts import checksum
from synapse.datasets.review import summary
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory, inspect_file

type Point = tuple[float, float]


class Metric(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    mean: float
    median: float
    p90: float
    mae: float
    rmse: float


class Example(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    origin: Point
    actual: Point
    predicted: dict[str, Point]


class Comparison(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    control: Literal["stationary", "velocity", "linear"]
    network: Literal["feedforward", "gru"]
    delta: float
    eligible: int = Field(gt=0)
    anchors: int = Field(gt=0)
    metrics: dict[str, Metric]
    examples: tuple[Example, Example]


def comparison(book: Catalog) -> Comparison | None:
    try:
        if summary(book) is None:
            return None
        private = directory(book.root, "configs", "private", create=False)
        pin = private / "forecast.txt"
        inspect_file(pin, limit=64)
        name = pin.read_text("ascii")
        if not re.fullmatch("[a-f0-9]{64}", name):
            return None
        path = directory(book.root, "checkpoints", "reviews", create=False) / (name + ".json")
        inspect_file(path, limit=65536)
        if checksum(path) != path.stem:
            return None
        doc = json.loads(path.read_bytes())
        selection = (private / "pilot-version.txt").read_text("ascii")
        if doc["selection"] != selection or len(doc["training"]) != 5:
            return None
        version = selection.split()[0]
        base = directory(book.root, "datasets", "private-pilots", version, create=False)
        inputs = json.loads((base / "basis.json").read_bytes())["inputs"]
        grants = [Grant(**row) for row in doc["training"]]
        if any(
            g.source != o["source"] or g.scope != o["grant"]["scope"]
            for g, o in zip(grants, inputs, strict=True)
        ):
            return None
        with book.read() as db:
            recheck(db, grants, "training")
        return Comparison.model_validate(doc["view"])
    except (Fault, OSError, ValueError, KeyError, TypeError, RecursionError, OverflowError):
        return None
