# Console responsiveness protocol

**P2-M02-T002 · 2026-12-30 · Set before the full trial.** Can a person still filter jobs, move focus and inspect a measured point while a local worker is running? The [interaction target](../architecture/command-center.md#acceptance-checks-for-implementation) is a p95 below 100 ms for each kind of local action at both laptop sizes. Check the service and event stream separately.

The [first full result](phase-2.md) records this procedure on the Windows laptop. Keep its viewport order, job sizes and interval when comparing a later build.

## Preconditions

1. Follow [local setup](../tutorials/local-setup.md) and [build the console](../tutorials/command-center.md). Record the current revision, Python and frontend lock digests and the build digests. Use the selected Windows laptop, normal power settings and an existing Python with psutil, Playwright and matching Chromium. Keep other benchmark runs and the operator service closed.
2. Refresh the aggregate [host inventory](host-inventory.md). Keep unrelated application names, contents, device identifiers, recordings, live URLs, input codes and logs out of all evidence. The [browser test](../../tests/ui/verify_console.py) must pass first, including normal pacing, a delayed receipt, concurrent edits, keyboard access, tab closure and recovery after an outage.
3. Use the [timing driver](../../tests/ui/measure_console.py) on the compiled client. It creates an isolated catalog and a fresh headless browser context with reduced motion, an ephemeral loopback listener and no external requests. It reads real counters and runs the same worker as the console. The checkout accounts for 32 MiB of temporary headroom during the trial. Individual test jobs reserve 2 MiB in the disposable catalog. No torch framework, learned weights, demo files or games are involved.
4. Stop on a device thermal warning or power brake, GPU temperature at or above 75 °C on the selected adapter, missing critical readings, loss of verified external power, insufficient available RAM (4 GB), process-tree RSS of 16 GB or more, free space below 75 GB, stale telemetry, a stalled job, inconsistent outputs or a nonfinite measurement. A missing CPU temperature is reported separately. On a CPU-only host leave GPU results unavailable. Never suppress a warning or modify vendor controls to make a run pass.

## Measurement order

Run the following from the checkout root. The rehearsal exercises the harness on short histories. Exclude rehearsal values from the report.

```powershell
python -B tests/ui/measure_console.py --smoke
python -B tests/ui/measure_console.py
```

- Include service startup, preflight, browser launch and successful pairing in the cold measurement. Request one-second readings. Fill the 50-job priority window with 50 ordinarily paced quick checks. Keep up to three outstanding. Each completed job must have a verified output and the same mean absolute endpoint error. Use seed 17 plus block index, 24 blocks of 128 one-dimensional paths, eight ticks at 16 Hz and a 0.5 s wait per block. Record the intervals between observed completions, including queue and polling overhead. Stop if a quick check stalls for 40 seconds. Allow 25 minutes for the trial.
- At 1366×768, then 1920×1080 CSS pixels, use a new extended CPU job. Require the same job to remain running across every measured block. Use the 50-row Jobs list and the five-minute hardware view with at least 286 timestamped readings. Do not populate a dashboard with invented samples.
- For each size, run filter, focus, HTTP snapshot and timeline checks in that order. Do ten warm-up actions followed by five blocks of 30 measured actions per category. Toggle an empty search and a nonmatching character, tab between the filter controls in both directions, read the authenticated snapshot and move left and right on the timeline. Check that each input changes the expected DOM state. Stop the extended check after the last block at each size.
- Measure from the browser keydown handler to the second animation frame after requesting feedback, requiring the expected change at the first qualifying frame. This includes a paint opportunity. It cannot measure physical key travel or panel scanout. Time HTTP separately from fetch start through JSON decoding in the browser. For events use local wall time from the catalog timestamp to the Playwright callback. This includes database commit, the server polling interval and harness scheduling. Check the final event cursor, gaps, duplicates and telemetry sequence independently.
- Use milliseconds, the median and the nearest-rank 95th percentile. Show the range of the five block p95 values as well as the pooled result. Record peak sampled process-tree RSS including the driver, service, worker and test browser. Include minimum free space and available RAM, GPU thermal evidence and any missed or unsupported measurements. Never interpret host-wide GPU load as work attributable to a CPU job.

## Evidence boundary

A complete trial contains 900 local actions plus 300 snapshot reads. Keep private traces in `.runtime/diagnostics/console`. A partial run, a client mismatch or a failed check cannot support a performance claim. Report the stage and reason before retrying. Publish only reviewed aggregates. Repeat after changing the renderer, sampling policy, browser, hardware or worker workload.

The driver prints an opaque trial ID. A clean exit promotes the private `.partial` file to `.json`. Use the 32 lowercase hexadecimal characters as `$run`. Leave partial traces intact.

```powershell
.\.venv\Scripts\python.exe -B scripts/bench/console_report.py $run
.\.venv\Scripts\python.exe -B scripts/bench/console_report.py $run --svg
```

The [reader](../../scripts/bench/console_report.py) checks the lock, driver and compiled asset digests. It rechecks worker outputs, counts, dense histories, block structure, event and sample continuity, timing values and headroom. Smoke runs cannot be reported. The SVG is emitted as UTF-8. On Windows PowerShell 5.1 preserve its bytes when saving it. The [reader tests](../../tests/ui/test_console_report.py) use isolated fixtures only.
