# A 32-step workload on a 6 GiB laptop GPU

**P1-M03-T001 · 2026-12-29 · Windows 11 x64 build 26300.10253.** At batch 32, the two short runs averaged **8,212 sequences/s on CUDA and 2,377 on one CPU thread**. This is a 3.45× ratio for this fixed FP32 workload. Both devices preferred batch 32 among the four tested sizes. There was no learning, no saved model and no real game data.

![Mean synthetic sequence rates with both trial values for CPU and CUDA at batches 1, 8, 16 and 32](throughput.svg)

## What was timed

See the [prespecified protocol](environment-protocol.md), [inventory](host-inventory.md), [setup](../tutorials/local-setup.md) and [tensor check](qualification.md). Host hardware was a Ryzen 5 7235HS, 24 GiB RAM and an RTX 3050 6GB Laptop GPU on NVIDIA 617.42, connected to external power. CPython 3.12.16 used separate PyTorch 2.16.0+cpu and 2.16.0+cu134 wheels. The GPU reported compute capability 8.6. NumPy 2.6.0, psutil 7.2.2 and nvidia-ml-py 13.620.70 were locked. Only the CUDA profile used NVML.

Each independent launch used seed 17, one intra-op thread and no data-loader workers. Both devices used the same CPU-generated inputs, projection, tanh, GRU and head. Inputs remained resident during timed steps. Timing included checks and monitoring in the throughput denominator. Forward and backward latencies cover the synchronized operations only. Import and initialization times were excluded. The two launches per device ran sequentially with normal laptop background activity and no change to power policy.

## Repeated sweeps

There were 7,252 timed iterations across 16 shape trials. Rates are sequences/s. SD is the sample standard deviation of five block rates in sequences/s. The latency columns give p50 / p95 in milliseconds per batch step, calculated independently from all timed steps in that row. Runs A and B are separate process launches.

| Run | Batch | Steps | Seconds | Rate | SD | Forward ms | Backward ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| CPU A | 1 | 272 | 2.528 | 107.6 | 2.1 | 2.836 / 3.407 | 5.946 / 7.456 |
| CPU A | 8 | 224 | 2.535 | 707.0 | 38.0 | 3.725 / 4.895 | 6.814 / 8.580 |
| CPU A | 16 | 209 | 2.525 | 1,324.1 | 66.5 | 4.143 / 4.825 | 7.246 / 8.353 |
| CPU A | 32 | 185 | 2.551 | 2,321.1 | 18.4 | 5.064 / 5.854 | 8.291 / 9.203 |
| CPU B | 1 | 274 | 2.521 | 108.7 | 0.7 | 2.831 / 3.314 | 5.976 / 7.109 |
| CPU B | 8 | 216 | 2.540 | 680.4 | 76.0 | 3.804 / 5.513 | 6.877 / 10.217 |
| CPU B | 16 | 227 | 2.529 | 1,436.1 | 25.0 | 3.858 / 4.757 | 6.865 / 7.897 |
| CPU B | 32 | 193 | 2.538 | 2,433.4 | 30.6 | 4.802 / 5.566 | 7.896 / 8.949 |
| CUDA A | 1 | 775 | 2.512 | 308.5 | 28.6 | 0.813 / 1.260 | 1.868 / 2.802 |
| CUDA A | 8 | 726 | 2.507 | 2,316.8 | 76.0 | 0.849 / 1.271 | 2.082 / 2.818 |
| CUDA A | 16 | 677 | 2.508 | 4,318.3 | 414.1 | 0.884 / 1.726 | 2.168 / 3.240 |
| CUDA A | 32 | 684 | 2.506 | 8,734.6 | 930.1 | 0.844 / 1.793 | 2.035 / 3.290 |
| CUDA B | 1 | 672 | 2.507 | 268.1 | 40.8 | 0.885 / 1.567 | 1.990 / 3.586 |
| CUDA B | 8 | 732 | 2.510 | 2,332.8 | 66.9 | 0.831 / 1.202 | 2.006 / 2.975 |
| CUDA B | 16 | 583 | 2.517 | 3,706.1 | 214.0 | 1.053 / 1.801 | 2.447 / 3.931 |
| CUDA B | 32 | 603 | 2.509 | 7,689.8 | 778.8 | 0.984 / 2.127 | 2.364 / 3.545 |

Both sweeps on each device gave identical per-shape reference values within that device. Across devices the greatest absolute differences were 0.00000119 in mean-square output and 0.00001507 in gradient norm, both at batch 32. All shapes passed the stated combined tolerances. The GPU rates at batch 32 differed by about 12% of the faster run. Two short trials cannot establish a stable speedup for a different workload.

<details>
<summary>Cold timings and allocator peaks</summary>

