# Local metadata and artifact catalog

**Proposed logical model.** The coordinator is the only metadata writer. A worker receives an immutable job description, reads scoped inputs and stages outputs. The browser reads [authorized API projections](../api/contracts.md). Bulk bytes stay in a private local artifact store. No database, migration or application code is delivered in Phase 0.

[Storage specification](../../specs/23-database-design.md) · [Component boundaries](boundaries.md) · [Operator workflows](command-center.md)

## How to read the catalog

The [local schema](../../src/synapse/storage/schema.py) now includes [purpose-specific reviews](../../src/synapse/storage/sources.py) and [intake](../../src/synapse/storage/intake.py). Schema 3 stores selection fingerprints, batches, per-member attempts, one intake slot, verified demos and source links. It uses separate job tables for imports and diagnostics. The coordinator serializes both on the same CPU. The planned general artifact graph, match groups and dataset versions below are still future work.

- Unless a composite primary key is shown, each row has an opaque text `id` primary key. Each `→` denotes a foreign key to the named table's primary key or the indicated unique columns. `PK` marks a composite primary key and `U` a unique constraint. `?` allows null. All other key columns are explicitly required. Prefer restricted deletes. Preserve historical IDs after a reviewed archival or removal action.
- Names, codes, versions, labels, local aliases, exact provider IDs and digests are TEXT. Constrain enumerations, validate lowercase SHA-256 digests and enforce size limits. Normalized UTC timestamps end in `Z`. Revisions, generations, ordinals, counts, bytes, steps, offsets in microseconds and durations in milliseconds are INTEGER. Sizes and durations are nonnegative. Booleans are constrained to 0 or 1. Seeds use a declared integer range or a versioned stream descriptor.
- Measurements are finite REALs or INTEGERs as declared by the metric. Null requires an explicit missing reason. JSON means a bounded, versioned, validated TEXT object. Normalize searchable keys outside JSON. Store no raw tokens, process output, frames, trajectory rows, training tensors or identity maps in this catalog.
- Add `created_at` to durable records and `revision` plus `updated_at` to mutable controls. Start revision at one. Compare and increment on every accepted state change. Telemetry and heartbeats update separate rows. Content, manifests, evaluation facts and completed attempts retain their original meaning.
- Introduce a reference only when its target table exists. For example, the P2 job schema omits the optional training run reference until the P6 migration creates the run table and then adds the nullable key and index. Exercise actual P2 job inserts before and after the upgrade.
- Index foreign keys used for lookups and deletion checks, including reverse indexes on many-to-many associations. Use composite indexes in the filtering and ordering sequence below. Confirm each with query plans at realistic local volumes before retaining redundant indexes. Avoid unbounded joins on the request path.

## Core relationships

This view follows one path from a grouped dataset to a scored model. Multiple runs can share one frozen version. A job may have several attempts, even when the operator sees only one run. Synthetic training or simulation cases can use a scenario profile instead of a demonstration dataset.

```mermaid
erDiagram
    datasets ||..o{ dataset_versions : publishes
    dataset_versions ||--o{ dataset_splits : fixes
    match_groups ||--o{ dataset_splits : partitions
    dataset_splits ||--o{ dataset_members : contains
    experiments ||..o{ training_runs : compares
    dataset_versions |o..o{ training_runs : supplies
    training_runs |o..o{ processing_jobs : tracks
    processing_jobs ||..o{ job_attempts : executes
    job_attempts ||--o{ training_metrics : records
    job_attempts ||..o{ checkpoints : saves
    training_runs ||..o{ model_versions : produces
    models ||..o{ model_versions : groups
    model_versions |o..o{ evaluation_results : scores
    evaluations ||..o{ evaluation_results : reports
```

## P2 · Coordinator, settings and durability

