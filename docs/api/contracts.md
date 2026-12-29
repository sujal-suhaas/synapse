# Local API contracts

**Proposed for P2 onward.** See the [implemented subset and differences](local-v1.md) and [generated schema](v1.json) for the local service. The [job state specification](../../specs/22-backend-api.md) governs transitions. The [data model](../architecture/data-model.md) governs atomicity and lineage. See [the command center](../architecture/command-center.md) for operator workflows.

## Session and wire rules

Use same-origin HTTP under `/api/v1` and a server-to-browser WebSocket at `/api/v1/events`. All routes below are relative to that prefix. Start with the status, jobs, diagnostics, storage, settings and project projections. Advertise later capabilities only as each underlying operation passes its acceptance checks. Maintain versioned request schemas, responses and event fixtures together. Breaking changes to field meaning or required structure need a new major route and documented migration.

- Bind explicitly to loopback. Reject an unexpected host or port, disallow cross-origin access and check the exact origin for state changes and WebSocket upgrades. A local owner approves a short-lived browser session through the trusted launcher. Never put session material in URLs, command histories, logs or project files.
- Require an authenticated local session for every call. Authorize the operation, object, source scope and current grants independently. Use an HTTP-only, same-site session cookie, a session-bound anti-forgery header for mutations and a verified session on reconnect. Expire sockets with the session. Read-only users cannot mutate, unseal, export or infer unauthorized records through aggregate totals. See [OWASP on request forgery](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html) and [WebSocket controls](https://cheatsheetseries.owasp.org/cheatsheets/WebSocket_Security_Cheat_Sheet.html).
- Use UTF-8 JSON with snake_case fields, explicit schema versions, opaque string IDs and UTC timestamps ending in `Z`. Keep local time offsets in integer microseconds. Expose quantities beyond exact client integer range as decimal strings under a documented type. Reject nonfinite numbers, unknown write fields and ambiguous duplicate keys. Read clients tolerate new optional fields. Disable control on an unrecognized state until refreshed.
- Start with a 256 KiB JSON command limit, default 50 rows per page, maximum 200 and at most 2,000 displayed points per series per request. Revisit after measuring the laptop. Page via `items`, `next_cursor` and a stable sort ending in ID. Bind opaque cursors to actor, query, sort and snapshot revision. Reject incompatible cursors and restart expired reads. Large artifacts travel through scoped local storage only.
- Every metric has a name, value, unit, source, observation time and optional unavailability reason. A missing sensor has a null value and reason. Progress carries phase, completed count, optional total and unit. Return a null estimate until enough observations exist. Include time range, sample count, aggregation and whether a displayed series was downsampled. Compute scores from full-resolution data.
- Return `Cache-Control: no-store` for session, data and job responses. Keep paths, raw parser errors, identity maps, contact details, provider tokens, private logs and privileged features out of all browser projections. Pass root aliases, selected-object handles and versioned preset IDs only. Never accept shell, SQL, module names, executable model definitions or arbitrary URLs.

## Command semantics

Every new mutation supplies a fresh `Idempotency-Key`. An exact retry reuses the same key. Every mutation of an existing object also supplies `If-Match` with the strong ETag of the current control representation, for example `"r7"`. Commands on a subordinate action route use the addressed parent's control revision. Separate volatile telemetry from that representation so incoming samples cannot continuously invalidate a control. A change to allowed actions requires an updated representation. See [HTTP conditional requests](https://www.rfc-editor.org/rfc/rfc9110.html#section-13) and [precondition requirements](https://www.rfc-editor.org/rfc/rfc6585.html#section-3).

1. Authenticate, authorize, validate the body and compute a deterministic digest of method, normalized target, canonical typed request and expected revision. Bind each key to a stable local actor across reconnects. A key reused for a different digest returns `409 key_conflict`.
2. Replay a matching committed receipt **before** testing the current revision or consuming a preview again. Recheck the caller's current rights before disclosure. Replays yield the original resource IDs and accepted revision, even if subsequent transitions have occurred. Refresh current state separately.
3. For a new key, enforce the revision and operation guards, then validate grants, immutable references, estimates and applicable confirmation. Persist receipt, state or created record, new revision and ordered event together. Dispatch workers only from committed queue entries. A rollback produces no accepted action.
4. Return `201` for a synchronously created resource, `200` for a completed query or update and `202` plus a job ID for queued work. A manual checkpoint request has its own command receipt and a later success or failure event while training may continue. Keep receipts through the supported retry period. Retain retired keys as tombstones so an expired retry cannot create new work.
5. On an ambiguous timeout, resend the exact same command and key after reconnecting. On a stale revision, reload and let the operator reconsider the changed operation with a new key. For a terminal retry create a linked job. Keep its prior evidence unchanged. Job recovery and reconfiguration are different operations.

## Route catalog

Braces mark opaque resource IDs. Routes describe the full design horizon. Each response includes only fields allowed by the active capability, source grants and evaluation seal. Resource reads return a control revision where actions apply. A dash in an empty count is a display decision. The API uses zero only for a known empty count.

### Local operation

| Method and resource | Request and result |
| --- | --- |
| `GET /snapshot` | One consistent authorized read of project version, capabilities with disabled reasons, system health, active and recent job summaries, alerts, overview totals, current selections and `event_cursor`. Link paged detail by ID. |
| `GET /system` | Service readiness, schema and app versions, worker capacity, degraded components and last successful probe time. |
| `GET /jobs`, `GET /jobs/{id}` | Filter by kind, state or parent. Return ID, kind, state, revision, attempt ID, `allowed_actions`, progress, queue position, blocking reason, last heartbeat, warnings, checkpoint reference, timestamps and sanitized fault. |
| `POST /jobs/{id}/commands` | One action from `pause`, `resume`, `stop`, `save_checkpoint` or `retry`. Resume selects a verified checkpoint ID for training, or an eligible durable cursor for other recoverable work. |
| `GET /logs` | Page by severity, job and interval. Return allowlisted event codes and descriptions without raw process output. |
| `GET /hardware` | Current values or bounded historical samples by device, metric and interval, including unavailable reasons, thresholds and warning time. |
| `GET /storage` | Free, reserved and unique physical bytes by volume and category, shared references, duplicate counts and growth estimates with sample sizes. |
| `POST /storage/cleanup-preview`, `POST /storage/cleanup` | Generate an actor-bound, expiring plan over exact eligible artifact IDs, expected digests, bytes and impact. Execution requires the plan ID, its revision, explicit confirmation and a fresh eligibility check. Exclude originals, unknowns, pinned and active files. |
| `GET /project` | Sanitized phase, tasks, roadmap, issues, decisions, journal links and recent commit subjects from a fixed read-only projection. No user-supplied Git arguments or arbitrary Markdown path. |
| `GET /settings`, `PATCH /settings` | Validate a typed subset of local preferences, thresholds, root aliases and defaults. Return effective values and fields requiring restart. Never rewrite active run settings. |

### Evidence and consent

| Method and resource | Request and result |
| --- | --- |
| `POST /sources`, `GET /sources/{id}`, `POST /sources/{id}/reviews` | Register category and provider, review evidence references by purpose or withdraw permission. Capture scope, reviewer, validity and reason. No grant follows from possession. |
| `POST /imports/preview`, `POST /imports`, `GET /imports/{id}` | A trusted picker issues scoped, short-lived selections. Preview checks permission and bounded expansion, then returns candidates, projected peak bytes, duplicates and warnings. Start with confirmed selection and preview IDs. Return a job and per-item status or reason. Retry failed items only after source revalidation. |
| `GET /demos`, `GET /demos/{id}`, `POST /demos/{id}/parse` | Search and filter eligible content. Request one approved parser profile and field set. Return a processing job, then versioned field coverage and quality flags. Reprocessing preserves earlier versions. |
| `GET /datasets`, `POST /datasets`, `POST /datasets/{id}/versions`, `GET /dataset-versions/{id}` | Select verified parents, grouping, split seed, feature, timing and target profiles. Build an immutable manifest with counts, exclusions, digests, quality and distributions. Omit sealed sample content. |
| `GET /players`, `GET /players/{id}`, `GET /matches`, `GET /matches/{id}/replay` | Scoped participant aliases, compatible comparison filters, sample denominators, round timeline and bounded spectator-only slices. Mark inferred values and gaps. |
| `GET /maps/{id}/calibration`, `GET /maps/{id}/layers` | Return profile version, world axes, scale, floors, validity and optional approved image reference. Bound layers by round, time and viewport. Label occupancy units, counts and missing regions. |
| `GET /recordings`, `POST /recordings`, `POST /recordings/{id}/commands` | Require consent, verified selected source, explicit start and local stop capability. Fail closed on focus loss or withdrawal. Capture loss of supervision triggers safe stop independently of ordinary worker lifetime. |

### Experiments, learning and evaluation

| Method and resource | Request and result |
| --- | --- |
| `GET /experiments`, `POST /experiments`, `GET /experiments/{id}` | Register or retrieve a question, protocol and immutable comparison rule. Supply `parent_experiment_id` to duplicate with an explicit diff. |
| `POST /experiments/compare` | Compare selected runs with their support, seed, lineage and unit checks. Return incompatible dimensions and separate panels where alignment would mislead. |
| `POST /training/validate` | Validate a draft against model, data, permissions and resource profiles. Return resolved settings, differences, missing evidence, a peak estimate, warnings and an expiring validation ID bound to the exact inputs. No device reservation yet. |
| `POST /runs`, `GET /runs/{id}` | Confirm the validated draft, including acknowledged warnings. Recheck references and space. Persist a frozen run and queued training job. Return effective config, current attempt, lineage, resource use and pause history on read. |
| `GET /runs/{id}/metrics`, `GET /runs/{id}/inspection` | Filter by step, split, metric or layer. Return canonical or explicitly requested attempt traces, real sampled distributions and sampling provenance. |
| `GET /models`, `GET /model-versions/{id}`, `GET /model-versions/{id}/layers` | Registry, producing run, architecture, input/output order, typed layer graph, counts, compatibility, scores and verified checkpoint references. |
| `POST /models/validate` | Validate an allowlisted architecture draft. Return tensor shapes, parameter counts, incompatible edges and a versioned definition reference for a valid draft. |
| `POST /model-versions/{id}/commands`, `GET /checkpoints/{id}` | Check compatibility before loading. Archive or restore verified copies. Promotion and rollback additionally check the current family pointer revision and record a reason. Return checkpoint integrity, role, cursor and compatibility without exposing serialized contents. |
| `POST /exports/preview`, `POST /exports` | Review a cleared report or model export, redacted fields, destination alias and rights. Recheck and create a new local artifact only on specific confirmation. |
| `POST /evaluations`, `GET /evaluations/{id}` | Bind frozen contenders, partition, metric and evaluation manifest. Sealed scoring requires an authorized selection lock. Return status, supports, per-group and pooled scores, exclusions and limitations when permitted. |
| `GET /observations` | For unsealed development or teaching data only, filter by dataset version, scoped player ID, match ID, round and requested observation time. Page opaque anchor IDs and their times from the past-valid history index. Never filter, order or count by future label availability. No spectator query is required. |
| `GET /observations/{anchor_id}` | Past-only context from the feature reader. Return authorized history, masks, units, split, transform ID, observation digest and horizon. |
| `POST /predictions`, `GET /predictions/{id}` | Commit an anchor, observed-input digest, selected model versions and baseline definitions. Report a job until all outputs have been frozen. Return committed forecast endpoints and provenance. |
| `POST /predictions/{id}/reveal` | Require the committed prediction revision and a permitted evaluation scope. Persist a reveal record. Return actual endpoint, actual time offset and independent errors against the same anchor. If the endpoint is unavailable, return nulls for all three with a `missing_reason` after reveal. Retain all forecasts and exclude the example from scored comparisons. |

**Withholding truth.** The preview payload must exclude future samples, label masks, later outcomes and any label-derived UI hint. Changing anchor invalidates the local selection. With a fixed prefix and transform, mutating later rows must leave the requested prefix of the anchor picker, its availability and the observation response unchanged. There is no generic row query. Keep a separate unsealed teaching cohort. Deny spectator, player, map, comparison, log, export and prediction projections that could disclose a sealed cohort before its controlled evaluation. Do not use a match already inspected for tuning or calibration as a fresh confirmatory holdout. The formal scorer runs over the locked contender set independently of this teaching workflow. See [observation boundaries](../../specs/09-feature-engineering.md).

### Original simulation and self-play

| Method and resource | Request and result |
| --- | --- |
| `POST /simulations`, `GET /simulations/{id}` | Select a versioned original scenario, seed, modes, policy references and reward profile. Return job, episode, view scope, curriculum level, objectives and component rewards. |
| `POST /simulations/{id}/commands`, `GET /simulations/{id}/replay` | Play, pause, reset, single-step or change display speed for a standalone session. Validate expected episode and step. A reset opens a new trace. Training controls use job commands. Replay a bounded trace in agent or expressly authorized spectator view. |
| `GET /curriculum`, `POST /curriculum/{id}/commands` | Return threshold panels, exclusions, retention and failed prerequisites. Record progression mode or manual override separately from measured advancement. |
| `POST /selfplay/generations`, `GET /selfplay/generations/{id}` | Take a parent policy, compatible training pool, independent evaluation panel, seed and bounded interaction budget. Validate rights and disjoint draws. Create a managed training job and return generation lineage, consumption and the frozen candidate when verified. Use the job route for lifecycle commands. |
| `POST /selfplay/tournaments`, `GET /selfplay/standings`, `GET /selfplay/matches` | Schedule frozen participants and paired sides. Filter scores by compatible pool and scenario. Return counts, uncertainty, ratings, opponent mix, promotion and diversity history. |
| `GET /selfplay/matches/{id}` | Retrieve pairing, policy generations, seed, side assignment, recorded outcome and link to the corresponding simulation replay. |

## Worked exchange

All IDs, settings, revisions and times in these examples are **synthetic contract fixtures**. They demonstrate the proposed wire shape. No run or measurement exists.

A training validation request identifies the experiment, immutable data and reviewed model definition. The first forecast task fixes a 32-slot history at 16 Hz and 500,000 µs horizon. These must match the dataset profile. The production validator also checks positive bounded integers, compatible dimensions, finite rates, permitted precision modes, dropout in [0, 1), nonnegative weight decay, allowed optimizer/loss names and a supported recovery policy.

```json
{
  "experiment_id": "exp_example",
  "dataset_version_id": "dv_example",
  "definition_id": "def_gru_example",
  "training": {
    "optimizer": "adamw",
    "loss": "coordinate_mse",
    "learning_rate": 0.0003,
    "weight_decay": 0.0001,
    "batch_size": 32,
    "sequence_length": 32,
    "dropout": 0.1,
    "clip_norm": 1.0,
    "max_epochs": 50,
    "patience": 5,
    "precision": "fp32",
    "seed": 17,
    "checkpoint_every_epochs": 1
  },
  "resource_profile_id": "profile_example",
  "allow_adaptive_recovery": false
}
```

A successful validation can issue `val_example`. The operator checks the entire effective configuration and any warning codes, then submits `POST /runs`. The server rejects edited, expired or unacknowledged settings. A fresh validation is needed after draft changes.

```json
{"validation_id":"val_example","confirm":true,"acknowledged_warnings":[]}
```

The proposed `202` receipt binds this accepted command to the resulting job.

```json
{
  "command_id": "cmd_start",
  "resource_id": "run_example",
  "job_id": "job_example",
  "state": "QUEUED",
  "revision": 1
}
```

After preparing and running, a refreshed job control representation has revision 3. Submit `POST /jobs/job_example/commands` with `If-Match: "r3"` and a fresh idempotency key. A later event records successful quiescence. Each fenced block below is one JSON document.

```json
{"action":"pause"}
```

```json
{"command_id":"cmd_pause","resource_id":"job_example","job_id":"job_example","state":"PAUSING","revision":4}
```

```json
{
  "cursor": "feedA_42",
  "previous_cursor": "feedA_41",
  "kind": "job.state_changed",
  "resource_id": "job_example",
  "revision": 5,
  "occurred_at": "2026-01-01T00:00:00Z",
  "payload": {"state":"PAUSED","checkpoint_id":"cp_example","allowed_actions":["resume","stop"]}
}
```

After reboot, read a fresh snapshot and verify checkpoint compatibility. A resume with the current revision returns the same job to `QUEUED`. Launching a new attempt requires a new lease generation. A materially changed dataset, precision or model calls for a linked new run.

## Delivery, liveness and failures

### Event recovery

1. Fetch `GET /snapshot`. Store the returned `event_cursor` with the applied state. Open the authenticated WebSocket and subscribe with `after` set to this cursor. Bind the feed to the caller, visibility and stream epoch.
2. Replay committed changes after that cursor, then continue live without a gap. Each durable event includes `previous_cursor` for the prior visible change. Event kinds include `job.state_changed`, `checkpoint.published`, `run.config_changed`, `dataset.ready`, `rights.changed` and `storage.warning`. Advance the cursor only after applying a complete change. A command receipt cannot advance the stream.
3. Ignore already applied events. If the previous cursor is unexpected, suspend conflicting controls and resume from the last applied cursor. A client may also request `GET /events?after={cursor}` for a bounded recovery page. If history expired, scope changed or the database was restored, require a fresh snapshot and discard cached projections. Never invent intermediate states.
4. Coalesce sensor and chart updates separately, initially at most once per second per visible series. These replaceable samples carry measurement times and do not advance durable cursors. Refill gaps from paged metrics. Bound client queues. On overflow close the slow feed and offer resumption without blocking workers.
5. Retry transient disconnections with jittered backoff starting near one second and capped at 30 seconds. Reauthenticate on session expiry. Browser loss has no effect on queued or running training. A lost capture supervisor must independently stop capture.

### Job and worker guards

| State | Operator behavior | Evidence for leaving |
| --- | --- | --- |
| `QUEUED` | Stop pending work, show blocking reservation if any. | Committed ownership and compatible resources permit `PREPARING`. |
| `PREPARING` | Request graceful stop. | Worker verifies inputs, rights and leases before `RUNNING`. |
| `RUNNING` | Stop, pause or save if supported. | Completion requires durable outputs. Pause advances to `PAUSING`. |
| `PAUSING` | Wait or request stop. | Publish the verified checkpoint or durable import cursor and release the lease atomically with `PAUSED`. |
| `PAUSED` | Resume or stop without a worker. | Recheck durable recovery point before requeueing. |
| `STOPPING` | Show last confirmed progress. | Confirm quiescence and persist final references before `STOPPED`. |
| `INTERRUPTED` | Inspect last verified progress, stop or explicitly resume when eligible. | Reconcile the previous worker and verify compatibility first. |
| `COMPLETED`, `FAILED`, `STOPPED` | Review history. Retry eligible failed or stopped work as a new linked job. | Terminal records remain immutable. |

Workers send internal heartbeats every five seconds with attempt ID, lease generation, monotonic progress and current safe boundary. A coordinator marks telemetry stale after 15 seconds without a heartbeat. This warning alone never releases a lease. Inspect worker identity and liveness, fence obsolete attempts and confirm quiescence before reassigning a resource. If ownership remains uncertain, block conflicting work. An interrupted active state follows the exact [transition table](../../specs/22-backend-api.md). Restart scans preserve queued and paused work. A withdrawn grant blocks new use immediately and initiates safe quiescence for affected work.

### Error contract

Use [HTTP problem details](https://www.rfc-editor.org/rfc/rfc9457.html) with `application/problem+json`. Return an actionable, sanitized detail, stable code, correlation ID and retry advice. Use field paths for correctable validation issues. Example of a second client submitting a stale control revision follows.

```json
{
  "type": "urn:synapse:problem:stale-revision",
  "title": "Job changed",
  "status": 412,
  "code": "stale_revision",
  "detail": "Refresh this job and review its current actions.",
  "request_id": "req_example",
  "retryable": false,
  "current_revision": 5
}
```

| HTTP | Representative code | Recovery |
| --- | --- | --- |
| 400, 413, 415 | `invalid_request`, `payload_limit`, `media_type` | Correct format or reduce request size. |
| 401, 403, 404 | `session_expired`, `scope_denied`, `unavailable` | Reauthenticate or review permission. Hide existence where necessary. |
| 409 | `key_conflict`, `invalid_transition`, `incompatible_checkpoint`, `insufficient_space` | Reconcile facts and request a new decision. |
| 410 | `cursor_expired`, `preview_expired`, `receipt_retired` | Fetch a new snapshot or preview. Resolve prior command history before submitting new work. |
| 412, 428 | `stale_revision`, `revision_required` | Refresh the control representation. |
| 422 | `incompatible_shape`, `unknown_field`, `invalid_parameter` | Present field errors without discarding the draft. |
| 429, 503 | `busy`, `temporarily_unavailable` | Honor retry guidance with the same command key. |
| 500 | `internal_failure` | Retain the request ID and check for an accepted receipt before any retry. |

### Contract tests before adoption

- Replay a start after the receipt is lost, including after worker progress. Expect one run, one first attempt and the same accepted IDs. Submit a different body under that key and expect a conflict.
- Race stop with completion and two clients with revision 3. Only one transition wins. Verify an old attempt cannot publish or acquire the accelerator after recovery.
- Disconnect during pause, truncate event history, restore a backup and reconnect. Require a coherent snapshot, validated recovery reference and no duplicate control.
- Try a foreign origin, invalid root, expired grant, wrong split, sealed replay and pre-commit reveal. Verify denial across payloads, events, caches, logs and exports.
- Simulate unavailable sensors, a full volume and a slow subscriber. Verify explicit gaps, bounded memory, no loss of durable transitions and a responsive operator path.
