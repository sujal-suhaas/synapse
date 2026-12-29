# 003 · Why time ten minutes?

**2026-12-29 · P1-M03-T001** · [Journal](README.md) · [Full measurements](../benchmarks/phase-1.md) · [Repeat the test](../tutorials/local-setup.md#reproduce-the-synthetic-workload)

A calculation that finishes once tells us little about the workload a laptop can sustain. We wanted a batch size for a repeatable hardware check. The test uses generated sequences, a small recurrent layer and a disposable backward pass. The weights stay fixed. That lets us check whether a faster step still gives the same answer.

## Start with the slower repeat

On the Ryzen 5 7235HS and RTX 3050 Laptop GPU, each device tried four batch sizes twice. The [rule chosen in advance](../benchmarks/environment-protocol.md#decision-rule) compares the **slower** repeat at each size. If a smaller batch comes close or the ranges overlap, it wins. This keeps a single unusually fast run from deciding the result.

![Two independent measurements and their means at four batch sizes](../benchmarks/throughput.svg)

Batch 32 won on each device. At that size, even the slower CUDA result reached 7,690 sequences/s, well above the faster batch-16 result of 4,318. The CPU reference used a single intra-op thread. Another thread count would be a different comparison.

## The dip a single average would hide

During the 600-second check, minute seven reached 7,167 sequences/s, about 15% below minute one. The final minute recovered to 8,259 while the GPU was still around 70–72 °C. Aggregate CPU use rose during the dip. That is a clue, though the counters cannot tell us why throughput changed. We did not inspect other applications.

The first-to-last decline was 1.8%. We saw no vendor thermal or power-brake warnings, and the lowest sampled free GPU memory was 4.66 GB. CPU temperature was unavailable. The full [minute table and limits](../benchmarks/phase-1.md#ten-minutes-at-batch-32) matter whenever someone repeats this on a shared laptop.

## What we will keep

Keep batch 32 for this small FP32 check, retain an independent CPU path and preserve both runs. When testing the reader, we deliberately changed a completion stage, a step count and a loader setting. Each originally escaped detection. The [regression tests](../../tests/smoke/test_comparison.py) now require rejection and check that the chart contains no local device label or trace ID.

A future workload that reads input, updates parameters or writes checkpoints will need new measurements. The command center is the next planned phase, pending review.
