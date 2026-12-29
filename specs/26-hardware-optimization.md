# 26 · Hardware optimization

[Index](README.md) · P1 onward · bounded tuning · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Measure before tuning

Follow [the laptop benchmark protocol](../docs/benchmarks/README.md) with a fixed workload, warm-up, repeated timed intervals and an extended stability run. Separate data loading, host-to-device transfer, forward/backward, optimizer, snapshot, inference and display costs. Synchronize device work at timing boundaries. Record batch shape, dtype, power context, available background load, memory peaks and sensor availability. No overclock, power-limit change or disabled thermal protection.

First compare CPU and GPU on the same tiny structured workload. Measure one worker with no extra loader processes. Vary batch size, worker count, prefetch and pinned transfer separately. Use a small contiguous projected feature set. On Windows, spawn costs and duplicated parent state matter. Bound the product of queue depth, batch bytes and workers. Disable added concurrency if latency or memory worsens.

## Admission and pressure

One training lease per accelerator by default. Account for the display, other consumers, runtime reserve and pending writes. Sample utilization, available/allocated/reserved memory separately, temperatures and power when supported. Missing metrics carry an unavailable reason. On sustained pressure, pause at a safe boundary before starting more work. Hardware warnings outrank speed.

## Bounded CUDA out-of-memory policy

Record the attempted shape, device context, peaks, step and last committed state. Stop the current update. Do not reuse partially applied gradients. Release temporary references and restart the worker from a validated checkpoint or deterministic initial state. Recheck device and disk availability before retry.

If the run explicitly permits adaptive recovery, halve the microbatch to at least one, adjust accumulation to preserve effective batch where possible, reweight partial batches correctly and log old/new settings and potential numerical differences. Notify the operator. If the effective batch changes, require a reviewed fork. Cap at two smaller attempts per failing configuration lineage, then fail visibly. Never silently change architecture, precision or device.

## Phase 1 diagnostic

The [fixed protocol](../docs/benchmarks/environment-protocol.md) isolates calculations on resident synthetic inputs. Use the [review tool](../scripts/bench/compare.py) to compare independent trials and check checksums. Real timed trials stop on pressure and do not retry. The labelled pressure exercise injects two refusals and caps retries at two. No training checkpoint or retry behavior for model updates is implied.

The [first completed measurement](../docs/benchmarks/phase-1.md) selects batch 32 only for this diagnostic. For a repeat, validate independent run IDs, terminal stage, cold and warm step counts, block order, timing totals, device and software settings before selecting a batch. Review the complete minute series alongside the first-to-last change.

## Phase 2 monitor

The [monitor](../src/synapse/monitoring/live.py) keeps 300 readings at a requested 1, 2 or 5 second interval. Use aggregate CPU, memory, disk and power counters. Require a unique reviewed adapter before displaying device-wide GPU readings. CPU temperature, model allocator usage and application-specific GPU utilization have no verified provider here.

A fresh RAM reading is required before dispatch. Two readings below 4 GB of available host RAM, a stale or missing memory reading, a vendor thermal slowdown or a hardware power brake hold dispatch and pause active work at a saved boundary. A vendor warning requires an explicit clear reading. Resume is deliberate. [User alerts](../docs/tutorials/command-center.md#inspect-the-same-moment-across-counters) do not alter safety thresholds. The [timing protocol](../docs/benchmarks/console-protocol.md) sets additional limits for sustained tests.

## Conditional improvements

Compare mixed precision only with finite-gradient and accuracy parity tests. Use activation checkpointing only when the memory saving justifies extra compute. Evaluate cached embeddings, quantization and headless simulation on separate workloads. Preserve a simple fallback. Verify simulated memory pressure, exhausted retries, unsupported sensors, cancellation, sustained thermals and clean resumption. Report throughput with stability and variance.