| Table | Key facts and constraints | Read path or invariant |
| --- | --- | --- |
| `schema_migrations` | Integer version PK, migration digest, applied time, application version, minimum reader, backup reference | Append in order. Stop on unknown newer versions, gaps or changed digests. |
| `application_settings` | PK(scope, key), typed value JSON and revision | Store local preferences, intervals, thresholds and root aliases. Protect secrets separately. A settings edit cannot mutate a run. |
| `resource_profiles` | Device aliases, runtime and hardware versions, sensor support, limits JSON, profile digest | A changed profile creates a new version. Snapshot the exact profile used for a run. |
| `storage_roots` | U(alias), volume key, class, quota bytes, reserve bytes, health | Resolve the alias through private host settings. Multiple roots on one volume share a physical capacity check. |
| `processing_jobs` | Kind, owner, `parent_id? → processing_jobs`, `run_id? → training_runs`, payload schema and digest, state, revision, priority, requested time, fault code | Index (state, priority, requested time, id) and (run, created time). Only [the ten states and transitions](../../specs/22-backend-api.md) are valid. |
| `job_attempts` | `job_id → processing_jobs`, ordinal, generation, trigger, launch identity reference, start and finish times, resume point, exit reason, effective settings JSON. U(job, ordinal), U(job, generation) | One active attempt per job. Keep generation monotonic even across restarts. Never treat an OS process number alone as ownership. |
| `worker_heartbeats` | `attempt_id → job_attempts` as PK, generation, receipt time, progress, last completed boundary | Update only for the current generation. Use a fresh handshake after coordinator restart. |
| `resource_slots` | U(kind, device or pool alias, slot index), `attempt_id? → job_attempts`, generation, last ownership change | One exclusive slot per accelerator by default. Bound CPU worker slots. Assign all required slots or none. |
| `storage_reservations` | `job_id → processing_jobs`, `root_id → storage_roots`, generation, purpose, peak bytes, remaining bytes, release time. U(job, generation, root, purpose) | Index active claims by root. Account for extraction, backups, staged results and recovery writes. Reconcile consumed bytes against actual free space. |
| `command_receipts` | U(actor, idempotency key), method, target fingerprint, request digest, expected revision, response code, minimal result IDs and accepted revision, retirement time | Return original acceptance on exact retransmission after reauthorization. Keep a minimal retired-key record to reject unsafe retries. |
| `event_logs` | Monotonic integer sequence PK, kind, resource type and ID, revision, actor class, visibility scope, UTC time, sanitized payload JSON | Index (resource type, resource ID, sequence). Sequence orders changes. Feed cursors also bind the catalog epoch and authorization scope. |
| `hardware_metrics` | PK(profile, device, metric, sample ordinal), `profile → resource_profiles`, observed time, value or reason, unit, support state | Index (device, metric, observed time). Bound raw retention and roll up with counts, extrema and intervals. |
| `operation_previews` | Actor, kind, target revision, scope and body digest, reviewed references, warning codes, expiry, consumed time | A cleanup, export, import or training preview is single-use for a new action. A replay resolves through the receipt first. |

A control receipt stores only accepted facts. Keep event visibility separate from object identity. Audit events may refer to historical resources that are no longer available, so their typed subject IDs are immutable audit values. Resource-specific tables enforce current business relationships with real foreign keys.

## Artifacts, lineage and permission

