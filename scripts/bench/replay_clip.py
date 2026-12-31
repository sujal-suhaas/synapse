"""One manually reviewed, local, silent MP4. No game, screen or device access."""

import argparse
import json
import math
import subprocess
import time
from pathlib import Path

from synapse.core.resources import Request
from synapse.datasets.artifacts import checksum
from synapse.monitoring.qualification import load_torch, select_device
from synapse.monitoring.telemetry import Telemetry, guard
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory, gate, inspect_file
from synapse.training.store import permission

ROOT = Path(__file__).resolve().parents[2]
SIZE = 160 * 90


def reviewed(book: Catalog) -> tuple[str, str]:
    permit = permission(book, "mirage")
    pin = directory(book.root, "configs", "private", create=False) / "pilot-version.txt"
    folder = directory(
        book.root, "datasets", "private-pilots", pin.read_text("ascii").split()[0], create=False
    )
    basis = json.loads((folder / "basis.json").read_bytes())
    split = folder / "split.json"
    if checksum(split) != basis["split"]:
        raise ValueError("split changed")
    (group,) = [g for g in json.loads(split.read_bytes())["groups"] if g["group"] == "g0"]
    (member,) = group["members"]
    (entry,) = [r for r in basis["inputs"] if r["group"] == "g0"]
    if group["partition"] != "train" or entry["sha256"] != member["digest"]:
        raise PermissionError("expected the first training group")
    return permit, member["digest"]


def decode(path: Path) -> bytearray:
    if not inspect_file(path, limit=256 * 1024**2):
        raise ValueError("empty clip")
    common = [
        "-v",
        "error",
        "-max_alloc",
        "67108864",
        "-protocol_whitelist",
        "file",
        "-f",
        "mov",
        "-enable_drefs",
        "0",
        "-use_absolute_path",
        "0",
        "-threads",
        "2",
    ]
    meta = subprocess.run(
        [
            "ffprobe",
            *common,
            "-show_entries",
            "stream=codec_type,codec_name,width,height,duration",
            "-of",
            "json",
            str(path),
        ],
        check=True,
        timeout=10,
        stdin=subprocess.DEVNULL,
        capture_output=True,
    )
    (stream,) = json.loads(meta.stdout)["streams"]
    if (
        stream["codec_type"] != "video"
        or stream["codec_name"] not in ("h264", "hevc", "av1")
        or not 320 <= stream["width"] <= 3840
        or not 180 <= stream["height"] <= 2160
        or not 15 <= float(stream["duration"]) <= 30.1
    ):
        raise ValueError("expected one silent 15-30 second video stream")
    # Keep only the middle half in each dimension. Review the whole source before use.
    raw = subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-xerror",
            *common,
            "-i",
            str(path),
            "-map",
            "0:v:0",
            "-an",
            "-sn",
            "-dn",
            "-vf",
            "fps=8,crop=iw/2:ih/2,scale=160:90,format=gray",
            "-frames:v",
            "240",
            "-f",
            "rawvideo",
            "pipe:1",
        ],
        check=True,
        timeout=45,
        capture_output=True,
    ).stdout
    if len(raw) % SIZE or not 120 <= len(raw) // SIZE <= 240:
        raise ValueError("unexpected frame count")
    return bytearray(raw)


def fit(torch, raw: bytearray, check) -> tuple[int, float, float]:
    """Masked reconstruction uses visual targets only. No actions or demo timing assumed."""
    torch.manual_seed(17)
    frames = torch.frombuffer(raw, dtype=torch.uint8).view(-1, 1, 90, 160).float().div_(255)
    # One fixed square grid mask per image keeps the training loss comparable.
    mask = torch.rand(len(frames), 1, 9, 16).lt(0.25)
    mask = mask.repeat_interleave(10, dim=2).repeat_interleave(10, dim=3)
    nn = torch.nn
    net = nn.Sequential(
        nn.Conv2d(2, 8, 5, padding=2),
        nn.ReLU(),
        nn.Conv2d(8, 8, 5, padding=2),
        nn.ReLU(),
        nn.Conv2d(8, 1, 5, padding=2),
        nn.Sigmoid(),
    )
    optimizer = torch.optim.Adam(net.parameters(), lr=0.003)

    def epoch(train):
        net.train(train)
        total = pixels = 0
        with torch.set_grad_enabled(train):
            for image, missing in zip(frames.split(8), mask.split(8), strict=True):
                check()
                x = torch.cat([image.masked_fill(missing, 0), missing.float()], dim=1)
                loss = (net(x) - image).abs()[missing].mean()
                n = missing.sum().item()
                total += loss.item() * n
                pixels += n
                if train:
                    optimizer.zero_grad()
                    loss.backward()
                    torch.nn.utils.clip_grad_norm_(net.parameters(), 1, error_if_nonfinite=True)
                    optimizer.step()
        if not pixels or not math.isfinite(total):
            raise ValueError("invalid reconstruction")
        return total / pixels

    initial = epoch(False)
    for _ in range(3):
        epoch(True)
    return len(frames), initial, epoch(False)


def run() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--reviewed-train-01",
        action="store_true",
        required=True,
        help="I reviewed the full clip, verified g0 first-person replay and consent to private fitting.",
    )
    parser.parse_args()
    book = Catalog(ROOT)
    clip = directory(ROOT, "recordings", create=False) / "train-01.mp4"
    torch = load_torch()
    torch.set_num_threads(2)
    device = select_device(torch, "cpu", ROOT)
    with gate(ROOT, "worker"), Telemetry(ROOT, torch, device) as sensor:
        start = time.monotonic()
        grant = reviewed(book)
        token, _ = book.budget.reserve(Request("recordings", 1_000_000), exclusive=True)

        def check():
            elapsed = time.monotonic() - start
            if elapsed > 120:
                raise TimeoutError("clip deadline")
            guard(sensor.sample(elapsed), book.profile, gpu=False, stop_c=78)

        try:
            check()
            inspect_file(clip, limit=256 * 1024**2)
            identity = checksum(clip)
            raw = decode(clip)
            try:
                if reviewed(book) != grant or checksum(clip) != identity:
                    raise PermissionError("review changed")
                n, before, after = fit(torch, raw, check)
                if reviewed(book) != grant or checksum(clip) != identity:
                    raise PermissionError("review changed")
                print(f"Training only, {n} frames, masked MAE {before:.6f} to {after:.6f}")
            finally:
                raw.clear()
        finally:
            book.budget.release(token)


if __name__ == "__main__":
    try:
        run()
    except Exception:
        raise SystemExit(
            "Fit stopped. Check review, clip, local tools, permissions and resources."
        ) from None
