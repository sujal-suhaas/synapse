"""Optional local check using only generated video and the CPU profile."""

import runpy
import subprocess
import tempfile
from pathlib import Path

bench = runpy.run_path(str(Path(__file__).resolve().parents[2] / "scripts/bench/replay_clip.py"))
torch = bench["load_torch"]()
torch.set_num_threads(2)
with tempfile.TemporaryDirectory() as folder:
    for mode in ("audio", "short", "valid"):
        path = Path(folder) / (mode + ".mp4")
        args = [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "testsrc2=size=320x180:rate=8",
        ]
        if mode == "audio":
            args.extend(["-f", "lavfi", "-i", "anullsrc"])
        subprocess.run(
            [
                *args,
                "-t",
                "1" if mode == "short" else "15",
                "-c:v",
                "libx264",
                "-threads",
                "2",
                str(path),
            ],
            check=True,
        )
        try:
            raw = bench["decode"](path)
        except ValueError:
            if mode == "valid":
                raise
            continue
        assert mode == "valid"
        n, before, after = bench["fit"](torch, raw, lambda: None)
        assert n == 120 and after < before
        raw.clear()
        print(
            f"Generated fixture, {n} frames, masked MAE {before:.6f} to {after:.6f}. Audio and short clips rejected."
        )
