# Local operations API v1

This is the implemented subset of the [long-term catalog](contracts.md). Compare the [generated HTTP and event schemas](v1.json) with `.\.venv\Scripts\python.exe -B scripts/check_protocol.py`. To make a reviewed change, run it with `--write` and inspect `git diff -- docs/api/v1.json`. The exporter builds the route table offline. It starts no server, opens no catalog and contains no session data.

## Connect locally

Use the [development profile](../tutorials/local-setup.md). Start `.\.venv\Scripts\synapse.exe console` in an interactive terminal. Use the exact printed address on IPv4 loopback, normally `http://127.0.0.1:8765`. The port can be selected with `--port`. Press Enter for a new pairing code or enter `q` to stop the service. Do not put codes, cookies or headers in URLs, files, screenshots, shell history or bug reports.

One trusted owner can pair up to eight browser sessions. A code works once, expires after five minutes and permits six attempts. The session expires after one hour or on service restart. Local loopback HTTP assumes a trusted machine, browser and other local software. It does not provide transport encryption or protection from a compromised account. Do not proxy, tunnel or expose the listener.

The service enforces the exact Host, same-origin writes and socket upgrades. It accepts no cross-origin credentials, no forwarded host authority and no browser-specified filesystem locations. It uses an HTTP-only, SameSite Strict cookie scoped to the API path and a session-specific anti-forgery header. See [request forgery controls](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html) and [WebSocket controls](https://cheatsheetseries.owasp.org/cheatsheets/WebSocket_Security_Cheat_Sheet.html). No cloud or external server is needed.

## Changes from the proposal

All operations use `/api/v1`. The generated contract is authoritative for fields and bounds. Unimplemented research routes return no data. Status codes and descriptions are sanitized. Writes use JSON objects up to 256 KiB. Missing or extra fields, duplicate keys, nonfinite numbers, incompatible types and query parameters on writes are rejected.

| Operation | Contract |
| --- | --- |
| `POST /pair` | Exchange the trusted launcher's one-time code for a session cookie, CSRF value and expiry. |
| `GET /session`, `POST /sign-out` | Recover the current CSRF value or revoke the session with an empty JSON object and its CSRF header. |
| `GET /snapshot`, `GET /system` | Read the latest 50 priority diagnostic jobs, totals, settings, recent events and a consistent cursor. The snapshot also counts active import items and unique registered demos. System readiness is sampled separately. |
| `POST /diagnostics` | Supply one preset, `quick`, `standard` or `extended`. Returns HTTP 202 with a receipt. Only the synthetic CPU diagnostic is available. |
| `GET /jobs`, `GET /jobs/{id}` | Page through job state, progress, queue position and current controls. A single job includes its control ETag. Filter the list by `state`. |
| `POST /jobs/{id}/commands` | Accept a single supported `action` from pause, resume, stop and retry. The returned revision acknowledges the request. Wait for confirmation before assuming the transition is finished. |
| `GET /settings`, `PATCH /settings` | Read the ETag and preferences or change only the allowed fields. Sensor alerts never change vendor controls. |
| `GET /logs`, `GET /events` | Read bounded, allowlisted activity or replay durable updates. Filter logs by `job_id`. No process output or raw request bodies are exposed. |
| `GET /hardware` | Return timestamped host and selected GPU counters, unavailable reasons, age, scheduler hold and a sequence for incremental reads. |
| `GET /storage` | Return current space, active reservations, recovery limits and a bounded inventory of the seven managed categories. Read only. |
| `GET /project` | Project public task fields, issue codes and up to six local revision IDs. No caller-specified file, ref or command. |

Include `X-Synapse-CSRF` on every authenticated POST and PATCH. Resource mutations also need an `Idempotency-Key` of 16–96 letters, digits, hyphens or underscores. Use a fresh random key per intent. Actions and preference changes require `If-Match` with the exact strong revision ETag from the addressed resource. A repeat with an identical request returns the original receipt even after progress. A different request reusing a key receives 409. A stale revision receives 412 with `current_revision`. Refresh, review and issue a new command deliberately. An accepted retry of a terminal job creates a linked job. See [worker recovery](../tutorials/job-recovery.md).

## Review and import

Follow the [source checklist](../tutorials/source-review.md) and [local intake guide](../tutorials/demo-intake.md). All operations require a paired owner. The inbox is a fixed local root. No endpoint accepts file bytes, a filesystem location or an external URL.

| Operation | Contract |
| --- | --- |
| `GET /inbox` | Session-bound availability list, labels for the local picker, handles, count, size, modification time and exclusions. Never save a listing in a URL. |
| `GET /sources`, `POST /sources`, `GET /sources/{id}` | Register reviewed handles, category, provider and retention. Inspect the latest decisions, UTC dates and private evidence references. A new source has no grant. |
| `POST /sources/{id}/reviews` | Append an allow, deny or withdrawal for exactly one purpose. Requires the current source revision. |
| `POST /imports/preview` | Supply the source and its revision. A new preview reads and hashes only that selection. Repeat the key within its lifetime to recover the result. No bytes are staged. |
| `POST /imports/preview/cancel` | Submit the same source and preview key from that session to request cancellation. No persistent job is created. |
| `POST /imports` | Confirm a single-use preview with the same source and revision. Optional `ordinals` select one or more valid entries. Omission selects every valid entry. HTTP 202 acknowledges a batch, with individual results available from the batch endpoint. |
| `GET /imports`, `GET /imports/{id}` | Active batches first, then history. Each batch references its exact source and intake review. Member state, attempted bytes, generation, latest update, reason and current actions. Use the member revision for commands. |
| `POST /imports/items/{id}/commands` | Cancel or independently retry that member. Wait for a confirmed terminal state. A retry preserves the item and creates a new attempt. |
| `GET /demos`, `GET /demos/{id}` | One row per digest with independent source links. Order by `recent`, `oldest` or `largest`. Details include explicit metadata gaps, pending group review and parse and training status. |

Send the revision as a quoted `If-Match` value such as `"r2"`. Resource commands use durable receipts. Preview keys are temporary and scoped to the session. Lists use `limit` from 1 to 100 and `offset` from zero. Invalidation events begin with `source.` or `intake.`. Refresh the affected list on an event, a reconnect or a permission cutoff. The general job list continues to describe diagnostics. Intake state and commands live under `/imports`.

In a snapshot, `active` counts nonterminal diagnostics. `active_imports` counts queued, copying and cancelling items. `registered_demos` counts unique content rows across all integrity and permission states. Each duplicate receipt leaves that count unchanged. Clients displaying details across separate pages must match each origin and batch to the current intake review and its expiry. Missing source information keeps the details restricted.

## Generated map

Authenticated `GET /api/v1/maps/calibration` returns a fixed coordinate profile and two [generated tracks](../tutorials/calibration.md). It takes no source selector, opens no recordings and schedules no job. See the [schema](v1.json) and [socket test](../../tests/spatial/test_grid.py).

## Read operating data

The three operating views require pairing. Each has its own `observed_at`. They are sampled independently from the transactional job snapshot. Keep their timestamps when presenting an older value or reporting a fault.

**Hardware.** Start with `/hardware?after=0&limit=300`. The service keeps the newest 300 frames in memory, in increasing sequence order. Poll with the returned `sequence` as `after`. The default limit is 300 and the valid range is 1–300. On `reset` replace the local window. A cursor ahead of the producer or too far behind the requested window cannot be continued. Clear history on a new service session. These sequence numbers are independent of the catalog event cursor.

Each frame includes UTC `recorded_at` and `interval_s`. A null counter has a reason in `missing`. The `last_valid_at` map keeps the most recent valid time since service start. Initial CPU load and disk rates need two readings. RAM and disk space use bytes, disk activity uses bytes/s, temperatures use °C and device power uses watts. The service reports host-wide activity and the uniquely matched configured adapter. Missing GPU counters are expected on a CPU selection. No framework or user process list is loaded.

`stale` is true before the first frame or when monotonic age exceeds the larger of five seconds and three sampling intervals. `dispatch_hold` names a startup, unavailable monitor, vendor thermal or power warning, or sustained low-memory condition. See [pressure recovery](../tutorials/job-recovery.md#when-dispatch-is-on-hold). An alert preference cannot disable these guards.

**Storage.** `projected_free_bytes` subtracts outstanding holds from current project-volume free space. Category counts are logical file bytes. The first read starts one background scan. Reuse the result for 60 seconds, then show the old result as stale during refresh. A scan visits at most 150,000 entries and checks a 25-second deadline between visits. Pending, inaccessible and scan-limited results have an issue and an unknown byte count. A projection is advisory. Admission checks current bytes and reservations in a transaction.

**Project.** The [reader](../../src/synapse/monitoring/project.py) checks only the reviewed plan headings, status values and ledger issue IDs. A changed task list fails closed. A partial issue list is flagged. The response distinguishes matching public documents, local edits and unavailable metadata, with a known revision for reference. The 30-second cache includes no branch subjects, author details, raw prose, arbitrary links or paths. A match describes the plan and ledger only.

## Recover a subscription

Start at the snapshot's `event_cursor`. Connect to `/api/v1/events` by WebSocket and send one JSON object containing `after` within five seconds. New events arrive in ordered batches of at most 100 with message type `events`. Only the initial subscription is accepted from the client. The session must remain valid. A mismatched previous cursor requires a catch-up read or new snapshot. Never advance a cursor solely from a mutation receipt.

History replay uses the last 2,048 committed events in the current catalog epoch. Older cursors, future cursors and restored databases require a new snapshot. HTTP 410 and socket close 4410 indicate expiry. Re-pair on HTTP 401 or socket close 4401. A slow feed can close with 1013. Use capped backoff and refresh before enabling conflicting controls. Paginated jobs and logs use 50 items by default and up to 200. Their page cursors expire on a new committed event. The underlying activity history is kept locally.

The browser tracks the socket cursor separately from snapshot reads. A newer HTTP snapshot may arrive before a previously committed event. Only contiguous stream delivery advances the connected socket's cursor. Reconnection starts from a new snapshot. [Loopback tests](../../tests/api/test_service.py) exercise real sockets, concurrent clients, repeated requests, disconnect, stale revisions, invalid inputs, session expiry, server restart and bounded replay. [Operating tests](../../tests/integration/test_operations.py) cover missing counters, stale readings, storage limits and rejected metadata.

## Private pilot review

Authenticated `GET /api/v1/pilot` returns the selected version and aggregate split, round, interval, segment, observation, anchor and label counts. `GET /api/v1/pilot/replay` returns a training-only preview with two anonymous tracks, a common time step and death offsets in microseconds. Both return JSON `null` when selection, permission or receipt checks fail. The endpoints never trigger a build. See [local verification](../tutorials/private-pilot.md).

Authenticated `GET /api/v1/pilot/forecast` returns a locally pinned result summary with two endpoint examples. It requires current analysis and training grants. Missing, changed or withdrawn bindings return `null`. The endpoint cannot start a run, open test labels or read model tensors.

## Interactive learning

Use the paired session and CSRF header as above. Paths are relative to `/api/v1`. Training is polled separately from the diagnostic event feed. Use a fresh UUID idempotency key per logical start, command and forecast. Reuse it for retries with the same body and revision.

| Operation | Semantics |
| --- | --- |
| `POST /training/validate` | Validate a strict draft, permission, runtime path, power, RAM and disk. Return a review token, shape, allowances and code and dataset references. |
| `POST /runs` | Supply draft and token. Recheck before admission. Return 202 with ID, state and revision. |
| `GET /runs` | Up to 64 visible records with effective settings, progress, curves, checkpoint references and layer summaries. No example payloads. |
| `POST /runs/{rid}/commands` | Require If-Match revision and action. Promotion and rollback also check the previously selected run. Acknowledgement can precede the worker save. |
| `GET /runs/{rid}/verify` | Rehash saved files and read up to 32 recent events. |
| `GET /observations/{rid}/{index}` | Return version, run, index 0–23, channels and 32 raw history frames. No label or future availability flag. |
| `POST /predictions` | Commit one or two best versions and stationary and velocity endpoints on the same context. Return the ID, requested selection, versions and tips. |
| `POST /predictions/{pid}/reveal` | Supply an empty object. Require a committed forecast and current permission. Return the forecast ID and actual XY or null. |

Refresh state after a conflict. Never guess a revision or treat an accepted pause as a durable checkpoint. See [controls and recovery](../tutorials/training.md).

## Behavior summary

Paired `GET /api/v1/pilot/behavior` projects the latest completed local speed comparison. It verifies the report digest, current pilot and permission binding, manifest and audit checksums, group order, seed and arm coverage and matched support. On unavailable evidence the view returns null. It exposes group-level metrics and gate outcomes only. The API does not load weights, read raw trajectories, grant access or launch fitting. The [operator view](../experiments/behavior.md#private-review) refreshes while open.

## Simulation episodes

Paired `POST /api/v1/simulation/episodes` accepts a source and a view. The source is either a setup or an earlier trace. The setup contains layout (switchyard or foundry), mode (escort, courier, direct or hold), seed (0–999999), mirrored (boolean) and cap (1–288). Runner is the default view. Spectator is explicit. Headless omits display frames. There is one bounded preview slot, with HTTP 429 while occupied. A retry recomputes the same episode without writing files.

```json
{"source":{"layout":"switchyard","mode":"escort","seed":17,"mirrored":false,"cap":288},"view":"runner"}
```

A successful result contains course geometry, view, steps, outcome, reward, frames and trace. Frame zero is reset. Each subsequent frame follows one action. Runner frames expose local masked slots. Only spectator responses contain the sentry state and absolute goal. The browser's replay data and event history are operator information. Policy inputs are restricted to the [30-value environment vector](../../specs/17-simulation-engine.md).

Send the result's trace as the next source to reconstruct the stream. It includes the setup, version, binding, ordered actions and a digest for every frame. The first divergence returns a mismatch frame and expected version without frames. Malformed actions and out-of-range settings return HTTP 422. The common 256 KiB request limit applies. See [the operator guide](../tutorials/simulation.md).

## Policy study

Paired `GET /api/v1/simulation/study` returns null when no study exists. Partial studies include only finished arms. A complete study checks its eleven result files. Gates require a separate verified inventory of all eight records. The reader rechecks each panel from trial rows and enforces ordered advancement. Inconsistent records produce HTTP 409. The response includes training update statistics in points, seconds and decisions per second, evaluation counts, panel intervals, side scores and blocking reasons. This read never loads tensor weights or exposes filenames or observations. See [local reproduction](../experiments/relay-policy.md#local-reproduction).

## Arena

Paired `GET /api/v1/arena` lists completed local league summaries and a count of excluded studies. It reads pinned reports, validates the decision journal and recomputes gate conditions. The public projection includes a short report identifier, aggregated counts, rates, bounds, training contributions, behavior summaries and decision history. It omits paths, model tables and training receipts.

`GET /api/v1/arena/{tag}/{index}` takes a 16-character lowercase hexadecimal identifier from the list and a zero-based match number under 1000. Select the matchup in report order, multiply its index by 100, then add twice the zero-based seed offset and one for a side swap. A replay requires the complete schedule and matching state digest. It returns spectator frames, walls, tactic names and outcomes. Missing or unverifiable playback gives 409. Invalid parameters give 422. Neither read mutates league state. [Rollback](../tutorials/arena.md#explicit-rollback) runs locally.

## Generated visual study

Paired `GET /api/v1/vision/study` returns `null` without a complete local CUDA run. Otherwise it checks the current workload inventory and projects the latest completed study into validation counts, times, GPU peaks, selected encoder and size, held-out correct count, probe counts and cache bytes. An inconsistent selection, incompatible source inventory or invalid support yields HTTP 409. There is no endpoint for recording, uploading or fetching images, model weights, consent events or personal clips. See [practice controls](../tutorials/vision.md).

## Team evidence

Paired `GET /api/v1/teams/recorded` returns the latest completed [HLTV comparison](../experiments/recorded-teams.md) or `null` when absent. Recheck permission, origin and source and output inventories. A mismatch returns 409. The response contains train and validation support, errors, three training folds, side breakdowns, timing and up to 96 training frames. Each contains two T and two CT positions in order with predicted and recorded 500 ms displacements. No IDs, filenames, weights or validation tracks are served. The request never starts training.

Paired `GET /api/v1/teams` reads the latest complete local Crosswind folder. It verifies the exact source and output inventories, returns `null` when no complete study exists, and reports a short receipt tag, nine aggregates, gate counts, blockers and CPU measurements. `GET /api/v1/teams/{tag}/{arm}/{index}` reconstructs one trial, checks the stored result and action trace digest, then returns spectator positions, heading, health, ammunition and hold counts. The zero-based arm follows the returned row order. Indices 0–99 alternate west and east for each seed. A stale tag or evidence mismatch returns 409. Unsupported indices return 422. Neither route starts a workload, updates the league or accepts user files. See [team replay](../tutorials/teams.md).

## Recorded transfer

Paired `GET /api/v1/transfer` returns `null` without a complete private [comparison](../experiments/transfer.md). A changed grant, parent checkpoint, protocol, inventory or invalid report yields 409. The response includes eligible and candidate counts, matched overall and 2v2 slices, CPU timings in seconds and parent RSS in bytes. Scores follow constant velocity, self-only and teammate order. Each includes the mean 8 Hz and 4 Hz errors, equal-round gap, count of worse rounds and optional 95% interval. An empty slice has no scores. The endpoint accepts no data source or model parameters and exposes no frame, identifier, digest or path.

## Private CPU inference

Paired `GET /api/v1/inference` returns `null` when no completed study exists. A stale transfer parent, revoked permission, changed source or invalid timings return 409. The [inference view](../experiments/inference.md) includes support, eight model, rate and batch combinations, median and p95 microseconds, setup time, maximum coordinate differences, elapsed seconds and sampled parent memory in bytes. The reader recomputes the timing decision from the saved traces. Raw samples, features, identifiers and coefficients remain private. A read never launches a job.

## Independent transfer evidence

Paired `GET /api/v1/transfer/independent` verifies the completed private panel, source reviews, model, projection receipts and score inventory. It returns five local display labels, round and window counts, 2v2 support, mean errors at both rates in velocity, self-only and teammate order, the equal-match summary, gain interval and sampled costs. It excludes source URLs, raw rows, identifiers, digests and model data.

Paired `GET /api/v1/transfer/layouts` checks the current simulator probe against the frozen parent and source inventories. It recomputes both gate decisions from seat outcomes and returns familiar wins, unseen wins and pass flags. Each endpoint returns null without a completion marker and 409 for invalid evidence. Reads do not start workers.

During startup, a failed recorded report check on `/transfer`, `/transfer/independent` or `/inference` returns retryable 503 `verifying_demos` while the owner still has deferred checks. Once the queue drains, ordinary report validation errors remain 409. The simulator comparison is independent.
