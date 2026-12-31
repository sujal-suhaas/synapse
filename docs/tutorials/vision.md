# Visual practice and private replay files

Follow [console setup](command-center.md). If the server predates this branch, wait for jobs to finish, quit with `q`, restart `.\.venv\Scripts\synapse.exe console` and pair again. Open **Datasets → Vision**.

## Beacon Lane

1. Inspect the generated 160 × 90 lane. The page constructs each frame in isolation. It never requests desktop, game, microphone or camera access.
2. Labels are optional. They describe the generated beacon side. Confirm local review and choose **Start recording**. The status and **Stop now** appear during recording.
3. Stop early or wait four seconds. The target is 8 Hz with a maximum of 32 frames. Review the frame slider, elapsed time, missed slots and session history. Up to 1,843,200 RGBA bytes plus metadata are held in browser memory.
4. **Withdraw and clear** clears the frame buffers and labels. The local history records the withdrawal until the panel is closed or a new session replaces it. Leaving the panel clears the session. Focus loss or source changes during recording discard the take. Start again with fresh consent. There is no session export, upload, model fitting or permanent history.

The comparison below the controls reads [generated measurements](../experiments/beacon.md) from the local machine. Select a validation size to compare latency and correct counts. The held-out panel always shows the configuration selected by validation. An empty result means no complete CUDA comparison is available.

## Reproducing the generated study

Use the [qualified profiles](../benchmarks/qualification.md), external power, available storage and an idle worker. Run the commands sequentially from the root after confirming local compute approval. These generate new private study folders. The browser check expects a complete current CUDA study, a built console and local Playwright.

```powershell
.\.venv-cpu\Scripts\python.exe -I -B tests/vision/verify_inputs.py
.\.venv-cpu\Scripts\python.exe -I -B scripts/bench/vision.py cpu
.\.venv-cuda\Scripts\python.exe -I -B scripts/bench/vision.py full
python -B tests/ui/verify_vision.py
```

## Separate replay training check

No game control or desktop capture is implemented. Review [source use](../research/demos-and-rights.md), including permission for rendering, private recording and fitting on the resulting images. Use only a trusted local recording you reviewed in full. The first training group in the pinned pilot must be `g0`. Verify its identity manually, since pixels alone cannot establish provenance.

Record one uninterrupted normal-speed first-person segment of 15–30 seconds with a game-only recorder. Exclude spectator x-ray, HUD identifiers, chat, overlays, notifications, other windows and audio. Stop and discard any uncertain take. Save a silent, single-stream H.264, HEVC or AV1 MP4 under `recordings/train-01.mp4` in the ignored project folder. Use 320 × 180 through 3840 × 2160 and at most 256 MiB. Never commit recordings.

For an OBS source, inspect the video streams and review the intended segment. A muted recording can still contain an audio track. Make a separate video-only copy with audio and metadata removed, preserving the original. Trim away camera switches and overlays. Review every retained crop and reject ambiguous views. Keep the frame geometry unchanged when masking the outer HUD because the worker crops the center again. Keep the source identity, permission check, preparation settings and results in the private run ledger.

With trusted local FFmpeg and FFprobe on PATH, run the generated decoder test first. The second command affirms the source, review and permission for one fit. Omit it without that approval.

```powershell
.\.venv-cpu\Scripts\python.exe -I -B tests/vision/verify_replay_clip.py
.\.venv-cpu\Scripts\python.exe -I -B scripts/bench/replay_clip.py --reviewed-train-01
```

The worker checks the existing private training grant and split, decodes the center half of each dimension at 8 Hz, and trains on at most 240 grayscale 160 × 90 crops. Seed 17, two CPU threads, three passes, batches of eight, Adam at 0.003. The model receives masked pixels and a mask channel. It predicts missing intensities under a fixed random mask of 10 × 10 blocks with probability 0.25. The local output compares training mean absolute error before and after fitting. One training clip gives no held-out score, action labels, verified demo timestamps or personal transfer result. No checkpoint, decoded frame or study file persists. Keep the original private and respect its retention terms. Stop with Ctrl+C to withdraw during a fit. Never rerun on revoked material.
