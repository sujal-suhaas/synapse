# Beacon Lane · generated perception pilot

2026-12-31 · [Visual contract](../../specs/15-computer-vision.md) · [Driver](../../scripts/bench/vision.py)

## Prespecified comparison

Can a small visual encoder identify the side of a visible beacon in a generated forward view? This is a binary classification exercise. No participant data, recorded matches, externally supplied art or downloaded weights. One domain. Twenty sessions, each 32 frames at 8 Hz. Assign session pairs to route families before rendering. Use six families to train, two for validation and two for final scoring. Compare a command-side label against the rendered peak. Split the independent clock anchors by parity. Use a 62.5 ms timing bound. A separate optional browser practice session never enters these cohorts.

Use seed 17, two CPU threads, FP32, three epochs, batches of eight, Adam at 0.001 and gradient cap 1. Compare a three-layer CNN, a MobileNetV3 Small style backbone and a ResNet18 style backbone. All use one grayscale channel, a shared two-bin horizontal pooling design and a linear head. Train on 160 × 90 originals, then measure four validation sizes by bilinear resizing. Upscaling tests sensitivity and latency without adding image information. Rank by validation correct count, then median warm batch-one time, then parameter count. Score only the chosen configuration on the final split. A separate CPU tiny run checks fallback execution and never selects the GPU winner.

Use five warmups then 20 synchronized measurements, including normalization and transfer in end-to-end time. Measure batch throughput separately. Freeze the chosen encoder. Fit four equally sized linear probes for 80 full-batch updates at 0.03 on time, time plus generated camera yaw, pixels alone or all three. All missing channels are zero-filled across the entire treatment without a presence bit. Score the visual probe again with every odd frame replaced by its predecessor. Score fusion again without pixels. Compare against 50% balanced majority. No personal mixture, detection or gameplay performance claim. Stop on power, thermal or memory guard failure.

## Corrected run · 2026-12-31

Windows 11 x64, Ryzen 5 7235HS, 24 GiB RAM, RTX 3050 Laptop 6 GiB. CPython 3.12.16 and PyTorch 2.16.0, CPU or CUDA 13.4. Existing isolated environments, external power, exclusive worker, 8 MB reservation per run, 420 s deadline, 78 °C stop. cuDNN benchmarking off and deterministic convolution requested. [How to reproduce](../tutorials/vision.md).

### Timing audit

There were 384 training, 128 validation and 128 test frames from 12, 4 and 4 sessions respectively. The 10 family identifiers keep pairs together. All 640 command labels agreed with the beacon geometry and visible peak. No gaps, duplicates or exclusions in this generated input. The clock simulation used 200 ppm drift, a 3 ms offset and commands 2 ms before presentation. Each session supplied five calibration anchors and four independent noisy audit anchors. Across 80 audit residuals the nearest-rank p50 was 0.599 ms, p95 was 1.144 ms and maximum was 1.179 ms. A separate 32-frame sweep kept all labels aged 0 or 62.5 ms and rejected all at 62.501 ms or 1 µs in the future. These bounds describe a synthetic clock only.

### Validation on CUDA

All rows have 128 examples, 64 per class. Preprocessing and end-to-end latency are milliseconds. Throughput uses batches of eight. Peaks below cover an entire architecture, including training. All models started from scratch.

| Encoder | Width | Correct | Pre median | Total median | Total p95 | Frames/s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Tiny | 160 | 128 | 0.121 | 0.956 | 1.288 | 4617.805 |
| Tiny | 224 | 128 | 0.422 | 1.240 | 1.870 | 3155.087 |
| Tiny | 320 | 128 | 0.429 | 1.710 | 2.473 | 1189.617 |
| Tiny | 416 | 128 | 0.556 | 1.370 | 1.954 | 1012.854 |
| Mobile | 160 | 128 | 0.175 | 12.129 | 13.981 | 600.421 |
| Mobile | 224 | 128 | 0.657 | 17.474 | 21.756 | 510.598 |
| Mobile | 320 | 123 | 0.788 | 15.034 | 17.418 | 441.627 |
| Mobile | 416 | 86 | 1.295 | 14.625 | 15.593 | 372.635 |
| Residual | 160 | 128 | 0.189 | 7.095 | 7.561 | 1130.205 |
| Residual | 224 | 128 | 0.822 | 8.219 | 10.341 | 875.301 |
| Residual | 320 | 128 | 0.812 | 8.572 | 10.292 | 685.434 |
| Residual | 416 | 128 | 1.055 | 9.100 | 11.193 | 462.955 |

| Encoder | Parameters | Fit seconds | GPU allocated peak, bytes | GPU reserved peak, bytes |
| --- | ---: | ---: | ---: | ---: |
| Tiny | 5,002 | 3.230 | 15,733,760 | 27,262,976 |
| Mobile | 926,714 | 8.086 | 58,863,616 | 90,177,536 |
| Residual | 11,172,290 | 6.230 | 245,467,648 | 448,790,528 |

Fit time includes a 12 ms pause per GPU update. The CUDA run took 28.574 s through measurement with peak sampled RSS 1,761,058,816 bytes, peak sampled temperature 65 °C and 5,135 bytes of JSON. The independent CPU fallback took 5.529 s with peak sampled RSS 345,477,120 bytes and 2,659 bytes of JSON. Tiny at 160 scored 128/128 on CPU validation with 0.027 ms median preprocessing, 0.481/0.722 ms total p50/p95 and 7,719.819 frames/s. CPU was faster here. Short timing windows and system load limit comparisons.

### What the image added

The selected 160 × 90 tiny model classified all 128 held-out examples correctly. Left and right each had precision and recall 1.00. Each lighting condition and each occlusion condition scored 64/64. Matrices list true left then true right, predicted left then right. Every perfect row had `[[64,0],[0,64]]`. The two imperfect validation matrices for Mobile at 320 and 416 were `[[59,5],[0,64]]` and `[[47,17],[25,39]]`.

| Frozen probe on the same 128 examples | Correct | Confusion |
| --- | ---: | --- |
| Time alone | 64 | `[[32,32],[32,32]]` |
| Time and camera yaw | 64 | `[[32,32],[32,32]]` |
| Image alone | 128 | `[[64,0],[0,64]]` |
| Image with time and yaw | 128 | `[[64,0],[0,64]]` |
| Repeat previous even image on odd frames | 128 | `[[64,0],[0,64]]` |
| Combined probe with image removed | 65 | `[[64,0],[63,1]]` |

CPU and GPU agreed on these counts. Each probe had the same 50 inputs and two outputs. The 48-value FP32 embedding buffer took 122,880 bytes and expired with the run. Session cache tests also cover withdrawal and changes to the transform or encoder. No reusable embeddings or images were published.

One correction followed initial scoring. The skipped arm accidentally received normalized time despite the image-only probe training with a zero time channel. A regression test now compares every column to the preceding even visual input. Both profiles were rerun without changing the split, model choice rule or training settings. Scores were unchanged. The repeat used the same data and offers no independent replication.

The side changes every four frames, always on an even frame. Holding the previous even frame cannot miss a transition here. Yaw shifts the beacon by at most five pixels and does not determine its side. Four test sessions from two synthetic families and one seed cannot establish transfer. Personal mixture was omitted. There was no detection study, personal learning, action inference or gameplay benchmark.
