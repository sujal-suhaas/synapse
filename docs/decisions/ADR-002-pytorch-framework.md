# ADR-002 · PyTorch with an independent CPU reference

[Decision index](README.md) · Recorded 2026-12-29 · **Status** Proposed

## Context

The first neural models use small dense and recurrent layers. Inspectable shapes, gradients and optimizer state are integral to the teaching interface.

## Problem

Which framework can support observable training and meaningful restart tests within a modest memory budget?

## Options considered

Classical models alone provide cheap controls. PyTorch offers explicit training steps. A high-level trainer or another framework could reduce boilerplate but would require evaluating a second lifecycle and export path.

## Decision

Keep mathematical controls independent. Trial a locked PyTorch CPU profile first, then a separate Windows CUDA profile with FP32 as the reference.

## Reasoning

Published platform metadata supports this investigation. Explicit state enables controlled comparison of precision, optimizer recovery and per-layer measurements. Actual device compatibility remains unknown.

## Advantages

Common tensor conventions for supervised and later policy experiments, inspectable gradients and a CPU path for public tests.

## Disadvantages

Large binary dependencies, driver constraints, device-specific kernels and RNG differences can complicate reproducibility.

## Consequences

Record exact wheel source, runtime, driver and profile. Require finite forward and backward checks, restore tests and measured memory before enabling mixed precision. Add vision and reinforcement packages only when their stages need them.

## Reconsideration criteria

Reconsider if compatible kernels are unavailable, sustained resource requirements exceed the profile or a simpler alternative meets the same inspection and recovery tests at lower cost.

[Compatibility evidence](../research/compatibility.md) · [Benchmark protocol](../benchmarks/README.md)