| Table | Key facts and constraints | Use |
| --- | --- | --- |
| `publication_intents` | `attempt_id → job_attempts`, generation, `root_id → storage_roots`, unique generated target, expected kind, expected digest and bytes when known, status | Identify recoverable staging and finalized bytes after a crash. Only an eligible attempt can publish. |
| `artifacts` | Kind, schema, digest, byte count, `producer_id? → job_attempts`, verification status and time, retention class | A stable reference to immutable verified bytes. Index (kind, digest, bytes). Keep unusable records for diagnosis. |
| `artifact_locations` | PK(artifact, root, storage key), `artifact → artifacts`, `root → storage_roots`, U(root, storage key), availability and last verification time | Track primary and archive copies separately. Keys are store-generated and root-relative. Count each physical copy once. |
| `artifact_inputs` | PK(child, parent, role), both IDs → `artifacts`, no self-reference | Index (parent, child). Reject cycles before publication. Trace every derivative, including predictions, reports and caches. |
| `artifact_pins` | PK(artifact, purpose, owner reference), `artifact → artifacts`, reason, expiry where allowed | Check latest, best, promoted, manual, active, report and other retained references before cleanup. |
| `sources` | Category, provider, sanitized provenance, private evidence reference, review state, retention policy | Separate professional, personal and simulated data. No public identity or evidence paths. |
| `source_reviews` | `source_id → sources`, purpose, sequential review number, decision, reviewer alias, basis, evidence reference, reviewed time, expiry or withdrawal time. U(source, purpose, review number) | Append a new decision to withdraw or supersede. Index the newest review by source and purpose. |
| `artifact_sources` | PK(artifact, source), `artifact → artifacts`, `source → sources`, intake time | One content item may have several origins. Preserve all without combining permissions. |
| `job_permissions` | PK(job, review), `job → processing_jobs`, `review → source_reviews`, authorized purpose | Freeze the supporting review IDs and recheck current rights before dispatch, reads, publication, resume or export. |

Deduplication must never transfer a grant from one provenance record to another. Freeze the exact authorized source associations used by each version or run. On expiry or withdrawal identify affected source associations, traverse descendants and mark restricted uses unavailable pending review. A separately cleared derivation needs its own recorded evidence. Protect existing bytes during the decision. If the grant check is unavailable, fail closed.

## P3–P5 · Match registration and split isolation

| Table | Key facts and constraints | Read path or invariant |
| --- | --- | --- |
| `import_items` | `job_id → processing_jobs`, ordinal, `source_id → sources`, `demo_id? → demos`, stage, size, digest, verified progress, reason. U(job, ordinal) | Index (job, stage). Preserve failed and duplicate receipts. Revalidate partial items before resume. |
| `matches` | Scoped provider match reference, match date, event, map ID, map build, game version, round count, quality | Use a local ID even when provider metadata is missing. Index (map, date, id). Group related maps and alternate recordings before publishing. |
| `players`, `appearances` | Pseudonymous player IDs. Appearance PK(match, player, stint) with FKs to `matches` and `players`, team alias, side, role evidence and valid interval | Index (player, match). Track reconnects and side changes. Keep the optional private identity mapping outside the catalog. |
| `demos` | `artifact_id → artifacts`, U(artifact), `match_id? → matches`, intake status, imported time, format, duplicate-review state | Serialize content registration by verified digest and byte count. Unknown or conflicting matches cannot enter a frozen dataset. |
| `parse_versions` | `demo_id → demos`, `job_id → processing_jobs`, parser/build/profile digest, quality state, `tables_id → artifacts`, `audit_id → artifacts` | Index (demo, profile digest, created time). Retain separate versions and unsupported intervals. |
| `map_profiles` | U(map, build, calibration version), transform parameters, units, floor bands, reviewed status, optional approved imagery artifact | Reject unverified overlays. Preserve native world positions outside the database. |
| `match_groups`, `group_matches` | Grouping rule version and membership digest. Membership PK(group, match), FKs to `match_groups` and `matches` | Preserve historical groups. A regrouping creates a new identity. Reject a match appearing in multiple groups within one version. |
| `evidence_access` | `match_id → matches`, access category, purpose, actor class, scope, timestamp and optional protocol ID | Record inspection, calibration, teaching and unsealing against stable match IDs. Index by match and time. Resolve through grouping history to prevent reclassification of inspected evidence as fresh holdouts. |
| `datasets`, `dataset_versions` | Dataset name and purpose. Version U(dataset, version), `dataset → datasets`, `manifest_id → artifacts`, split digest, seed, grouping version, sample profile, feature and label versions, normalization reference | Index (dataset, created time). Only finalized versions are usable. Mutable build progress belongs to a job. |
| `dataset_splits` | PK(version, group), `version → dataset_versions`, `group → match_groups`, partition enum train, validation or test | One assignment per complete group per version. Index (version, partition, group). |
| `dataset_members` | PK(version, demo), `(version, group) → dataset_splits`, `demo → demos`, `parse → parse_versions`, source-review references, eligible counts | Enforce parser ownership of the demo and match membership in the selected group. Every member inherits its group's partition. |

