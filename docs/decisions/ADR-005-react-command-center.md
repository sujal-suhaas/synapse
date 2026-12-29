# ADR-005 · A browser command center from the first usable jobs

[Decision index](README.md) · Recorded 2026-12-29 · **Status** Proposed

## Context

The user wants to operate experiments, understand forecasts and see real resource pressure on laptop screens. Most pages have no data at first.

## Problem

How can an early interface be useful while protecting worker independence and the integrity of scientific views?

## Options considered

CLI and notebooks are useful for isolated inspection. Server-rendered forms would be simpler for settings. A typed browser client can share selections and time cursors across linked plots and controls.

## Decision

Plan a React and TypeScript client built with Vite. Start with truthful diagnostics, project progress, settings and a small job. Add charts, trajectory replay and a bounded graph inspector as underlying capabilities arrive.

## Reasoning

Several views must coordinate the same run, model and anchor. The interface can discard a stale snapshot and reconnect to a job without recreating it.

## Advantages

Reusable controls and accessible alternatives can support operating the platform and learning from a single error.

## Disadvantages

A second toolchain, stale event handling, graphics accessibility and the local web trust boundary require explicit tests.

## Consequences

Keep client-side data bounded. Render labels and tables alongside charts. Require a validated server receipt for expensive actions. Test both laptop sizes and keyboard navigation before publishing screenshots.

## Reconsideration criteria

Revisit rendering choices if interaction latency misses the proposed budget after profiling, or if a simpler shell meets the same inspection and recovery needs.

[Workspace contracts](../architecture/command-center.md) · [Design tokens](../../specs/21-frontend-design.md)
