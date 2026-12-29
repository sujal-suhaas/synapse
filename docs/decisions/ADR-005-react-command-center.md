# ADR-005 · A browser command center from the first usable jobs

[Decision index](README.md) · Recorded 2026-12-29 · **Status** Accepted for local operations

## Context

The user wants to operate experiments, understand forecasts and see real resource pressure on laptop screens. Most pages have no data at first.

## Problem

How can an early interface be useful while protecting worker independence and the integrity of scientific views?

## Options considered

CLI and notebooks are useful for isolated inspection. Server-rendered forms would be simpler for settings. A typed browser client can share selections and time cursors across linked plots and controls.

## Decision

Use a [React and TypeScript client](../../frontend/src/main.tsx) built with Vite. Serve a production bundle from the same loopback origin as the authenticated API. No separate browser development server is needed to operate the console. Start with diagnostics and settings. Add inspection tools as evidence becomes available.

## Reasoning

Several views must coordinate the same run, model and anchor. The interface can discard a stale snapshot and reconnect to a job without recreating it.

## Advantages

Reusable controls and accessible alternatives can support operating the platform and learning from a single error.

## Disadvantages

A second toolchain, stale event handling, graphics accessibility and the local web trust boundary require explicit tests.

## Consequences

Keep client-side data bounded. Render labels and tables alongside charts. Require a validated server receipt for expensive actions. The [Windows browser check](../../tests/ui/verify_console.py) exercised both laptop sizes and narrow reflow, focus restoration, a stale edit and a running worker through tab closure. [Reproduce the build](../tutorials/command-center.md). The production bundle is disposable. No screenshots or browser state belong in Git.

## Live data · 2026-12-30

Keep job changes in the durable event stream. Advancing the stream cursor when an HTTP response arrives can skip an event still in transit. Use separate cursors while connected and take a fresh snapshot after a gap. Sensor frames are replaceable, so the client requests only new frames from a 300-reading buffer. Persisting them alongside job changes would grow the catalog even with no jobs. Keep storage and project reads on demand and show the age of each source.

The timeline uses SVG geometry for irregular sample times, a native range control for keyboard inspection and a table for direct lookup. Revisit the renderer if [dense-history measurements](../benchmarks/console-protocol.md) exceed the interaction budget. Keep service time and browser feedback separate.

## Reconsideration criteria

The [first full run](../benchmarks/phase-2.md) met the target at both sizes. The slowest local p95 was 38.7 ms with 50 jobs visible. Driver-to-browser timing used a headless session. Keep the current SVG implementation for this history size and remeasure larger workloads independently.

Revisit rendering choices if interaction latency misses the proposed budget after profiling, or if a simpler shell meets the same inspection and recovery needs.

[Workspace contracts](../architecture/command-center.md) · [Design tokens](../../specs/21-frontend-design.md)