Reserve inspected groups for training or exclude them. Freeze reviewed group membership and the split digest before window creation. Stage derived files against that assignment. Publish only after verifying identical membership, no repeated match across assigned groups, disjoint source keys, train-only statistics and the [sampling contract](../../specs/08-dataset-engineering.md). Store shard IDs, anchor indexes, transforms, masks, label offsets and rejection counts in the manifest. Keep a past-valid observation index independent of the scored-anchor index. Keep test truth on a separate reader path. A display filter never changes split membership.

## P6–P8 · Runs, recovery and scoring

| Table | Key facts and constraints | Read path or invariant |
| --- | --- | --- |
| `experiments` | Name, question, hypothesis, protocol digest, comparison and selection criteria, `parent_id? → experiments`, conclusions and limitations | A scientific question can contain multiple runs. Record a linked experiment for a changed protocol. Append dated interpretations without revising results. |
| `model_definitions` | Versioned graph, ordered features, input/output shapes, mask rules, architecture digest, parameter count | Validate allowlisted layers and tensor shapes. Freeze the definition before the run. |
| `training_runs` | `experiment_id → experiments`, `definition_id → model_definitions`, `dataset_version_id? → dataset_versions`, `profile_id → resource_profiles`, `manifest_id → artifacts`, `parent_id? → training_runs`, seed, config digest, active and paused durations, peak RAM and VRAM | Index (experiment, created time). A simulation-only run needs a frozen scenario manifest. Derive measured duration and peaks from its own attempt records. |
| `training_metrics` | PK(attempt, step, split, metric, slice), `attempt → job_attempts`, epoch, unit, support, observed time, finite value or missing reason | Index (attempt, metric, split, step). Use a reserved overall slice. Coalesce identical retransmissions and reject contradictory duplicates. |
| `run_segments` | PK(run, segment number), `run → training_runs`, `attempt → job_attempts`, first step, last step, active duration, selected flag | Require the attempt's job to reference this run. The canonical trace has disjoint selected step ranges. Preserve rolled-back segments for audit. |
| `checkpoints` | `attempt_id → job_attempts`, `artifact_id → artifacts`, U(artifact), epoch, completed step, next-sample cursor, compatibility digest, saved time, integrity state | Index (attempt, completed step). The referenced file carries [all restart state](../../specs/25-model-management.md). A manual and periodic save may refer to the same verified boundary. |
| `checkpoint_pointers` | PK(run, role), `run → training_runs`, `checkpoint → checkpoints`, revision | Independently enforce latest recoverable and validation best within the same run. Pin manual and retained periodic saves separately. |
| `models`, `model_versions` | Family name and revision. U(model, version), `model → models`, `run → training_runs`, `checkpoint → checkpoints`, `weights → artifacts`, compatibility digest, export status | Verify checkpoint and run lineage. Preserve original versions when exported, archived or superseded. |
| `promotions` | `model_id → models`, `prior_id? → model_versions`, `chosen_id → model_versions`, family revision, reason, actor, evidence reference. U(model, family revision) | The selected version is the last committed promotion for its family. A rollback appends a new selection. Require compatible versions and active pins. |
| `evaluations` | `job_id → processing_jobs`, `manifest_id → artifacts`, `dataset_version_id? → dataset_versions`, split, selection digest, scoring version, authorization and release status | Freeze controls and prediction set before sealed scoring. Index (dataset version, split, created time). Separate protocol-level scoring from educational reveals. |
| `evaluation_results` | `evaluation_id → evaluations`, contender ID, `model_version_id? → model_versions`, metric, slice, unit, support, estimate, interval or missing reason. U(evaluation, contender, metric, slice) | A mathematical control uses a frozen definition in the manifest. Include a model reference for a trained contender. Full paired data stays in verified artifacts. |
| `predictions` | `version → dataset_versions`, anchor ID, observed-input digest, `job_id → processing_jobs`, `outputs_id? → artifacts`, commitment time and revision | Each immutable output binds all selected model and control versions to one anchor. Do not attach labels to the preview. |
| `prediction_reveals` | `prediction → predictions` as PK, released by, released time, `reveal_result_id → artifacts` | Require a committed output and eligible unsealed scope. Persist the initial disclosure with scores or an explicit missing-label reason. Serve authorized repeats from the same result. |