The first shape encounters lazy initialization. Each subsequent cold entry is the first step for that shape in the same process. Transfer measures one input copy, including synchronization. Device allocator columns are exact peak bytes reported by PyTorch during that trial. CPU runs have no GPU transfer or allocator value.

| Run | Batch | Cold forward ms | Cold backward ms | Transfer ms | Allocated bytes | Reserved bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CPU A | 1 | 11.323 | 6.492 | — | — | — |
| CPU A | 8 | 4.629 | 7.688 | — | — | — |
| CPU A | 16 | 4.562 | 7.036 | — | — | — |
| CPU A | 32 | 5.846 | 8.505 | — | — | — |
| CPU B | 1 | 4.114 | 6.173 | — | — | — |
| CPU B | 8 | 4.524 | 7.307 | — | — | — |
| CPU B | 16 | 4.532 | 8.876 | — | — | — |
| CPU B | 32 | 7.786 | 9.441 | — | — | — |
| CUDA A | 1 | 63.631 | 46.703 | 0.390 | 8,739,840 | 23,068,672 |
| CUDA A | 8 | 20.680 | 5.305 | 0.294 | 9,606,656 | 23,068,672 |
| CUDA A | 16 | 1.438 | 2.453 | 0.289 | 10,649,600 | 25,165,824 |
| CUDA A | 32 | 2.871 | 2.182 | 0.505 | 12,754,944 | 25,165,824 |
| CUDA B | 1 | 55.330 | 41.071 | 0.259 | 8,739,840 | 23,068,672 |
| CUDA B | 8 | 23.132 | 5.696 | 0.280 | 9,606,656 | 23,068,672 |
| CUDA B | 16 | 1.637 | 2.752 | 0.224 | 10,649,600 | 25,165,824 |
| CUDA B | 32 | 1.328 | 2.615 | 0.337 | 12,754,944 | 25,165,824 |

</details>

### Resource context

RSS is peak sampled working-set size of the diagnostic process and its descendants. RAM and GPU free memory are sampled minima. CPU percentage is the mean of available aggregate readings, including other system work. GPU counters include the display and other users of the card. Each shorter trial forces additional samples at phase and block boundaries.

| Run | Samples | RSS bytes | Free RAM bytes | Free GPU bytes | Peak °C | Peak W | CPU % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| CPU A | 30 | 223,088,640 | 13,904,769,024 | — | — | — | 30.0 |
| CPU B | 30 | 223,739,904 | 13,835,902,976 | — | — | — | 31.8 |
| CUDA A | 30 | 1,052,094,464 | 12,935,667,712 | 4,872,126,464 | 60 | 12.28 | 31.9 |
| CUDA B | 30 | 1,052,573,696 | 12,520,271,872 | 4,722,974,720 | 61 | 12.35 | 44.1 |

No thermal or power-brake event was detected in either GPU sweep. CPU-only runs do not load NVML. CPU temperature was unavailable. Whole-device figures and point samples cannot replace allocator accounting or exclude short transients between samples.

## Ten minutes at batch 32

