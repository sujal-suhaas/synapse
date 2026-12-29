# 35 · Agent workflow

[Index](README.md) · Effective immediately · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Routing a session

Read [state.md](../state.md) first, then [AGENTS.md](../AGENTS.md), the [implementation plan](../IMPLEMENTATION_PLAN.md), this [index](README.md) and task-specific contracts. Inspect status, recent history, working implementation and tests. Reconcile unfinished work and ownership before editing. An old ledger is a starting point for verification. Preserve every contributor's work.

Reserve one stable task ID and record session, branch, owner, files and next checkpoint in the ledger. Multiple agents work on separate branches with explicit module ownership. Assign one integrator for shared schemas, locks and ledger merging. If an edit overlaps, stop that edit, compare intent and continue an independent verified step.

## State machine for work

Use `NOT_STARTED` for an unscheduled task, `READY` for one with satisfied prerequisites, `IN_PROGRESS` when owned, `PAUSED` for an intentional stop, `BLOCKED` for an unmet external requirement, `TESTING` when awaiting checks, `COMPLETED` after the gate below and `DEFERRED` for a deliberate postponement with reconsideration criteria. These are planning statuses, separate from executable job states. Do not invent a completion date or result.

When a method fails, record the attempt, measured symptom, cause or uncertainty, lesson, workaround and evidence required to retry. Consult primary sources and try bounded alternatives. Explicit permission is needed only where scope, owner decisions, destructive actions or rights require it.

## Definition of done

1. Check the acceptance conditions against working behavior or the specified P0 artifacts. Write and run relevant tests, including error and recovery cases. Record unverified hardware or real-data checks as open.
2. Account for resource costs and failure behavior. Review evidence, changed contracts, user documentation, decisions and the public status. Synchronize the ledger and task state.
3. Inspect Git status and full staged changes, including privacy, scope and compatibility. Commit a focused change. Verify the resulting tree and commit reference.
4. Leave limitations, the next exact task, files to inspect, commands, tests and owner decisions. Append session history. If history grows, archive dated entries with links and preserve access. Summarize outcomes for the owner.

After Phase 0 stop for review. A successful documentation check does not authorize P1. See [workflow diagram](../docs/diagrams/README.md).
