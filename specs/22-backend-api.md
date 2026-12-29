# 22 · Backend API

[Index](README.md) · P2 onward · proposed protocol · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Local control surface

P2 implements a [single-owner loopback subset](../docs/api/local-v1.md). P3 adds [review and intake](../docs/api/local-v1.md#review-and-import). The [generated schemas](../docs/api/v1.json), [socket tests](../tests/api/test_service.py) and [intake tests](../tests/integration/test_intake.py) define the current operations. Pairing, listings and previews are ephemeral. Resource mutations have durable receipts.

Keep the [operating projections](../src/synapse/api/operations.py) separate from the command transaction. Hardware uses a bounded in-memory sequence. Storage combines current reservations with timestamped category scans. Project exposes only allowlisted task fields, issue codes and commit IDs. The [read contract](../docs/api/local-v1.md#read-operating-data) defines age, gaps and reset behavior. A telemetry cursor has no meaning for durable job replay.

Serve a same-origin application on loopback by default with an exact host and origin policy, local session authentication and CSRF protection for mutations. Validate WebSocket handshakes. Reject arbitrary commands, file paths, SQL and user-supplied code. Use typed request and response schemas, UTC timestamps, opaque IDs, bounded page cursors, explicit units and nullable unavailable readings with reasons. Unrecognized write fields fail validation. Detailed routes and examples live in [API contracts](../docs/api/contracts.md).

Every mutation carries an idempotency key bound to actor, route and body digest. For existing resources also require the last known revision. Authorize first, then replay a matching prior receipt before rejecting a stale revision. A changed body with a reused key is a conflict. Persist the receipt, revision, state transition and durable event in one transaction. A job receipt acknowledges acceptance only.

## Persistent state transitions

| From | Allowed next states | Guard or effect |
| --- | --- | --- |
| QUEUED | PREPARING, STOPPED, FAILED | Reserve compatible resources, cancel before launch or reject invalidated input. |
| PREPARING | RUNNING, STOPPING, FAILED, INTERRUPTED | Validate grants, space, leases and worker readiness. |
| RUNNING | PAUSING, STOPPING, COMPLETED, FAILED, INTERRUPTED | Pause only if recoverable. Completion requires published outputs. |
| PAUSING | PAUSED, STOPPING, FAILED, INTERRUPTED | Acknowledge pause only after durable validated progress and lease release. |
| PAUSED | QUEUED, STOPPED | Recheck dependencies and checkpoint on resume. |
| STOPPING | STOPPED, FAILED, INTERRUPTED | Finish a safe boundary, preserve outputs and record last progress. |
| INTERRUPTED | QUEUED, STOPPED, FAILED | Fence old workers, verify recovery point and require an explicit resume decision. |
| COMPLETED, FAILED, STOPPED | None | Keep history immutable. Retry as a linked new job. |

Use compare-and-swap revisions. If a stop wins a completion race the worker must honor the recorded state. Never reclaim a lease based on elapsed time alone. Reconcile process evidence, heartbeat and owner generation. Reject writes from stale owners.

## Stream and recovery

Start with a snapshot and high-water cursor from one consistent read. Stream newer ordered events. Deduplicate, recover a gap from durable history or reload a snapshot if expired. Coalesce high-frequency sensor and metric samples separately. Closing a tab leaves ordinary jobs running. Supervised personal recording must stop safely on lost supervision, focus or consent. Test simultaneous clients, duplicate starts, missed messages, stale revisions, contention, process death and restart. See [Database design](23-database-design.md) and [Security and privacy](30-security-and-privacy.md).
