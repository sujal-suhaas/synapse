# Beacon Lane · generated perception pilot

2026-12-31 · [Visual contract](../../specs/15-computer-vision.md) · [Driver](../../scripts/bench/vision.py)

## Prespecified comparison

Can a small visual encoder identify the side of a visible beacon in a generated forward view? This is a binary classification exercise. No participant data, recorded matches, externally supplied art or downloaded weights. One domain. Twenty sessions, each 32 frames at 8 Hz. Assign session pairs to route families before rendering. Use six families to train, two for validation and two for final scoring. Compare a command-side label against the rendered peak. Split the independent clock anchors by parity. Use a 62.5 ms timing bound. A separate optional browser practice session never enters these cohorts.

Use seed 17, two CPU threads, FP32, three epochs, batches of eight, Adam at 0.001 and gradient cap 1. Compare a three-layer CNN, a MobileNetV3 Small style backbone and a ResNet18 style backbone. All use one grayscale channel, a shared two-bin horizontal pooling design and a linear head. Train on 160 × 90 originals, then measure four validation sizes by bilinear resizing. Upscaling tests sensitivity and latency without adding image information. Rank by validation correct count, then median warm batch-one time, then parameter count. Score only the chosen configuration on the final split. A separate CPU tiny run checks fallback execution and never selects the GPU winner.

Use five warmups then 20 synchronized measurements, including normalization and transfer in end-to-end time. Measure batch throughput separately. Freeze the chosen encoder. Fit four equally sized linear probes for 80 full-batch updates at 0.03 on time, time plus generated camera yaw, pixels alone or all three. All missing channels are zero-filled across the entire treatment without a presence bit. Score the visual probe again with every odd frame replaced by its predecessor. Score fusion again without pixels. Compare against 50% balanced majority. No personal mixture, detection or gameplay performance claim. Stop on power, thermal or memory guard failure.
