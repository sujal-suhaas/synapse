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

## Reconsideration criteria

Revisit scheduling if measurements show the coordinator limits useful parallelism or the owner expands the operating scope to more machines. Reassess data access and operational cost first.

[Component contracts](../architecture/boundaries.md) · [Control protocol](../api/contracts.md)
