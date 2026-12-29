# Component contracts

[Architecture specification](../../specs/04-system-architecture.md) · [Diagrams](../diagrams/README.md) · [HTTP and events](../api/contracts.md) · [Relational design](data-model.md)

These are proposed module and process boundaries within one local application. Components are logical responsibilities. They do not imply 25 servers, packages or independently trained networks. A first implementation may be a function, a small adapter or a scripted control.

## Shared vocabulary

- **Reference** means a typed opaque ID, schema version, length and content digest resolved by a trusted local store. A consumer checks permission for its particular purpose at access time.
- **Anchor** means a match group, recording, round, actor, life segment and integer observation time. A target also specifies horizon and tolerance. Join by keys, never by row position.
- **Observation** carries ordered values, masks, units and an availability time. **Truth** belongs to a different reader. The same division applies to simulator state and each actor's restricted view.
- **Work** binds a command receipt, job, attempt generation, resource reservation and immutable configuration. A stale generation cannot publish. Metric records carry attempt, step, split, name, unit, count, time and value or an explicit absence.
- All numerical ceilings below are **initial design targets**. The [benchmark protocol](../benchmarks/README.md) controls measurement and revision. “Bounded” means an explicit configured limit enforced before allocation or enqueue, with the actual bound recorded in the run profile.

## Evidence plane

| Component and responsibility | Inputs, dependencies and output interface | Failure and recovery | Acceptance test and resource target |
| --- | --- | --- | --- |
| 01 · Acquisition | Scoped handle and rights record through [intake](../../specs/06-data-acquisition.md) plus storage grant → content reference and per-source receipt | Untrusted, partial or duplicate bytes → quarantine, resume verified work or link existing content | Interrupt one member of a batch. Originals unchanged and only one published copy. Stream fixed chunks with an expansion cap. |
| 02 · Demo parser | Verified demo and parser profile → ordered replay tables, time calibration and field audit | Unsupported version or broken timebase → isolate bad intervals or block the build | Compare a manual round and both adapters. Initially one file in flight. Measure peak memory and decoded seconds/s. |
| 03 · Dataset manager | Eligible replay references, group assignments and catalog → frozen manifest, partitions and shard handles | Duplicate group or missing parent → refuse freeze and rebuild a new version | Reorder sources and replay assignments. Identical partitions, one bounded row group per active reader initially. |
| 04 · Validation | Raw or derived references, schema, grant and quality rules → evidence, rejection codes and eligibility | Failing invariant → prevent publication, keep affected keys and safe diagnostics | Inject missing, future and conflicting rows. All seeded violations detected. Stream counts with bounded examples per reason. |
| 05 · Feature engineering | Approved segmented rows and training statistics → [past-only tensor](../../specs/09-feature-engineering.md), separate labels and offsets | Stale state or unreliable field → exclude window or apply the declared optional mask | Mutate future inputs, compare chunked and contiguous output. Keep only required overlap plus one batch per stream. |
| 06 · Map intelligence | World coordinates, versioned calibration and display filters → projection, bins and view layers | Missing imagery or inconsistent orientation → use native grid and suppress unverified overlays | Round-trip within 0.5 pixel on synthetic cases. Bound rendered points by the viewport while keeping full source precision. |

## Policy plane

| Component and responsibility | Inputs, dependencies and output interface | Failure and recovery | Acceptance test and resource target |
| --- | --- | --- | --- |
| 07 · Visual perception | Consenting aligned frames, validity masks and encoder version → timestamped embeddings or detections | Lost target, rights or alignment → halt, invalidate cached outputs and request review | Audit focus and future-frame exclusion. Measure batch-one p95 latency below the chosen frame interval before online use in simulation. |
| 08 · Mechanical behavior | Own motion history and, later, simulated local goals → XY forecast or a distinct simulated action head | Shape, unit or action mismatch → reject adapter and use validated scripted control in simulation | Verify known trajectory and valid outputs. At 16 Hz a controller shares 62.5 ms with its full decision path. |
| 09 · Spatial intelligence | Observable geometry, goal and local pose → feasible waypoint with expiry | No reachable route → signal replan and retain a bounded safe fallback | Obstacle and hidden-world tests. Target a fresh decision within 125 ms in the 8 Hz profile. |
| 10 · Tactical intelligence | Known stage, permitted messages and resources → dated goal, broad route and role proposal | Contradictory or stale goal → invalidate and request a scripted default | Replay a resource change and verify no hidden input dependence. Decision interval 0.5–1 s. |
| 11 · Temporal memory | Actor-keyed observations, past choices and episode boundaries → per-agent embedding or hidden state | Changed life, schema or actor → discard incompatible memory and restart | Permute batch actors and reset an episode. No cross-actor effect. Bound history by declared window or fixed hidden width. |
| 12 · Hierarchical controller | Module outputs, deadlines and action schema → validated simultaneous simulated decisions | Deadline miss or incompatible command → bounded idle and diagnostic, then replan | Compare with a flat controller. Measure end-to-end p95 below one mechanical tick including mask construction. |

