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


def paced_watch(pilot, log, device, sensor):
    from time import sleep

    from synapse.imitation.trainer import Watch

    class Paced(Watch):
        def check(self, *, force: bool = False) -> None:
            super().check(force=force)
            if self.device.index is None:
                return
            temperature = self.samples[-1].temperature_c
            self.next = min(self.next, self.start + self.samples[-1].elapsed_s + 0.35)
            if temperature >= 72:
                self.log.note("cooldown", start_c=temperature)
                while self.samples[-1].temperature_c > 67:
                    sleep(1)
                    super().check(force=True)
            sleep(0.018 + max(0, temperature - 67) * 0.008)

    return Paced(pilot, log, device, sensor)


def optimize(args, pilot, log):
    from synapse.imitation.trainer import Batches, train
    from synapse.models.movement import torch
    from synapse.monitoring.qualification import select_device

    log.record("controls")
    if log.pointer("selection"):
        raise ValueError("selection frozen")
    device = select_device(torch, args.device, ROOT)
    with Telemetry(ROOT, torch, device) as sensor:
        watch = paced_watch(pilot, log, device, sensor)
        watch.check(force=True)
        training = Batches(pilot.load("train"), device.target, train=True)
        watch.check(force=True)
        (validation,) = pilot.load("validation")
        valid = Batches([validation], device.target)
        train(
            log,
            watch,
            training,
            validation,
            valid,
            args.model,
            args.seed,
            resume=args.resume,
            pause_after=args.pause_after,
            save_at=args.save_at,
            prior=args.prior,
        )


def review(pilot, log):
    import hashlib

    from synapse.storage.files import write_new

    report = log.record("report")
    view = {
        k: report[k] for k in ("control", "network", "anchors", "eligible", "examples", "delta")
    }
    view["metrics"] = {
        k: {q: row[q] for q in ("mean", "median", "p90", "mae", "rmse")}
        for k, row in report["metrics"].items()
    }
    doc = encode(
        {
            "selection": pilot.selection,
            "training": pilot.binding()["training"],
            "view": view,
            "source": log.pointer("report"),
        }
    )
    digest = hashlib.sha256(doc).hexdigest()
    path = directory(ROOT, "checkpoints", "reviews") / (digest + ".json")
    pilot.check()
    if not path.exists():
        write_new(path, doc)
    if checksum(path) != digest:
        raise ValueError("damaged report")
    target = directory(ROOT, "configs", "private", create=False) / "forecast.txt"
    pilot.check()
    if not target.exists():
        write_new(target, digest.encode("ascii"))
    if target.read_text("ascii") != digest:
        raise ValueError("different selection")
    log.note("selected", report=log.pointer("report"))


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
                elif args.command in ("freeze", "score"):
                    from synapse.evaluation.sealed import evaluate, freeze
                    from synapse.models.movement import torch
                    from synapse.monitoring.qualification import select_device

                    device = select_device(
                        torch, "cuda" if args.command == "freeze" else "cpu", ROOT
                    )
                    with Telemetry(ROOT, torch, device) as sensor:
                        watch = paced_watch(pilot, log, device, sensor)
                        watch.check(force=True)
                        if args.command == "freeze":
                            freeze(log, watch)
                        else:
                            evaluate(log, watch)
                elif args.command == "review":
                    review(pilot, log)
                elif args.command == "train":
                    optimize(args, pilot, log)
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
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("controls")
    training = commands.add_parser("train")
    training.add_argument("run")
    training.add_argument("model", choices=["feedforward", "gru"])
    training.add_argument("seed", type=int, choices=[17, 41, 73])
    training.add_argument("--device", choices=["cpu", "cuda"], required=True)
    training.add_argument("--resume", action="store_true")
    training.add_argument("--pause-after", type=int)
    training.add_argument("--save-at", type=int)
    training.add_argument("--prior")
    for stage in ("freeze", "score", "review"):
        commands.add_parser(stage).add_argument("run")
    execute(parser.parse_args())
