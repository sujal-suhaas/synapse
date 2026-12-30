# Local benchmark protocol

The [Windows inventory](host-inventory.md) records capacity and tool availability. [Tensor qualification](qualification.md) covers isolated CPU and GPU operations. The numbers in [the sizing note](../research/laptop-budget.md) are formulas. Run the protocol on the actual laptop, keep raw traces private and publish only reviewed aggregates.

## Before timing

1. Capture a sanitized read-only inventory. Record OS build, CPU model/core counts, selected GPU and dedicated memory, available RAM, volume capacity/free bytes, Python and package versions, driver, toolkit if present, framework build and actual compute availability. Unknown values carry a reason.
2. Log UTC, run ID, commit, lock digest, device, workload digest, performance or battery context as observed, display load, background activity and available sensors. Preserve vendor controls. Defer an unsafe or unstable run.
3. Verify storage reservations and a recoverable control. Define a fixed seed, input shape, precision, repetitions, metric units, timeout, resource ceilings, stop rules and success tolerance before observing performance.
4. Establish CPU correctness and a cold start. Test accelerator availability separately. Compare numerical output to the CPU control within a declared tolerance. Do not treat a driver version as proof of working kernels.

## Initial test matrix

| Phase | Workload | Measurement and control |
| --- | --- | --- |
| P1 | Generated 32-step, 16-channel batches. A small projection and recurrent-shaped diagnostic with no real data or saved model. | CPU then eligible GPU. Try batch 1, 8, 16 and 32 within admission. Time forward and a disposable backward step separately. Compare precision only after FP32 passes. |
| P2 | [Synthetic jobs, local API and browser under telemetry load](console-protocol.md) | p50/p95 snapshot response, keyboard or selection feedback, event lag, dropped points and replay after reconnect. |
| P4–P5 | One authorized replay, then the authorized pilot | Cold/warm parse s, records/s, bytes per player-minute, quality yield, peak working set and temporary space. Scan bounded batches across shard edges. |
| P6 | Same frozen model, batch profile and sample ordering | Examples/s, step latency, data wait, transfer, validation, checkpoint write/verify and restart time. Compare batch-one inference separately. |
| P9–P11 | Fixed seeded headless episodes | Steps/s, episodes/s and p95 decision time at 1, 2, 4, 8 and conditionally 16 environments. Include startup cost and replay agreement. |
| P12–P13 | Authorized vision or original simulated teams | Decode, resize, embedding, fusion and per-agent inference time, total frame cost and memory as resolution or roster changes. |

## Measurement procedure

The [relay sweep and stability test](relay.md) cover two original courses and scripted controllers.

The [frozen Phase 1 procedure](environment-protocol.md) specifies workload, seeds, stop conditions, comparison rules and duration before measurement. Keep all traces in ignored local storage.

The [first laptop measurements](phase-1.md) include two timed sweeps per device at batches 1, 8, 16 and 32. The [reproduction instructions](../tutorials/local-setup.md#reproduce-the-synthetic-workload) describe profile selection, private traces and paired comparisons.

The [Phase 2 measurements](phase-2.md) cover 50 verified CPU checks, 900 keyboard actions, 300 snapshot reads and 1,487 events. The [console protocol](console-protocol.md) specifies how to reproduce the workload and review the private trace.

For a repeatable microbenchmark start with 10 warm-up iterations, then five timed blocks of at least 30 iterations each, extending short blocks until timing noise is small. Record cold start separately. Synchronize device work before and after timed blocks. For file pipelines use three independent passes and label cache state. Never flush system caches unsafely. For sustained operation run the selected configuration for at least 10 minutes when safe and compare first and last stable intervals. A stopped trial is recorded with its partial duration.

Sample host and device metrics roughly once a second when supported. Reset measured allocator peaks at trial boundaries. Record process-tree resident memory, system availability, GPU allocated/reserved and whole-device use separately. Compute throughput from total completed units divided by elapsed active seconds, p50/p95 latencies with sample counts, across-block spread, failures, thermal warnings and free-byte minimum. Averages can hide memory spikes.

Halt on integrity failure, nonfinite values, unsafe allocation forecast, vendor thermal warning or protective floor breach. Record the failing step, release reservations safely and retain the previous stable configuration. Repeat one factor at a time. Select sustainable throughput with interactive headroom. When variation overlaps prefer the smaller setting.

## Record format

Store a dated sanitized Markdown summary here with question, host class, exact versions, protocol deviations, table of measurements with units and sample counts, unavailable readings, failures, selected operating limits and next test. Link the local trace by opaque ID. Re-run after major driver, framework, storage, cooling condition or hardware changes. Never promote a private path, username, serial or unredacted log.