The [selection rule](environment-protocol.md#decision-rule) favored batch 32 on both devices. Even the slower CUDA trial at this size exceeded both trials at batch 16. With FP32, one intra-op thread and no data loader, the sustained CUDA run completed **4,796,352 sequences in 600.025 timed seconds**. Its average was **7,993.6 sequences/s**. The final minute was **1.80% slower** than the first, inside the 10% investigation threshold.

| Minute | Steps | Sequences/s | Samples | CPU % | GPU % | Power W | GPU °C |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 15,770 | 8,410.4 | 59 | 35.2 | 29.7 | 8.30 | 60–62 |
| 2 | 14,965 | 7,981.3 | 60 | 41.3 | 30.0 | 8.69 | 62–65 |
| 3 | 16,595 | 8,850.2 | 60 | 33.3 | 35.7 | 6.72 | 63–64 |
| 4 | 15,959 | 8,511.1 | 60 | 37.3 | 34.2 | 6.93 | 63–65 |
| 5 | 14,202 | 7,574.0 | 60 | 50.1 | 31.2 | 8.60 | 65–68 |
| 6 | 13,899 | 7,412.3 | 60 | 50.9 | 30.9 | 9.40 | 67–69 |
| 7 | 13,439 | 7,167.1 | 60 | 55.6 | 30.6 | 9.99 | 68–71 |
| 8 | 13,914 | 7,420.6 | 60 | 52.4 | 28.9 | 9.97 | 70–72 |
| 9 | 15,656 | 8,349.5 | 60 | 36.7 | 30.1 | 9.45 | 70–71 |
| 10 | 15,487 | 8,259.4 | 60 | 37.7 | 30.6 | 9.47 | 70–72 |

Temperature is the observed range. CPU, GPU and GPU power are arithmetic means of available samples between successive block records, starting at the first timing marker. They include other system load. The slowest minute was 14.8% below the first. Aggregate CPU use rose during minutes 5–8 and then fell. Throughput recovered while the GPU remained warm. These readings do not identify what caused the variation.

The sample standard deviation across ten block rates was 567.5 sequences/s. Across 149,886 timed steps, forward p50 / p95 was 0.930 / 1.806 ms and backward was 2.217 / 3.615 ms. The first cold step took 72.158 ms forward and 35.175 ms backward. The initial copy took 0.497 ms. The process also completed one cold step and ten warm-up steps outside timed blocks.

### Headroom and stop conditions

There were 604 samples including setup and boundaries. The longest gap was 1.120 s. All readings showed external power. The first CPU utilization sample was unavailable by design. GPU utilization averaged 31.2%, and GPU power averaged 8.73 W with a peak of 14.973 W. No thermal warnings, hardware power-brake events, numerical failures or interruptions were recorded. After the run the reservation book contained no holds.

| Counter | Observed | Guard |
| --- | ---: | ---: |
| GPU temperature | 72 °C peak | Stop at 80 °C |
| PyTorch allocated | 12,754,944 bytes peak | Included in reservation |
| PyTorch reserved | 25,165,824 bytes peak | Below 4,500,000,000 bytes |
| GPU used, entire device | 1,778,536,448 bytes peak | Check free memory independently |
| GPU free | 4,663,914,496 bytes minimum | At least 1,500,000,000 bytes |
| Process tree RSS | 1,048,489,984 bytes peak | Below 16,000,000,000 bytes |
| System RAM available | 11,979,313,152 bytes minimum | At least 4,000,000,000 bytes |
| Project volume free | 352,513,650,688 bytes minimum | At least 75,000,000,000 bytes |

Use batch 32 as a starting point for **this diagnostic only**. Retain the CPU reference. Requalify when the workload, runtime, driver or cooling conditions change. A later data loader, optimizer or checkpoint writer needs its own memory and stability test.

### Pressure recovery

The CPU and GPU pressure exercises each rejected batches 32 and 16 by design, then completed a real finite step at batch 8. The refusal limit and interruption recovery also have [fixture coverage](../../tests/smoke/test_benchmark.py). No real memory exhaustion was induced. These exercises used the runner before its first commit, with local IDs `6996387255da415382f1328d2917441e` and `8f6aca4c9b6547b184ae9772e68ab33f` respectively. Timed trials kept their original batch throughout.

## Reproduction record

The [diagnostic revision](https://github.com/sujal-suhaas/synapse/commit/13bb997d85244e4639a17d5fd9e3751218a1c6f3) fixes the workload, profile and protocol used in all five timing runs. Follow the [setup and reproduction steps](../tutorials/local-setup.md#reproduce-the-synthetic-workload) to repeat them. Times are UTC. Import is the time to load PyTorch and set the thread count. Ready includes import, device verification, the analytical control and module initialization. IDs refer to local traces whose contents remain private.

| Run | Start UTC | Import s | Ready s | Trace ID |
| --- | --- | ---: | ---: | --- |
| CPU A | 10:08:16 | 2.974 | 3.015 | `a767d5674456440e8338071c5f3dec47` |
| CPU B | 10:08:32 | 3.112 | 3.157 | `fe6b259f0f3d46a8bc2a1a34d3e2c332` |
| CUDA A | 10:08:47 | 3.490 | 6.044 | `1e915c9280cb4dac94ce4170a6c87aa9` |
| CUDA B | 10:09:06 | 3.318 | 5.837 | `51b71c1b33d842da9c8154d7d71a461a` |
| CUDA sustained | 10:09:39 | 3.184 | 5.712 | `0e97239384ec4af4a4d9aa5b4aa6e36e` |

| SHA-256 input | Digest |
| --- | --- |
| [Lock](../../uv.lock) | `d720956f45c065dda48a97cb03c896491dfef1915e94aef24f31e6019b99e8a7` |
| [Workload](../../src/synapse/monitoring/workload.py) | `22acfed0b30ddff195f3fd85b5055a66c2155fe97330f7b300a7ae6af3c8f508` |
| [Protocol settings](../../configs/hardware/diagnostic.json) | `2e163a8df3532a87d35adcaa6ef93859b293e99312a4809632fdf73dc8a230a8` |
| [Resource limits](../../configs/hardware/laptop.json) | `fb9147c060a3db0a5f5833138e7f3b0087571c9f6f61f59d1ab88aca7e1428c9` |

Only this small, resident, FP32 diagnostic is covered. No parser, checkpoint, private recording, model fitting, interactive workload or accuracy evaluation was included. Do not use these rates as a forecast of training speed.
