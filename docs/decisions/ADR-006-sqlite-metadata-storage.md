# ADR-006 · A local SQLite catalog with one writer

[Decision index](README.md) · Recorded 2026-12-29 · **Status** Proposed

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

## Reconsideration criteria

Test WAL on a local volume only after verifying the documented fix. Evaluate a separate database service if sustained contention or an approved multi-host design warrants it.

[Relational catalog](../architecture/data-model.md) · [Runtime review](../research/compatibility.md)
