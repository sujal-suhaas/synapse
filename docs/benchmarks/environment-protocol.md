# Laptop diagnostic protocol

**P1-M03-T001 · Frozen before the first sweep on 2026-12-29.** This checks if repeated, small FP32 tensor operations fit on the reviewed Windows laptop. It has no training data, optimizer, parameter update, learned result or game interaction.

## Workload and comparisons

Use the [locked CPU and CUDA profiles](qualification.md). Fix the [configuration](../../configs/hardware/diagnostic.json), seed 17 and one CPU intra-op thread. Generate a common CPU tensor of shape 32 × 32 × 16, take a prefix for each batch, transfer it once to the target and keep it resident. Initialize a 16→32 projection, tanh, one 64-wide GRU and a two-output linear head on CPU with the same seed in each independent launch. Compute the mean square of the final outputs. Discard the gradients after each step. Confirm finite results, fixed output and gradient checksums within each trial. Compare the two devices using absolute tolerance 1e-5 plus relative tolerance 1e-4 for the loss and gradient norm. This is a kernel and host-overhead diagnostic. It does not measure a data loader or predict model quality.

Run two independent sweeps of batches 1, 8, 16 and 32, CPU before GPU. Each starts with a fresh process. Record import and device initialization separately. A cold step is the first use of that shape, including any lazy initialization. Transfer timing covers the input only. Run ten warm-ups and five blocks of at least 30 steps and at least 0.5 seconds each. Synchronize CUDA before timing and at the forward and backward boundaries. Include the scalar loss in forward time. Report per-step p50 and p95 by linear interpolation at rank `q × (N − 1)`. Throughput uses examples over actual elapsed time including checks and host overhead. Summarize block variability and preserve repeats separately.

## Decision rule

Require finite agreement and resource headroom on both runs. On each device choose the highest sustained candidate by the lower of the two sweep rates. Prefer the smaller batch if its rate is at least 95% of that best lower rate or the ranges of the two run means overlap. Use the qualifying GPU candidate for the approved stability test and compare it with the CPU on the same batch. Report the best device for this workload even if it is the CPU. Do not extrapolate to other models.

## Stability and safety

After a simulated pressure test, run one selected GPU batch for at least 600 seconds after warm-up. Compare the first and last complete 60-second intervals and any stop reason. Flag a loss of over 10% in the last interval for investigation. Reserve space for private diagnostics, keep one benchmark writer per checkout, and sample about once a second and at trial boundaries. Never poll game or unrelated process details. Measure process-tree RSS, system memory, disk, AC state, current and peak allocator bytes, device usage, utilization, temperature, vendor thermal flags and power where supported. Track missing readings explicitly. Keep private traces under ignored local storage. Publish only reviewed aggregates.

Use the [laptop limits](../../configs/hardware/laptop.json). Stop at a step boundary on lost AC power, pressure, a missing critical sensor, a thermal warning, temperature at or above 80 °C, nonfinite output, checksum drift, interrupt or an expired duration budget. Preserve laptop settings. Do not silently change a batch in a timed run. The separate pressure exercise deliberately rejects two synthetic attempts (32 and 16) and performs a fresh checked calculation at 8. A third rejection ends the exercise. Never induce hardware exhaustion for this test.
