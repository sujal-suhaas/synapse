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

## Reconsideration criteria

Revisit rendering choices if interaction latency misses the proposed budget after profiling, or if a simpler shell meets the same inspection and recovery needs.

[Workspace contracts](../architecture/command-center.md) · [Design tokens](../../specs/21-frontend-design.md)