## Interaction plane

| Component and responsibility | Inputs, dependencies and output interface | Failure and recovery | Acceptance test and resource target |
| --- | --- | --- | --- |
| 13 · Simulation | Original layout, seed, actors and actions → restricted views, transitions and independent replay trace | Invalid spawn or replay divergence → reject scenario or stop at first divergent frame | Compare headless and visual state digests. Benchmark 1/2/4/8/16 environments only within the profile. |
| 14 · Reinforcement | Original simulation transitions, reward profile and policy → update metrics and recoverable policy state | Nonfinite return or failed update → stop at prior validated update and inspect components | Check analytical return and objective-only control. Record transitions/s and rollout bytes at 1,024 steps per environment. |
| 15 · Curriculum | Versioned level definitions, independent scores and previous passes → advancement decision or explicit hold | Incomplete evidence or forgotten skills → retain level or roll back | Two independent panels of 50+ episodes per proposed gate, bounded by the declared evaluation budget. |
| 16 · Self-play | Frozen policies, opponent mix and scenarios → trained candidate, paired match ledger, ratings, promotion evidence | Missing generations or collapse → renormalize eligible mix with record or stop promotion | Replay rating order and a cycle. Enforce checkpoint quota and initially one active evaluation match per worker. |
| 17 · Multi-agent coordination | Local histories, team masks and permitted messages → joint action batch and credit ledger | Stale memory, ordering dependence or critic leakage → fail isolation and revert to smaller team | Shuffle actor order, remove critic and mutate hidden state. Profile 2v2 before any 5v5 increase. |

## Application plane

| Component and responsibility | Inputs, dependencies and output interface | Failure and recovery | Acceptance test and resource target |
| --- | --- | --- | --- |
| 18 · Model management | Architecture, normalized inputs, run state and storage → immutable versions, verified checkpoint pointers | Interrupted publication or corruption → restore previous compatible version | Kill between file and catalog operations. Reserve both old and staged bytes and time a restore. |
| 19 · Experiment management | Question, manifest, commit, locks, seed and hardware → run, attempts and comparable metrics | Mismatched treatment or fork → create linked run and expose differences | Rebuild a manifest and detect changed units. Batch telemetry, flush important transitions synchronously. |
| 20 · Evaluation | Frozen outputs, independent truth reader and score definitions → paired scores, slices and uncertainty | Inconsistent support or leaked split → reject comparison and reseal data | Known 3–4–5 error, matched IDs and no truth in inference. Stream aggregate sufficient statistics, spill exact quantiles if needed. |
| 21 · Hardware monitoring | Read-only OS and vendor probes → timestamped values with units, validity and warnings | Unsupported sensor or stale sample → explicit absence and conservative admission | Inject missing adapter and stale sensor. Begin near one sample/s. Compare host overhead with probes disabled. |
| 22 · Storage management | Root aliases, accounting, artifact references and rights → reservation, inventory and cleanup preview | Missing volume or inadequate headroom → deny growth and preserve originals | Concurrent writes cannot overbook. Preserve the 75 GB planning reserve and 50 GB protective floor. |
| 23 · Backend API | Authenticated typed operations, coordinator and catalog → receipts, snapshots, redacted events and errors | Stale revision, lost connection or dead worker → resync or reconcile before resume | Two clients, duplicate requests and disconnect. Target p95 under 250 ms for small local status reads under measured load. |
| 24 · Frontend command center | Versioned API data and capabilities → inspectable views, accessible user commands and meaningful empty states | Stale stream or rejected input → retain context, disable unsafe actions and offer explicit retry | Keyboard walkthrough at both laptop sizes. Target p95 under 100 ms for local selection feedback under a bounded visible series. |
| 25 · Documentation and reporting | Reviewed ledger, Git metadata, metrics and rights → sanitized tracker projection, reports and journal | Stale or private material → flag unavailable or reject export | Inject a private canary and stale state. No secret or raw path in public output. Generate the tracker from curated files without repository-wide data scans. |

## Integration invariants

1. The browser never controls a worker by PID. Ordinary jobs survive disconnection. Loss of recording supervision stops capture. File access is via local handles and catalog checks.
2. The inference process receives only approved columns. The scorer can join a committed prediction to truth. Spectator drawing is available only in an explicitly labelled context.
3. Every expensive job reserves disk and compute first. A single coordinator arbitrates accelerator access. Missing readings do not constitute positive evidence of headroom.
4. A model reference is usable only after the storage, catalog and compatibility checks agree. A failed publication leaves the previous version usable.
5. Time moves in simulation steps and recorded timestamps. Rendering, playback speed and network delays do not alter training dynamics or label times.
