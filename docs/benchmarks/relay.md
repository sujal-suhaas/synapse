# Headless relay measurements

2026-12-31 · Phase 9 · [Benchmark script](../../scripts/bench/relay.py) · [Protocol](README.md)

## Workload

Windows x64, Ryzen 5 7235HS with four cores and eight logical CPUs, 24 GiB installed RAM, CPython 3.12.16, psutil 7.2.2, external power. Generated data only. Python floating point, no neural inference, GPU work or rendering. Use `.\.venv\Scripts\python.exe -I -B scripts/bench/relay.py --sustain` from the checkout root. Run identity is the local folder under `storage/simulation/bench`. The private manifest records the UTC start, workload hashes, lock and revision. A digest check compares final observations and completed-episode counts for every workload lane. Separate regression tests check every replay frame.

Each worker count starts a fresh spawn pool. The startup column includes setup and 4,096 warm-up decisions. Each of five timed blocks uses sixteen lanes of 1,024 decisions at seeds 17–32, alternating Switchyard and Foundry. Reset on capture, defeat, timeout or truncation. Each block completes 120 episodes, with partial runs at the end of lanes. Rate includes controller, observations, resets and dispatch. Latency samples every 64th decision including control selection and both substeps, excluding reset and dispatch. The sweep samples 1,280 latencies per count. Memory sums sampled parent and child resident bytes and can double-count shared pages.

A stable count has population coefficient of variation at most 15% across the five throughput measurements and sampled p95 below 2,000 µs. Choose the smallest stable count within 3% of the highest median. Only include sixteen workers on hosts with at least sixteen logical CPUs. Stop if the process tree exceeds 2 GB, elapsed time exceeds 960 s, power disconnects or the hardware guard trips. Reserve 10 MB for the run. CPU temperature was unavailable. Preserve normal vendor controls.

## Measured sweep

| Workers | Median decisions/s | Episodes/s | Variation | p50 µs | p95 µs | Peak sampled bytes | Startup s |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 3,835.8 | 28.09 | 2.83% | 234.50 | 444.50 | 56,315,904 | 1.534 |
| 2 | 6,298.3 | 46.13 | 2.39% | 259.50 | 529.50 | 82,976,768 | 1.024 |
| 4 | 12,060.6 | 88.33 | 2.98% | 257.60 | 562.30 | 135,548,928 | 0.781 |
| 8 | 17,278.5 | 126.55 | 3.23% | 308.35 | 963.00 | 241,397,760 | 0.924 |

All four counts qualified. Eight gave the highest aggregate rate while one had the lowest single-decision latency. A preliminary short run also selected eight, with a median of 19,913.0 decisions/s. Use the repeated sweep above for comparison. The difference between sweeps is a reason to avoid treating a peak rate as a guarantee.

## Sustained run

The selected count repeats the same fixed blocks for at least 600 seconds with a fresh pool. Compare equal first and last fifths of completed blocks. Local editing and focused checks can affect timing. The workload does not establish a training or accelerator budget.

Run starting 2026-12-30 20:33:04 UTC, local date 2026-12-31, revision `fb13bf9`. Verified the saved workload inventory at completion. The eight-worker pool completed 594 blocks in 600.756 s, totalling 9,732,096 decisions and 71,280 completed episodes. Mean rates were 16,199.8 decisions/s and 118.65 episodes/s. Sampled p95 decision latency was 1,044.1 µs. Peak sampled resident memory was 244,666,368 bytes. The first 118 blocks averaged 16,424.6 decisions/s and the last 118 averaged 16,979.8. The run completed without a guard stop or lane mismatch and released the reservation. Use eight for this bounded headless workload. Recheck after changing the controller or adding training.
