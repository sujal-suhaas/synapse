# ADR-007 · Check rights and separate four data views

[Decision index](README.md) · Recorded 2026-12-29 · **Status** Accepted for intake, later views planned

## Context

Source access, ML use and redistribution can have different permissions. A spectator replay may contain information a player never had.

## Problem

How can every upstream grant and every observation restriction remain enforceable through the full dataset lifecycle?

## Options considered

Trust all local files, filter a joined replay table at model call time, or enforce permissions before processing and give distinct readers only the data their operations require.

## Decision

Check purpose-specific permission at ingestion and use. Keep complete replay, causal inputs, isolated labels and evaluation truth separate. Split by whole match families before constructing examples.

## Reasoning

Ambiguous source rights can invalidate every derivative. A combined training table makes accidental access to future data much easier. A separate reveal boundary lets learners commit forecasts before seeing the answer.

## Advantages

Auditable source lineage, revocation, automated mutation tests and explicit educational views.

## Disadvantages

Fewer examples may be eligible. Multiple projections, permissions and holdout tracking increase engineering work.

## Consequences

Block unknown uses. Use synthetic fixtures for CI. Require applicable written permission for HLTV material. Enforce causal features and access to sealed truth separately from data availability.

### 2026-12-30 · Bind each origin independently

A content-wide permission flag loses the terms of a second source. A live lookup by purpose alone could silently substitute a different review after a withdrawal. Store the original selection scope and freeze the exact intake and purpose review IDs. On every use compare them with the latest valid reviews in one transaction. A restored catalog rotates its epoch, requiring a fresh decision for each positive grant. The cost is deliberate re-review after recovery or a change of source.

See the [review checklist](../tutorials/source-review.md), [mixed-grant and restore cases](../../tests/acquisition/test_rights.py) and [upgrade tests](../../tests/acquisition/test_upgrade.py). No downstream reader is authorized by these tests.

## Reconsideration criteria

Reassess scope when a rightsholder or provider updates terms. Add a feature only after a new schema and observed validation. Retain temporal separation even when more data becomes available.

[Data rights](../research/demos-and-rights.md) · [Feature boundaries](../../specs/09-feature-engineering.md)
