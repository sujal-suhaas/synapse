"""Operator CLI for the private five-group movement experiment."""

import argparse
import io
import json
import os
import platform
import re
import subprocess
from pathlib import Path
from time import perf_counter
from uuid import uuid4

os.environ["OPENBLAS_NUM_THREADS"] = "2"
os.environ["CUBLAS_WORKSPACE_CONFIG"] = ":4096:8"

from synapse.core.jobs.domain import stamp
from synapse.core.resources import Request
from synapse.datasets.artifacts import checksum, encode
from synapse.evaluation.cohort import Pilot, np
from synapse.evaluation.controls import NAMES, fit, predict, score
from synapse.monitoring.qualification import Device
from synapse.monitoring.telemetry import Telemetry, guard, summarize
from synapse.storage.catalog import Catalog
from synapse.storage.checkpoints import Journal
from synapse.storage.files import directory, gate

ROOT = Path(__file__).resolve().parents[1]


def version():
    def git(*args):
        return subprocess.check_output(["rtk", "proxy", "git", *args], cwd=ROOT).decode().strip()

    return {
        "commit": git("rev-parse", "HEAD"),
        "dirty": bool(git("status", "--porcelain")),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "numpy": np.__version__,
    }


def pack(**values):
    buf = io.BytesIO()
    np.savez(buf, **values)
    return buf.getvalue()


def controls(book, pilot, log, config):
    start = perf_counter()
    samples = []
    with Telemetry(ROOT, None, Device("cpu")) as telemetry:

        def check():
            pilot.check()
            reading = telemetry.sample(perf_counter() - start)
            guard(reading, book.profile, gpu=False, stop_c=80)
            samples.append(reading)

        check()
        training = pilot.load("train")
        (validation,) = pilot.load("validation")
        t = perf_counter()
        weights, rank = fit(training, config["rcond"], check)
        seconds = perf_counter() - t
        metrics = {}
        predictions = {}
        for name in NAMES:
            check()
            output, cost = predict(validation, weights, name)
            predictions[name] = output
            metrics[name] = {
                "metrics": score(validation, validation.keys, output, audit=True),
                "cost": cost,
            }
        check()
        log.save("coefficients", pack(weights=weights))
        log.save("validation-controls", pack(keys=validation.keys, **predictions))
        result = {
            "rank": rank,
            "fit_s": seconds,
            "training_rows": sum(len(m.keys) for m in training),
            "validation": metrics,
            "resources": summarize(samples, gpu=False),
            "wall_s": perf_counter() - start,
        }
        log.save("controls", encode(result))
        print("Rank", rank, "Training", result["training_rows"], "Validation", len(validation.keys))
        for name in NAMES:
            print(name, metrics[name]["metrics"])


def identity(pilot):
    files = [
        "configs/training/movement.json",
        "uv.lock",
        "scripts/forecast_rows.py",
        "src/synapse/features/motion.py",
        "configs/parsers/demoparser2.txt",
        "docs/experiments/phase-6.md",
        "src/synapse/storage/checkpoints/__init__.py",
        "src/synapse/evaluation/cohort.py",
        "src/synapse/evaluation/metrics.py",
        "src/synapse/evaluation/controls.py",
    ]
    return {
        "schema": 1,
        "pilot": pilot.binding(),
        "inputs": {f: checksum(ROOT / f) for f in files},
        "config": json.loads((ROOT / files[0]).read_bytes()),
    }


def execute(args):
    book = Catalog(ROOT)
    with gate(ROOT, "worker"):
        token, _ = book.budget.reserve(Request("checkpoints", 2_000_000_000), exclusive=True)
        try:
            pilot = Pilot(book)
            binding = identity(pilot)
            new = args.command == "controls"
            run = uuid4().hex if new else args.run
            if not run or not re.fullmatch("[a-f0-9]{32}", run):
                raise ValueError("run identifier")
            folder = directory(ROOT, "checkpoints", run, create=new)
            log = Journal(folder, pilot.check, create=new)
            try:
                if new:
                    log.save(
                        "experiment",
                        encode(
                            {
                                "id": run,
                                "created": stamp(),
                                "binding": binding,
                                "question": "500 ms Mirage movement",
                                "runtime": version(),
                            }
                        ),
                    )
                if log.record("experiment")["binding"] != binding:
                    raise ValueError("incompatible experiment")
                print("Private run", run, flush=True)
                log.note(
                    "started",
                    command=vars(args),
                    runtime=version(),
                    launcher=checksum(Path(__file__)),
                )
                if new:
                    controls(book, pilot, log, binding["config"])
                else:
                    raise ValueError("unknown command")
                log.note("finished")
            except BaseException as exc:
                log.note("interrupted", error=type(exc).__name__)
                raise
            finally:
                log.db.close()
        finally:
            book.budget.release(token)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["controls"])
    execute(parser.parse_args())