The immutable run manifest includes dataset and split digests, feature and target versions, transform identity, initial weights, loss, hyperparameters, seed streams, Git commit and dirty flag, dependency locks and resolved versions, hardware configuration, driver, runtime, evaluation code and stop rules. Record every bounded recovery adjustment with its effective step, prior value and reason. Keep mutable notes and run status separate from immutable inputs. See [experiment requirements](../../specs/24-experiment-management.md).

## P9 onward · Simulated and visual evidence

| Table | Key facts and constraints | Read path or invariant |
| --- | --- | --- |
| `simulation_runs` | `job_id → processing_jobs`, `scenario_id → artifacts`, episode ordinal, seed, physics version, reward digest, `trace_id? → artifacts`, outcome and duration. U(job, ordinal) | Preserve reset boundaries. Keep simulator truth in restricted traces, separate from actor observations. |
| `policy_versions` | Kind, `model_version_id? → model_versions`, `policy_manifest → artifacts`, compatibility digest and generation | Freeze scripted, randomized and learned opponents with their settings. Require a model for a learned policy. |
| `league_generations` | `run → training_runs`, `parent_policy → policy_versions`, `training_pool → artifacts`, `evaluation_panel → artifacts`, `candidate? → policy_versions`, interaction budget and sampler version | Keep evaluation draws separate. Freeze the candidate once per run after verifying that all opponent digests are unchanged. Store sampler state in the checkpoint. |
| `selfplay_tournaments`, `selfplay_matches` | Tournament pool and panel manifest. Match U(tournament, pair, leg), `tournament → selfplay_tournaments`, `simulation → simulation_runs`, both policy IDs → `policy_versions`, side, seed, validity, outcome and rating order | Index both policy IDs and the deterministic tournament order. Validate paired side swaps. Score a completed valid result once. Derive historical ratings from frozen inputs. |
| `curriculum_checks` | `policy → policy_versions`, level, panel digest, eligible counts, score, retained skill deltas, decision, optional override reason | Index (policy, level, created time). Manual overrides do not count as measured advancement. |
| `recordings` | `source → sources`, `review → source_reviews`, session key, scoped capture mode, start, stop, stop reason, `recording_id? → artifacts` | Enforce explicit consent and scope. Lost source or consent stops intake. Never log private window titles. |
| `alignment_versions` | `recording → recordings`, `manifest → artifacts`, clock model, residuals, exclusions and status | Keep frame indexes and embeddings outside SQLite. Cache identity includes consent, source, transform and encoder. |

The first dataset membership tables cover structured demos. Before introducing visual or simulated training, add equivalent source-specific memberships and session or episode grouping with the same disjointness checks. Registration alone never authorizes a new type of model input.

## Transaction boundaries

**Command admission.** Authorize the actor and check the receipt key. Within one short write transaction recheck the key, object revision, permissions, preview, resource estimates and legal transition. Insert the new job or update its control state. Persist the receipt, consumed preview and event together. Losing an HTTP response cannot launch a second copy. Workers never act on uncommitted data.

**Exclusive work.** Claim the queued job, all required compute slots and remaining disk reservations in one transaction. Assign a fresh attempt and generation before dispatch. Only the current owner may update progress or publish. Recheck free space against outstanding claims per physical volume at write boundaries. A stale heartbeat triggers investigation. Require process and generation evidence before releasing or reusing a slot. If the prior owner may still be running, keep the resource unavailable.

