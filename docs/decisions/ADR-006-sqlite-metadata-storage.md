# ADR-006 · A local SQLite catalog with one writer

[Decision index](README.md) · Recorded 2026-12-29 · **Status** Accepted for local diagnostics

## Context

The application needs durable command receipts, run lineage, checkpoint references and searchable experiments on one laptop.

## Problem

How can metadata remain consistent through concurrency, interruption and schema upgrades?

## Options considered

Loose JSON files keep tooling simple but scatter constraints. A client-server database brings independent administration. SQLite can provide a single local catalog behind a coordinator.

## Decision

Use versioned SQLite metadata with explicit foreign keys and short serialized writes. Start with a rollback journal. Store large values in immutable external artifacts.

## Reasoning

Single-writer ownership makes receipts, state transitions and event order tractable. WAL requires a known patched linked runtime and a measured reason to change.

## Advantages

Compact operation, testable backups and atomic updates to receipts, revisions and logical pointers.

## Disadvantages

Serialized writes can queue. A filesystem rename and a database transaction cannot be one atomic operation.

## Consequences

Stage under unique IDs, reconcile orphan files, test migration rollback and prevent long-lived readers or direct worker writes. Verify a consistent backup with a restore drill.

## First implementation evidence

2026-12-29 · P1-M01-T002 applies rollback journaling to the [local reservation book](../../src/synapse/core/resources.py). In-memory accounting would forget outstanding work after a process exit. A shared JSON file would require a separate cross-process locking protocol. The SQLite fixture serialized two competing reservations and kept the committed hold after reopen. The host interpreter links SQLite 3.49.1. Keep WAL disabled. Reconcile held tokens manually after interruption until the coordinator exists. This decision covers only local reservations. The full catalog still needs its own concurrency, migration and recovery tests.

## Phase 2 evidence

2026-12-29 · P2-M01-T001 extends the same book for receipts, events, preferences, job state, attempts and verified output intents. Keeping holds and ownership in one database lets a single transaction allocate both. Separate files would need an extra recovery protocol. The [recovery drill](../tutorials/job-recovery.md) covers the existing quiescent version-zero book, a failed migration, lost workers, byte verification, missing outputs and a restored catalog with a new epoch. One bounded CPU slot is implemented. No training or data catalog is available.

## Phase 3 restore evidence

2026-12-30 · Schema 3 adds source reviews, import ownership and separate content associations. A live upgrade still snapshots the idle predecessor. For an isolated legacy restore, reuse the verified source backup and migrate only the new copy in a rollback transaction. Creating another snapshot inside that copy duplicated the same recovery point and failed on a nested Windows journal path. The [upgrade tests](../../tests/acquisition/test_upgrade.py) check both predecessor versions, an injected migration failure, preservation of the source and a successful retry. Keep the live backup requirement and the final verification marker.

## Reconsideration criteria

Test WAL on a local volume only after verifying the documented fix. Evaluate a separate database service if sustained contention or an approved multi-host design warrants it.

[Relational catalog](../architecture/data-model.md) · [Runtime review](../research/compatibility.md)
