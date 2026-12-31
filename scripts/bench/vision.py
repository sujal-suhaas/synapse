"""Small controlled generated lane study. No desktop, recording or model imports."""

import argparse
import gc
import hashlib
import json
import statistics
import time
from pathlib import Path

from synapse.core.jobs.domain import stamp, uid
from synapse.core.resources import Request
from synapse.datasets.artifacts import encode, inventory
from synapse.models.fusion import inputs
from synapse.monitoring.qualification import load_torch, select_device
from synapse.monitoring.telemetry import Telemetry, guard
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory, write_new
from synapse.vision.encoders import network
from synapse.vision.fixture import build

ROOT = Path(__file__).resolve().parents[2]


def summary(rows, prediction):
    labels = [r.label for r in rows]
    pairs = list(zip(labels, prediction, strict=True))
    matrix = [[pairs.count((a, b)) for b in (0, 1)] for a in (0, 1)]
    groups = {}
    for attr in ("dim", "occluded"):
        groups[attr] = [
            sum(a == b and getattr(r, attr) == v for r, (a, b) in zip(rows, pairs, strict=True))
            for v in (False, True)
        ]
    return dict(
        matrix=matrix, correct=sum(a == b for a, b in pairs), support=len(rows), groups=groups
    )


def study(book, T, device, sensor, folder, mode):
    start = time.perf_counter()
    cfg = json.loads((ROOT / "configs/models/beacon.json").read_bytes())
    gpu = device.index is not None
    target = device.target
    last = -1
    peak = 0
    temperature = None

    def check(force=False):
        nonlocal last, peak, temperature
        elapsed = time.perf_counter() - start
        if force or elapsed - last > 0.3:
            sample = sensor.sample(elapsed)
            guard(sample, book.profile, gpu=gpu, stop_c=78)
            peak = max(peak, sample.rss_bytes)
            if gpu:
                temperature = max(temperature or sample.temperature_c, sample.temperature_c)
            last = elapsed
        if elapsed > 420:
            raise TimeoutError("vision deadline")

    def sync():
        if gpu:
            T.cuda.synchronize(target)

    check(True)
    files = tuple(
        f.relative_to(ROOT).as_posix()
        for sub in ("vision", "models/fusion")
        for f in sorted((ROOT / "src/synapse" / sub).rglob("*.py"))
    ) + ("configs/models/beacon.json", "scripts/bench/vision.py", "uv.lock")
    pins = inventory(ROOT, files)
    write_new(
        folder / "manifest.json",
        encode(dict(start=stamp(), source=pins, torch=str(T.__version__), cfg=cfg, target=target)),
    )
    rows = build()
    batch = cfg["batch"]
    arrays = {
        k: T.frombuffer(bytearray(b"".join(r.pixels for r in group)), dtype=T.uint8).view(
            -1, 1, 90, 160
        )
        for k, group in rows.items()
    }
    labels = {k: T.tensor([r.label for r in group], device=target) for k, group in rows.items()}

    def transform(x, width):
        x = x.float().div(255)
        if width != 160:
            x = T.nn.functional.interpolate(
                x, size=(width * 9 // 16, width), mode="bilinear", align_corners=False
            )
        return x.to(target)

    def features(net, split, width):
        with T.no_grad():
            buffers = []
            for x in arrays[split].split(batch):
                check()
                buffers.append(net(transform(x, width)))
            return T.cat(buffers)

    def latency(net, head, width):
        raw = arrays["validation"][:1]
        preprocess = []
        ms = []
        with T.no_grad():
            for n in range(25):
                check()
                sync()
                t = time.perf_counter_ns()
                x = transform(raw, width)
                sync()
                t1 = time.perf_counter_ns()
                head(net(x)).argmax(1).item()
                sync()
                if n >= 5:
                    preprocess.append((t1 - t) / 1e6)
                    ms.append((time.perf_counter_ns() - t) / 1e6)
        return dict(
            pre_ms=statistics.median(preprocess),
            p50_ms=statistics.median(ms),
            p95_ms=sorted(ms)[18],
        )

    def fit(name):
        T.manual_seed(cfg["seed"])
        if gpu:
            T.cuda.reset_peak_memory_stats(target)
        net, head = network(T, name)
        model = T.nn.Sequential(net, head).to(target)
        opt = T.optim.Adam(model.parameters(), lr=cfg["learning_rate"])
        generator = T.Generator().manual_seed(cfg["seed"])
        sync()
        begin = time.perf_counter()
        for _ in range(cfg["epochs"]):
            for ids in T.randperm(len(rows["train"]), generator=generator).split(batch):
                check()
                logits = model(transform(arrays["train"][ids], 160))
                loss = T.nn.functional.cross_entropy(logits, labels["train"][ids])
                opt.zero_grad()
                loss.backward()
                T.nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=True)
                opt.step()
                if gpu:
                    sync()
                    time.sleep(0.012)
        sync()
        elapsed = time.perf_counter() - begin
        model.eval().requires_grad_(False)
        del opt
        record = dict(
            name=name,
            params=sum(p.numel() for p in model.parameters()),
            train_s=elapsed,
            validation=[],
        )
        for width in cfg["widths"] if mode == "full" else [160]:
            check(True)
            with T.no_grad():
                sync()
                before = time.perf_counter()
                vectors = features(net, "validation", width)
                preds = head(vectors).argmax(1).tolist()
                speed = len(preds) / (time.perf_counter() - before)
            rec = summary(rows["validation"], preds)
            rec.update(width=width, per_s=speed, **latency(net, head, width))
            record["validation"].append(rec)
        record["peak_gpu"] = T.cuda.max_memory_allocated(target) if gpu else None
        record["peak_reserved"] = T.cuda.max_memory_reserved(target) if gpu else None
        record["peak_process"] = peak
        return record, net, head

    scores = []
    best = None
    winner = None
    for name in cfg["architectures"] if mode == "full" else ["tiny"]:
        record, net, head = fit(name)
        scores.append(record)
        print(
            name,
            [(x["width"], x["correct"], round(x["p50_ms"], 3)) for x in record["validation"]],
            flush=True,
        )
        write_new(folder / f"{name}.json", encode(record))
        for v in record["validation"]:
            rank = (-v["correct"], v["p50_ms"], record["params"])
            if best is None or rank < best:
                best = rank
                winner = (name, v["width"], net.cpu(), head.cpu())
        del net, head
        gc.collect()
        if gpu:
            T.cuda.empty_cache()
    name, width, net, head = winner
    net.to(target)
    head.to(target)
    check(True)
    cache = {k: features(net, k, width) for k in rows}
    model_hash = hashlib.sha256(
        b"".join(x.cpu().numpy().tobytes() for x in net.state_dict().values())
    ).hexdigest()
    result = dict(
        encoder=name,
        width=width,
        cache_bytes=sum(x.numel() * x.element_size() for x in cache.values()),
        model_digest=model_hash,
        test=summary(rows["test"], head(cache["test"]).argmax(1).tolist()),
        probes={},
    )
    y = labels["train"]
    for arm in ("time", "structured", "visual", "fusion"):
        T.manual_seed(cfg["seed"])
        x = inputs(T, rows["train"], cache["train"], arm)
        probe = T.nn.Linear(x.size(1), 2).to(target)
        opt = T.optim.Adam(probe.parameters(), lr=0.03)
        for _ in range(80):
            check()
            opt.zero_grad()
            loss = T.nn.functional.cross_entropy(probe(x), y)
            loss.backward()
            T.nn.utils.clip_grad_norm_(probe.parameters(), 1.0, error_if_nonfinite=True)
            opt.step()
        for case in [arm] + (
            ["missing"] if arm == "fusion" else ["skip"] if arm == "visual" else []
        ):
            test = inputs(T, rows["test"], cache["test"], case)
            predictions = probe(test).argmax(1).tolist()
            result["probes"][case] = summary(rows["test"], predictions)
    check(True)
    result.update(elapsed=time.perf_counter() - start, peak_rss=peak, temperature=temperature)
    if pins != inventory(ROOT, files):
        raise ValueError("workload changed")
    write_new(folder / "complete.json", encode(result))
    print(
        name,
        width,
        result["test"]["matrix"],
        {k: v["correct"] for k, v in result["probes"].items()},
        result["elapsed"],
        peak,
        temperature,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("cpu", "full"))
    args = parser.parse_args()
    book = Catalog(ROOT)
    T = load_torch()
    T.set_num_threads(2)
    T.backends.cudnn.benchmark = False
    T.backends.cudnn.deterministic = True
    device = select_device(T, "cuda" if args.mode == "full" else "cpu", ROOT)
    from synapse.storage.files import gate

    with gate(ROOT, "worker"), Telemetry(ROOT, T, device) as sensor:
        token, _ = book.budget.reserve(
            Request("simulation", 5_000_000, 1_000_000, 2_000_000), exclusive=True
        )
        try:
            study(
                book,
                T,
                device,
                sensor,
                directory(ROOT, "storage", "simulation", "vision", uid()),
                args.mode,
            )
        finally:
            book.budget.release(token)


if __name__ == "__main__":
    main()
