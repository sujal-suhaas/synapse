# How quickly does the console respond during a job?

**P2-M02-T002 · 2026-12-30 local time · [Measured commit 6ab9fdb](https://github.com/sujal-suhaas/synapse/commit/6ab9fdb8366249a6d097b6b465009e32277a6c68).** All six keyboard comparisons met the [prespecified target](console-protocol.md) of p95 below 100 ms. The slowest was **38.7 ms** when filtering a full list at 1920×1080. The run confirmed 900 keyboard changes and 300 snapshot responses. No input changes, events or sensor frames were missed.

![Filter, focus and timeline p95 ranged from 31.8 to 38.7 milliseconds across both viewports, below the 100 ms target.](console-latency.svg)

## What a user would notice

A local filter, focus change or selected timestamp generally changed within two browser frames. A confirmed job update took longer to arrive. Across **1,487 ordered events**, the catalog timestamp to the browser test callback took a median of **138.351 ms**, p95 **251.545 ms** and maximum **281.15 ms**. This includes commit, server polling, transport and callback scheduling. The final socket cursor matched the authoritative snapshot. There were zero duplicates and zero gaps.

Keep the last confirmed block visible while a command is in flight. A quick visual response to a key cannot establish that a worker has paused. Wait for the acknowledged state as described in the [operating guide](../tutorials/command-center.md).

## Repeated measurements

Both sizes used a 50-row Jobs view, 298 visible readings when entering the five-minute timeline and a separate active extended job. At each size the [driver](../../tests/ui/measure_console.py) ran ten warm-ups per action and then five blocks of 30. Warm-ups are excluded. The table uses median p50, pooled nearest-rank p95, the lowest and highest of five block p95 values, and the single slowest observation. All time columns are milliseconds.

| Viewport | Action | n | p50 | p95 | Block p95 range | Maximum | Target |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 1366×768 | Filter jobs | 150 | 30.100 | 33.100 | 32.600–35.000 | 37.600 | Met |
| 1366×768 | Move focus | 150 | 30.600 | 31.900 | 31.600–32.200 | 37.100 | Met |
| 1366×768 | HTTP snapshot | 150 | 9.700 | 12.000 | 11.700–13.500 | 23.900 | Separate |
| 1366×768 | Inspect sample | 150 | 30.600 | 31.900 | 31.700–32.500 | 33.000 | Met |
| 1920×1080 | Filter jobs | 150 | 29.850 | 38.700 | 34.400–44.600 | 49.000 | Met |
| 1920×1080 | Move focus | 150 | 30.650 | 32.700 | 31.900–35.400 | 35.700 | Met |
| 1920×1080 | HTTP snapshot | 150 | 9.700 | 11.800 | 10.400–13.200 | 21.100 | Separate |
| 1920×1080 | Inspect sample | 150 | 30.700 | 31.800 | 31.600–32.300 | 34.400 | Met |

The browser measured from trusted keydown until the next animation frame after a frame with the expected change. This gives a paint opportunity. Physical keyboard delay, panel scanout and human perception are outside the measurement. Snapshot reads used an authenticated local fetch through JSON decoding. The 100 ms target applies only to the local keyboard actions. Filtering at 1920×1080 had the widest spread and the slowest block p95 of 44.6 ms. A single trial in a fixed viewport order cannot establish a causal effect of resolution.

## Workload and recovery

- Starting the guarded service, launching Chromium and successfully pairing took **3452.150 ms**. The trial clock from page creation through final checks measured **743.795 s**. It overlaps pairing. The 50 completion intervals totaled 699.135 s. Their median was 13.970 s, p95 14.577 s and maximum 18.660 s. The first includes initial dispatch. These intervals include polling and worker startup.
- The coordinator allowed one active CPU job and up to three outstanding checks in the timing driver. Each quick check committed 24 blocks of 128 generated one-dimensional paths with seed 17 plus the block number starting at zero. Each block included a 0.5 s wait. The constant-velocity extrapolation covered eight ticks at 16 Hz. All 50 verified outputs gave the same mean absolute error of 30.066080729 mm. This result checks repeatability on generated inputs. It says nothing about a trained model or real players.
- Each extended job remained active through its measured blocks and stopped at the operator's request. The temporary checkout-level timing reservation was 32 MiB. Each disposable job reserved 2 MiB. The service and browser exited and the checkout had zero outstanding reservations.
- A separate [browser check](../../tests/ui/verify_console.py) lost the response after a successful start, recovered the original receipt and found one job. Dropping snapshot reads disabled writes until reconnection. The same job saved more blocks with all tabs closed. Other checks covered a queued stop, pause and resume, a linked retry, two-tab preference conflicts and sign-out. The [worker tests](../../tests/storage/test_supervisor.py) also exercised an injected thermal warning, a saved pause and explicit resume.

## Host and sampling limits

Windows 11 x64 build 26300.10253, Ryzen 5 7235HS with four cores and eight logical processors, 24 GiB installed RAM, RTX 3050 6GB Laptop GPU with 6 GiB dedicated memory and NVIDIA 617.42. External power remained connected. The project volume reported 352,040,845,312 free bytes immediately before the trial. Normal vendor controls stayed enabled. The host and GPU counters include background activity and display load. No tensor framework was required.

| Counter | Unit | Valid n | Minimum | Median | Maximum |
| --- | --- | ---: | ---: | ---: | ---: |
| Test process tree RSS | bytes | 737 | 523,530,240 | 701,808,640 | 967,852,032 |
| Available host RAM | bytes | 737 | 13,493,530,624 | 14,191,398,912 | 14,990,831,616 |
| Free project volume | bytes | 737 | 352,040,456,192 | 352,040,615,936 | 352,040,751,104 |
| Host CPU load | % | 736 | 1.9 | 18.3 | 82.4 |
| Device GPU load | % | 737 | 0 | 20 | 80 |
| GPU temperature | °C | 737 | 54 | 59 | 64 |
| GPU power | W | 737 | 3.44 | 4.331 | 11.968 |
| Free device memory | bytes | 737 | 4,613,619,712 | 4,881,514,496 | 4,994,584,576 |
| CPU temperature | °C | 0 | Unavailable | Unavailable | Unavailable |

The 737 timestamped frames ran from 20:11:43.583 to 20:24:07.255 UTC. Sampling changed from the two-second default to one second on pairing. The 736 observed gaps had a median of 1011 ms and maximum of 1642 ms. The sequence was continuous. The first CPU and disk rates needed a second observation. CPU temperature had no verified provider. RSS sums the driver, service, browser and child processes sampled at retrieval. Shared pages can be counted more than once and shorter peaks can escape sampling.

Before this trial an inventory at 18:23 UTC found **89 °C and active GPU thermal slowdown**. Timing preflight refused to start and left no reservations. After cooling, a fresh inventory and functional verification preceded a short rehearsal. Neither rehearsal contributed any timing samples here. During the full trial every measured vendor thermal and power-brake flag was clear.

## Reproduction record

Follow the [locked build](../tutorials/command-center.md) and [timing protocol](console-protocol.md). The service used CPython 3.12.16, FastAPI 0.170.1, Uvicorn 0.58.0, Pydantic 2.14.4, psutil 7.2.2 and nvidia-ml-py 13.620.70. The production client used Node.js 26.13.1, npm 11.20.0, React 19.3.1, TypeScript 7.1.2 and Vite 8.4.6. The private driver used CPython 3.12.10, psutil 7.2.2, Playwright 1.65.1 and headless Chromium 158.0.8127.18 with reduced motion.

Trial `0131e995eb504ace8f8ca70755efcb0d` began at **2026-12-29 20:11:41.618 UTC**. The [reader](../../scripts/bench/console_report.py) verified digests, counts, completion, output agreement, measurements and operating limits. An independent calculation matched the pooled and per-block percentiles. Regeneration matched the chart bytes. Raw traces and browser captures stay private.

| Input | SHA-256 |
| --- | --- |
| [Python lock](../../uv.lock) | `47f4523446a148a3da9b98ea71606f109ae5154f3ee473651ad48fa2d1159f28` |
| [npm lock](../../frontend/package-lock.json) | `268d3bcfe4118bb135d305d18cc1ed0abec1db2320f8beb74095aa45f63f5f16` |
| [Timing driver](../../tests/ui/measure_console.py) | `b4ab9e1b6879a7fc2969ad79996fc7f20cd500c5fb406600880c0235a82fe892` |
| [Worker](../../src/synapse/core/jobs/runner.py) | `aed51dc005b6a21a62ec804e16e798599dec1cc4b9f967011c15db4d14e9b18c` |
| [Generated paths](../../src/synapse/core/jobs/domain.py) | `eaf638bdc7bc4a87706656df38e8d7c1564c29e478c4e810994877f9c46c153f` |
| [Laptop profile](../../configs/hardware/laptop.json) | `fb9147c060a3db0a5f5833138e7f3b0087571c9f6f61f59d1ab88aca7e1428c9` |
| Compiled JavaScript | `eb06c570ffaa9bc74bbefbad5d4de4f71df846707d2a8b4fc626990d1e709b89` |
| Compiled CSS | `90421c4277a38a61d4666d8efc3e46529a44695c9a01d96329a54cebfcb41b79` |

Repeat when the client, browser, worker, sampling policy or machine changes. The next useful comparison is an interactive desktop session at physical display zoom. These numbers cover one headless Windows setup with generated jobs.
