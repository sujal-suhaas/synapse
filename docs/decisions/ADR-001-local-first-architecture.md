# ADR-001 · One local application with independent workers

[Decision index](README.md) · Recorded 2026-12-29 · **Status** Accepted for local diagnostics

## Context

The owner wants an entirely local Windows installation on a single laptop. Training sessions can outlast a browser tab and compete for the same accelerator.

## Problem

How should a browser observe and control a long-running job without owning its lifetime?

## Options considered

Browser-bound callbacks simplify a prototype but tie work to a session. A separate cluster scheduler can scale across machines at the cost of new services. A local coordinator can manage several spawned workers with one catalog.

## Decision

Use a modular local application with a loopback API, durable coordinator, bounded CPU workers and one exclusive accelerator lease by default.

## Reasoning

Durable command receipts and worker generations make restart and stale-owner tests possible. The laptop can host this design without an external queue or paid service.

## Advantages

One local setup, clear ownership of compute, browser reconnection and independently testable processing stages.

## Disadvantages

Windows process startup, serialization, reconciliation after worker death and resource accounting add work.

## Consequences

Pass small job descriptors, stage artifacts under unique IDs and publish through the coordinator. Closing the browser must leave training intact. Coordinator failure may interrupt work and requires recovery from a verified boundary.

## Phase 2 evidence

The first [supervisor](../../src/synapse/core/jobs/supervisor.py) uses one spawned process and a bounded request and acknowledgement pipe. The owner validates every block before recording progress. The [Windows process tests](../../tests/storage/test_supervisor.py) demonstrate exclusive service ownership, interruption and explicit resume. Holding a separate worker lock is necessary because a timestamp alone cannot establish process death.

## Dispatch under pressure · 2026-12-30

Keep the sampler and admission decision in the service. Browser-only alerts disappear when the operator closes the tab. Checking counters in each worker would duplicate drivers and allow inconsistent observations. The [bounded stream](../../src/synapse/monitoring/live.py) exposes one decision to the coordinator and every tab. The supervisor checks it before claiming work and at each acknowledgement. On pressure, save the last validated block, join the child and release the claim. Require explicit resume once the condition clears.

This trades a delay of up to a sampling interval plus a block boundary for a consistent saved prefix. Two low-memory readings confirm sustained pressure. A stale monitor or absent memory counter holds work. A vendor thermal or power warning persists through missing readings until an explicit clear. User alerts affect presentation only. See [recovery](../tutorials/job-recovery.md#when-dispatch-is-on-hold) and the [pressure cases](../../tests/integration/test_operations.py).

## Reconsideration criteria

Revisit scheduling if measurements show the coordinator limits useful parallelism or the owner expands the operating scope to more machines. Reassess data access and operational cost first.

[Component contracts](../architecture/boundaries.md) · [Control protocol](../api/contracts.md)
