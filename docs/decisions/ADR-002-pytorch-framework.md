# ADR-002 · PyTorch with an independent CPU reference

[Decision index](README.md) · Recorded 2026-12-29 · **Status** Accepted for FP32 diagnostics

## Context

The first neural models use small dense and recurrent layers. Inspectable shapes, gradients and optimizer state are integral to the teaching interface.

## Problem

Which framework can support observable training and meaningful restart tests within a modest memory budget?

## Options considered

Classical models alone provide cheap controls. PyTorch offers explicit training steps. A high-level trainer or another framework could reduce boilerplate but would require evaluating a second lifecycle and export path.

## Decision

Keep mathematical controls independent. Trial a locked PyTorch CPU profile first, then a separate Windows CUDA profile with FP32 as the reference.

## Reasoning

Explicit state enables controlled comparison of precision, optimizer recovery and per-layer measurements. On 2026-12-29, the [qualified CPU and CUDA builds](../benchmarks/qualification.md) passed the same independent 15-value test on the target laptop. The two profiles use separate environments, source indexes and device checks to make a CPU fallback visible. A single accelerator build would save disk but could mask an accidental dependency on the GPU runtime. Smoke results do not establish performance or support for an arbitrary model.

## Advantages

Common tensor conventions for supervised and later policy experiments, inspectable gradients and a CPU path for public tests.

## Disadvantages

Large binary dependencies, driver constraints, device-specific kernels and RNG differences can complicate reproducibility.

## Consequences

The [laptop measurements](../benchmarks/phase-1.md) support a batch of 32 for the fixed FP32 diagnostic. Both devices selected it across repeated sweeps and the GPU completed ten minutes within the specified limits. Keep the CPU reference. Do not transfer this choice to a training workload without measuring data movement, sampling, updates and recovery costs.

Record exact wheel source, runtime, driver and profile. Require finite forward and backward checks, restore tests and measured memory before enabling mixed precision. Add vision and reinforcement packages only when their stages need them.

## Reconsideration criteria

Reconsider if compatible kernels are unavailable, sustained resource requirements exceed the profile or a simpler alternative meets the same inspection and recovery tests at lower cost.

[Compatibility evidence](../research/compatibility.md) · [Benchmark protocol](../benchmarks/README.md)