**Artifact publication.** A database transaction cannot make an external file durable. Use a recorded intent and two verification boundaries.

1. Reserve enough bytes to keep the old copy and stage a new one. Persist the intent under a generated location. Close and flush staged content and verify digest, structure and size before finalizing to a fresh same-volume name.
2. Recheck ownership and permission. Commit the artifact, location, parents, updated pointers, progress, completed intent and event together. When acknowledging a training pause, verify the worker has relinquished execution, then commit the recovery pointer, `PAUSED` state and lease release atomically.
3. After restart inspect incomplete intents, unavailable volumes and dangling references. Quarantine unreferenced finalized bytes for review. Mark missing or corrupt references unusable. Preserve the prior verified checkpoint and explain any lost progress. Keep an uncertain lease fenced until the earlier worker is accounted for.

**Holdout release.** Resolve group membership from the frozen split, record the chosen configuration and complete prediction set, then authorize the separate scorer. Commit scores and release scope only after anchor support matches. Preserve a failed evaluation if one contender has invalid outputs. Log educational disclosure separately. Exclude a cohort from future confirmatory claims after it has influenced development.

## Migration and restore plan

Start with local rollback journaling, short writes, paged reads and a bounded coordinator queue. Enable and verify [foreign keys](https://www.sqlite.org/foreignkeys.html) on every connection before transactions. Consider [WAL](https://www.sqlite.org/wal.html) only after checking the runtime patch level, filesystem, contention, checkpoint behavior and restore procedure against [the compatibility review](../research/compatibility.md).

1. **Preflight.** Stop new admissions. Reach durable worker boundaries and reconcile ownership. Check migration order and digests, runtime support, free bytes, current schema and active clients. Refuse unknown newer versions.
2. **Back up.** Use a [consistent SQLite snapshot](https://www.sqlite.org/backup.html) with a separately verified manifest of referenced artifact digests, locations and protected dependencies. Preserve retention pins through the restore rehearsal. The database snapshot alone cannot recover a missing model file.
3. **Apply.** Run a reviewed step in a short [transaction](https://www.sqlite.org/lang_transaction.html) where supported. Stage large file conversions separately under new IDs and leave the old version readable. Verify row counts, key uniqueness, old and new references, split disjointness and checkpoint compatibility. Run both [integrity and foreign-key checks](https://sqlite.org/pragma.html) before recording the version.
4. **Recover.** On error roll back the uncommitted change. If the change cannot be rolled back, restore the verified snapshot in an isolated location, validate artifact references and preserve failed evidence. Never overwrite the only viable copy.
5. **Reopen.** Reconcile jobs, checkpoints, ownership and rights. Invalidate stale previews, event cursors and controls after restore by changing the catalog epoch. Recheck grants against any newer withdrawals. Keep use blocked if current consent is uncertain. Require fresh snapshots before controls resume.

## Required recovery and integrity tests

| Exercise | Required observation |
| --- | --- |
| Double-submit an import, then reimport the same demo under a second source | One physical content item, separate provenance, independent permission review and no duplicate eligible rows. |
| Assign a complete match to two groups in the same dataset version | Freeze fails even if the demo bytes differ. Earlier versions retain their original assignments. |
| Race two jobs for one device and the last safe storage reservation | Exactly one complete allocation. The other job keeps no partial claims. |
| Lose a worker before finalization, after rename or immediately after metadata commit | Reconciliation distinguishes incomplete stage, orphan and committed artifact. The latest usable checkpoint survives. |
| Retry metrics after a rewind | Identical samples deduplicate. Conflicting values require investigation. The selected trace has no double-counted step. |
| Restore a backup with an old cursor, a missing volume and withdrawn permission | The feed requires a snapshot, missing artifacts stay unavailable and withdrawn data remains restricted. |
| Interrupt a schema migration and retry from every supported prior version | Structural integrity, foreign keys, counts, pointers and sample memberships match the verified expectation after recovery. |
