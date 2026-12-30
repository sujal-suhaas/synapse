# Command center design

**Design and delivery · P0-M02-T003 through P3-M02-T001.** The [operating guide](../tutorials/command-center.md) covers Overview, Jobs, Datasets, Hardware, Storage, Project and Settings. [Local API v1](../api/local-v1.md) lists the implemented operations. The remaining workspaces and research wireframes describe later phases.

A learner should be able to point at a failed forecast, see exactly what the model received and compare it with a simple rule. An operator should be able to close the browser during training, return later and verify which update was saved. Those two workflows determine the screen hierarchy.

[Workspace scope](../../specs/20-command-center.md) · [Visual tokens](../../specs/21-frontend-design.md) · [API contracts](../api/contracts.md) · [Relational catalog](data-model.md) · [Delivery plan](../../IMPLEMENTATION_PLAN.md)

**Find a workflow** · [Import a demo](#dataset-manager) · [Start a run](#training-center) · [Resume a job](#job-controls) · [Inspect a layer](#neural-network-inspector) · [Reveal a forecast](#prediction-explorer) · [Watch an episode](#simulation-lab) · [Review storage](#storage-manager) · [Verify the interface](#acceptance-checks-for-implementation)

## Navigation and ownership

The sidebar groups fifteen destinations by the question the user is asking. Keep the current group expanded, indicate the current page with text and a shape, and make every workspace reachable from its own URL. Present only delivered capabilities in active navigation. Project development tracker lists future work. A deep link to an unavailable page explains the missing capability and offers a working destination.

The paths in the second column are browser routes. The final column lists the proposed service resources relative to `/api/v1`. All pages share `/snapshot` and `/events`. Availability is a server decision. A browser route alone grants no access.

| Group | Workspace and route | First use | Service resources |
| --- | --- | --- | --- |
| Home | Overview `/` | P2 | `/system`, `/jobs`, `/jobs/{id}`, `/logs`, `/project` |
| Evidence | Dataset manager `/datasets` | P3 | `/sources`, `/imports/preview`, `/imports`, `/demos`, `/datasets`, `/dataset-versions/{id}`, later `/recordings` |
| Evidence | Professional player explorer `/players` | P4 | `/players`, `/matches` |
| Evidence | Map intelligence `/maps` | P4 | `/maps/calibration` (generated), later `/maps/{id}/calibration`, `/maps/{id}/layers`, `/matches/{id}/replay` |
| Learning | Training center `/training` | P7 | `/training/validate`, `/runs`, `/runs/{id}/metrics`, `/jobs/{id}/commands` |
| Learning | Neural network inspector `/inspector` | P7 | `/models/validate`, `/model-versions/{id}/layers`, `/runs/{id}/inspection` |
| Learning | Prediction explorer `/predictions` | P6 report, P7 interactive | `/observations`, `/observations/{anchor_id}`, `/predictions`, `/predictions/{id}/reveal` |
| Learning | Experiment history `/experiments` | P7 | `/experiments`, `/experiments/compare`, `/runs/{id}`, `/evaluations/{id}`, `/exports/preview`, `/exports` |
| Learning | Model registry `/models` | P7 | `/models`, `/model-versions/{id}`, `/model-versions/{id}/commands`, `/checkpoints/{id}`, `/evaluations` |
| Interaction | Simulation lab `/simulation` | P9 | `/simulations`, `/simulations/{id}/commands`, `/simulations/{id}/replay`, later `/curriculum` |
| Interaction | Self-play arena `/arena` | P11 | `/selfplay/generations`, `/selfplay/generations/{id}`, `/selfplay/tournaments`, `/selfplay/matches`, `/selfplay/standings`, `/simulations/{id}/replay` |
| Operations | Hardware monitor `/hardware` | P2 | `/hardware`, `/runs/{id}/metrics` |
| Operations | Storage manager `/storage` | P2 inventory | `/storage`, `/storage/cleanup-preview`, `/storage/cleanup` |
| Operations | Project development tracker `/project` | P2 | `/project` |
| Operations | Settings `/settings` | P2 | `/settings`, `/sources`, `/system` |

A selection can carry opaque IDs for the dataset version, split, run, model version, checkpoint and anchor. Resolve them server-side at every navigation. Clear dependent selections when their parent changes. Preserve list filters and focus on Back. Keep personal aliases, source locations, grants, query tokens and feature values out of URLs and logs. A copied link opens an authorized view with a fresh snapshot.

## Workspace anatomy

The same hierarchy serves three distinct jobs. Lists prioritize searchable evidence, inspection prioritizes one plot and its data, and operations prioritize the active job and next safe control.

```text
Local session
├─ Skip link and grouped navigation
├─ Status bar
│  ├─ Active workspace and current selection
│  ├─ Connection, freshness and resource warning
│  └─ Active jobs, recording indicator and educational mode
├─ Main workspace
│  ├─ Page title, scope, filters and primary action
│  ├─ Issue summary or missing prerequisite
│  ├─ Evidence table, configuration form or interactive plot
│  ├─ Detail view with provenance, units and explanation
│  └─ Timeline or paginated results with accessible text
└─ Shared job drawer, confirmation dialog and status announcements
```

A component owns its local selection, expansion and unsaved edits. The session owns resource revisions, event cursor and command receipts. A worker owns its progress. Only an acknowledged server event or refreshed snapshot changes the displayed job state. The shared job drawer can open from every workspace and lists queue position when available, last heartbeat, current step, checkpoint, warnings and permitted actions.

### Layout studies

At **1920×1080**, use a 232 px navigation column, a 48 px status bar and a resizable 360 px detail rail. Align the history, forecast boundary and feature rows on one time axis. Keep the selection and units visible when the user scrolls through layer explanations.

```text
┌──────────────┬───────────────────────────────────────────────────────────┐
│ SYNAPSE      │ Prediction explorer         Jobs    Connection    Learn   │
│              ├───────────────────────────────────────────────────────────┤
│ Home         │ Player / Match / Round / Time         Split    Version    │
│ Evidence     ├──────────────────────────────────────┬────────────────────┤
│ Learning     │                                      │ Selected instant   │
│  Inspector   │    XY view of observed movement      │ Features and masks │
│  Predictions │    Current point and forecast tips   │ Output ΔX and ΔY   │
│  Experiments │    World axes and labelled legend    │ Why this metric?   │
│ Interaction  ├──────────────────────────────────────┤                    │
│ Operations   │ Earlier samples       │ t   +0.5 s   │ Forecast table     │
│              │ Step   Play   Speed   │     Hidden   │                    │
│              ├──────────────────────────────────────┴────────────────────┤
│              │ Select forecasts       Commit forecasts   Reveal endpoint │
└──────────────┴───────────────────────────────────────────────────────────┘
```

At **1366×768**, reserve 192 px for navigation and 44 px for status. Put details in a labelled drawer. On the training view, keep the job identity and pause control above the fold while the operator examines a memory warning. The timeline and controls occupy their own rows. Long configuration fields scroll inside the workspace with sufficient bottom space for the action row.

```text
┌─────────────┬───────────────────────────────────────────────────────┐
│ SYNAPSE     │ Training center       Job state     Freshness   Learn │
│             ├───────────────────────────────────────────────────────┤
│ Home        │ Run / Dataset / Checkpoint        Details       Pause │
│ Evidence    │ Active warning or next action                         │
│ Learning    ├───────────────────────────────────────────────────────┤
│  Training   │ Training and validation curves indexed by step        │
│  Inspector  │ Accessible table and latest measurements              │
│ Interaction ├───────────────────────────────────────────────────────┤
│ Operations  │ Epoch     Samples/s     VRAM     Active time          │
│             │ Save checkpoint                 Stop gracefully       │
└─────────────┴───────────────────────────────────────────────────────┘
```

A fixed grid of equal cards would separate the time cursor from the feature being inspected and squeeze the plot on a laptop. The wide view therefore pairs one main figure with its evidence, while the compact view keeps the figure and foreground action visible. At narrow widths or high zoom, switch to a labelled menu, stack the detail section after the figure and wrap action rows in reading order. Confine horizontal scrolling to labelled data tables. A sticky row must never obscure keyboard focus.

### Visual rules

Apply [the charcoal palette and type scale](../../specs/21-frontend-design.md). Use the system sans face for instructions and tabular monospace digits for values. Left-align names, right-align numbers and keep units in column headings. Use the same cyan selection on the view, table and cursor. Reserve green for checked health, amber for warnings and red for failures. Pair every status with a word and icon.

For the solid colors on the raised surface `#191F24`, relative luminance gives contrast ratios of **15.03:1** for primary text, **8.55:1** for secondary text and **10.02:1** for cyan. The `#718692` edge gives **4.38:1** there. Use that edge only for controls and graphical boundaries. Use dark text on solid cyan buttons. Recheck rendered focus, hover, disabled and selected states when the application exists.

All plots include a unit, source version, split or population, time range, aggregation method, sample count and accessible table. A missing series leaves a gap with an explanation. Distinguish measured zero, no observation, filtered out and unavailable. Keep unsmoothed values accessible. Downsampling affects rendering only. Show minima and maxima for crowded time bins so short memory spikes survive. Never join across attempts, missing intervals or model changes.

## Home and evidence

### Overview

Lead with one next action. Prioritize a safety or integrity issue, an interrupted job requiring review, an active job, then the first missing prerequisite. With no experiments, offer diagnostics or an authorized import. Once a run exists, replace the empty prompt with its actual progress. Keep the job list reachable even if the active selection is a completed run.

Use a compact text summary for project version, phase, system health, active model, experiment, epoch, dataset size, unique demo count and eligible sample count. Show the latest evaluation with its split and date, a resource strip for GPU utilization, VRAM, RAM and free disk, and a chronological list of recent activity and redacted errors. Provide shortcuts to import, create an experiment, review a training start, resume, open the simulator and evaluate. Each shortcut follows the same checks as the full workspace.

### Dataset manager

**Sources → Intake queue → Registry** is the [implemented path](../tutorials/demo-intake.md). Preview and confirmed work share the CPU slot with diagnostics. The job monitor separates active items from registered content. Private details require current responses and the exact approval behind each batch or origin. Quality analysis and dataset versions belong to later phases.

1. Choose professional, personal or simulated material. Inspect the source's allowed operations, expiry and evidence reference. A missing grant leads to **Review permission**. A filename or reachable URL cannot establish eligibility.
2. Select files, drop a batch or use an approved folder handle. Offer the keyboard file chooser beside the drop target. Preview supported candidates, rejected members, existing copies, worst-case extra bytes and free space after reservations. No transfer starts until the reviewed preview is confirmed.
3. Show one row per candidate with size, source category, import and parse stages, actual progress, quality and error reason. Search, filter and sort. Retry failed items individually, link duplicates to their existing content and reprocess into a new version. Preserve the first copy and its provenance.
4. Inspect the field audit, missing-value masks, excluded intervals and distributions by player, team, map and round. Compare unique files, independent match groups and valid windows as separate counts. Resolve ambiguous group membership before assigning whole matches to splits.
5. Freeze the version only after [split and leakage checks](../../specs/08-dataset-engineering.md). In the five-match pilot show three training groups, one validation group and one sealed test group as the **required allocation**. Use the actual counts separately. A lone demo supports inspection only. A group inspected for calibration or tuning cannot subsequently serve as a fresh test group. Protect sealed groups from player summaries, map layers, prediction previews and exported details until evaluation release.

At P12, add an optional **Recording** view. Require scoped permission, a named target preview and explicit start. Keep an unmistakable stop control and recording indicator visible. Loss of supervision, focus loss at the target, a replaced source or withdrawn consent stops collection immediately, independent of the browser's ordinary job controls. A stopped capture needs a new explicit start. Follow the [recording boundary](../../specs/15-computer-vision.md).

### Professional player explorer

Select a permitted profile, map, side, scenario and cohort. Offer only eligible matches, rounds and aliases. Compare two players under the same filters. Show movement speed, yaw and pitch distributions, weapon usage, engagement rates, occupancy and scenario outcomes with denominators, excluded time and match counts. Mark inferred roles or events explicitly. When sample support differs, show both counts before interpreting a difference. Empty intersections offer editable filters. A selected row can open its permitted replay at the same round and time.

### Map intelligence

[Generated calibration](../tutorials/calibration.md) is available now. The following replay features require separate validation.

Open with calibrated world coordinates, a scale and a labelled **Spectator replay** mode. Support pan, zoom, fit, floor selection, timed scrubbing, previous or next sample and speed control. Toggle player and team traces, dwell time, deaths, engagements, objective locations, inferred rotations and, when released, forecast endpoints and residuals. Normalize occupancy by valid player-seconds and keep event counts separate. Break the path on gaps or life changes.

Revert to the coordinate grid if background rights or calibration are missing. An unverified projection suppresses the affected overlay. The spectator reader can show privileged evidence only inside this marked view. Opening a prediction starts a new, isolated observation request. Identify any previously inspected example as exploratory.

## Learning

### Training center

**Configure → Validate → Review → Start → Monitor → Recover or evaluate.** The beginner form offers experiment name, a compatible model profile, frozen dataset version, epoch cap and a measured resource profile. Advanced controls reveal sequence length, learning rate, optimizer, loss, batch and accumulation, dropout, weight decay, gradient clipping, precision, random seed, checkpoint interval, early stopping and resource limits. Changing modes preserves values. Mark defaults, modifications and derived effective batch separately.

1. Validate individual fields inline. Cross-check model dimensions, feature order and split, sample horizon, precision support, rights and available resources with `POST /training/validate`. Group errors by field and link each summary item to the control. Keep the draft intact.
2. Show requested versus effective settings, expected RAM and VRAM, peak additional disk space and how estimates were obtained. Mark unmeasured quantities as unknown. Present any bounded recovery policy and potential configuration changes. Require renewed review after a change. Validation alone reserves no resources.
3. On **Start training**, submit one reviewed request to `POST /runs`. A receipt opens the job drawer at its acknowledged state. If admission must wait, show the resource and queue reason. Suppress duplicate starts while the result is unknown.
4. Plot training and validation losses against optimizer step, with full-validation markers and separate endpoint error. Show learning rate, gradient norm, epoch, throughput in samples/s, active and elapsed time, memory and hardware warnings. Omit finish estimates until a stable, measured rate and bounded remaining work exist. Mark resumed attempts and explain changed microbatch or accumulation values.
5. On **Evaluate**, select a verified version and allowed split. Require explicit authorization for the sealed evaluation after choices freeze. **Duplicate experiment** opens editable settings with a diff. **Restart as new experiment** opens a fresh lineage linked to the original. Neither mutates an existing run.

#### Job controls

Use only actions allowed by the current server revision. Local labels such as “Sending request” describe the browser. Display the last confirmed job state alongside them. Commands use `POST /jobs/{id}/commands`. Preserve the [durable transitions](../../specs/22-backend-api.md).

| Confirmed state | Safe actions and visible consequence |
| --- | --- |
| `QUEUED` | Inspect the blocker or cancel to `STOPPED` before dispatch. |
| `PREPARING` | Show verified prerequisites and offer graceful stop when available. |
| `RUNNING` | Request pause on a recoverable worker, save a checkpoint or stop gracefully. A manual save leaves training active. |
| `PAUSING` | Show the current update boundary and last verified checkpoint. Allow stop if permitted. Wait for publication and lease release. |
| `PAUSED` | Show the checkpoint ID and next unconsumed sample or update. Resume through `QUEUED` after validation, or stop. |
| `STOPPING` | Wait for a safe boundary and durable confirmation. Show the last saved point. |
| `INTERRUPTED` | Show recovery candidates and unsaved progress. Offer resume only after the old attempt is fenced and compatibility passes. Allow explicit abandonment. |
| `STOPPED`, `FAILED`, `COMPLETED` | Preserve the outcome. Inspect evidence, evaluate an eligible artifact or start a linked new job where supported. |

**Stop gracefully** shows the exact job, latest safe boundary, possible lost progress and effect on future resumption. **Pause** is the choice for keeping the same resumable job. If a checkpoint cannot be written, show the actual failure, last recoverable point and link to storage. Never suggest shutting down safely until the coordinator confirms `PAUSED`.

### Neural network inspector

Arrange the network as an ordered shape trace, with a keyboard-selectable layer list beside or below it. Read the input channels, units, masks and dimensions from the selected model. For each layer show type, activation, input and output shape, hidden width, parameter count and contribution to the next transformation. Distinguish calculated parameter bytes from observed runtime memory.

The proposed GRU example starts at `[B,32,F]`. Explain how the projection processes one slot, how the recurrent layer updates a shared hidden representation across slots and how the final head gives `[B,2]`. Actual shapes must come from stored metadata. Link the output displacement to the selected forecast when versions agree.

The **Build** tab accepts only supported layer types and typed settings, previews shapes, rejects an incompatible edge and saves a versioned draft. Existing models remain immutable. The **Inspect** tab groups large layers. On demand, show a bounded weight, activation or gradient distribution with source step, sample count, units and sampling method. A disabled measurement reads “No sample recorded” and explains how to enable a future collection. A sensitivity comparison holds the history and weights fixed and shows the change in output after one valid perturbation. It cannot establish cause or intent.

### Prediction explorer

Use the [paper exercise](../tutorials/first-prediction.md) to check the interaction before a model exists.

1. Select an authorized player, match, round, timestamp, split and compatible model versions. Resolve choices with paged `GET /observations` against a development or teaching cohort. List past-valid anchors regardless of future label availability. Display model version, feature schema, sample grid and horizon. A sealed cohort remains inaccessible through all routes until released.
2. Fetch `GET /observations/{anchor_id}`. Mark the current position, draw the 32 observed slots and align the feature table to the cursor. Playback and stepping stop at the prediction boundary. The observation payload must exclude future coordinates, outcomes, spectator context and target validity cues.
3. Choose all candidate models and mathematical controls. **Commit forecasts** sends `POST /predictions`. Wait for persisted outputs. Show the returned displacement and endpoint for each method. Use a solid observed trail, a dashed baseline ending in a square and a cyan triangle for the selected model. Keep a table in sync. Forecast tips are endpoints, never an invented path.
4. **Reveal endpoint** requests `POST /predictions/{id}/reveal` for that committed comparison. Draw a hollow truth marker, observed continuation where available and a residual segment from each guess to truth. Show signed coordinate differences and Euclidean distance in world units. Retain the committed predictions even if a label is missing. A missing label has no score.
5. Zoom, scrub and step through the comparison. Explain the observed mismatch without attributing intent. Changing the anchor or model set clears the active reveal and invalidates in-flight responses. A previously revealed example remains exploratory. A new view cannot restore confirmatory status.

Use separate data stores for permitted spectator evidence and prediction observations. Never preload future values in chart bounds, tooltips, text alternatives, hidden markup or client caches for the preview. The [evaluation contract](../../specs/29-evaluation-metrics.md) governs aggregate comparisons.

### Experiment history

Search by experiment, status, dataset, model, seed or commit. Select runs for a side-by-side configuration diff, including hyperparameters, model architecture, dataset and feature versions, seed, hardware, dependencies, Git commit, active duration, peak memory and evaluation support. Align curves only for compatible units, horizons and cohorts. Label incompatible comparisons separately with reasons. Keep failed attempts inspectable. Duplicate a draft with highlighted edits or preview a redacted local report before export.

### Model registry

Start with family → version → checkpoints. Show creation time, architecture, parameter count, bytes, dataset, duration, validation and released test results, compatible environments and digest status. Distinguish latest recoverable, best validation and promoted versions. **Load** checks compatibility before selecting a version. **Evaluate** and **Compare** retain lineage. **Export** previews contents and rights. **Archive** and **Restore** verify references. **Promote** and **Roll back** preview the old and new pointer and record the reason. Confirm destructive actions explicitly and block protected versions. Missing or damaged bytes lead to a verified alternative or recovery instructions.

## Interaction

### Simulation lab

Choose an original scenario, seed, policy version and render mode. Show the selected agent's observations, goal, position, timer, action and reward contributions. A separately labelled spectator view can display full state without changing the actor input. Keep **Play**, **Pause playback**, **Single step**, **Reset episode** and playback speed scoped to the selected episode. Playback controls cannot pause a training job. Confirm a reset that discards unsaved episode progress. In headless mode show statistics and the option to review a recorded episode.

Display each [curriculum gate](../../specs/13-curriculum-learning.md) with eligible counts, panel scores, threshold, prior skill retention and reason for blocking. A manual override records a reason and leaves a failed result visible. Reward changes create a new experiment. Freeze the first divergent replay frame and show the expected version and recovery action.

### Self-play arena

Start a bounded generation with `POST /selfplay/generations` after reviewing the parent, training pool, independent evaluation panel, seed and interaction budget. Track the job and candidate digest through `GET /selfplay/generations/{id}`. The generation is eligible for tournament review only once the candidate is frozen and the opponent versions are verified unchanged.

Select a generation pair, current or historical series and side. Show frozen policy versions, opponent mix, paired trials, wins/draws/losses, win rate with support, rating movement, head-to-head matrix, strategy diversity and promotion history. Selecting a matrix cell opens its matches and paired replays. Separate incomplete pairs and incompatible environments. Display uncertain evidence before promotion and link to the registry for a reviewed rollback. No opponents means an explicit pool setup step. Watching a recording creates no training job.

## Operations

### Hardware monitor

Align current and historical CPU and GPU load, temperatures, RAM, dedicated VRAM, power, disk activity, free capacity, training throughput and inference latency by measured time. Separate allocated, reserved and device-wide memory. A missing sensor displays its reason and last valid timestamp. Link each warning to the affected job, threshold and safe action. Threshold changes affect admission or alerts only. Never expose power or thermal overrides.

### Storage manager

For each approved volume show actual free bytes, outstanding reservations, peak projected use and protected reserve. Break down demos, datasets, personal recordings, embeddings, checkpoints, simulation traces, dependencies, logs and staging files. Show duplicate references separately from reclaimable physical bytes. Link capacity forecasts to measured sample counts and the [budget](../../specs/27-storage-management.md).

**Preview cleanup** lists eligible items, dependencies, recovery source, protected items and estimated gain. A confirmation names the selected objects and volume. Invalidate the preview on revision change or new use. Show per-item outcomes. Review retention rules and archive restoration separately. Original data and referenced checkpoints cannot be removed by routine cleanup.

### Project development tracker

Show the current phase and source revision, roadmap, completed milestones, pending or blocked tasks, known issues and upcoming capabilities. Link recent sanitized commits, decisions and public journal entries to the relevant task. Parse only approved fields. Render descriptions as inert text. If repository metadata is missing or out of date, name the source and show the last verified revision. A planned capability cannot appear as running software.

### Settings

Group source and storage handles, quotas, device preferences, training defaults, checkpoint intervals, logging, notifications, accessibility, educational mode and advanced experiments. Display safe aliases for local roots. Show field-level validation and a before/after summary. State which changes apply immediately, to future runs or after restart. Apply with `PATCH /settings` and the expected revision. On conflict show the newer server value and keep unsaved edits available for a deliberate merge.

## Shared behavior and recovery

### Synchronization

- Read `GET /snapshot` once for a consistent projection and `event_cursor`. Subscribe to the authenticated `/events` WebSocket after that cursor. Apply durable changes by cursor and resource revision. Ignore duplicates. When `previous_cursor` differs from the last applied cursor, suspend conflicting actions and recover from history or get a fresh snapshot on expiry. Check each job's `allowed_actions` before restoring controls.
- Give each mutation an `Idempotency-Key` and each change to an existing object its last control ETag in `If-Match`. A transport retry keeps the original key, revision and payload. After an uncertain response, reconcile the receipt and job history before offering another start. A receipt cannot advance the event cursor. A deliberate edit needs a new validation and key.
- Expect a worker heartbeat every five seconds. At 15 seconds without evidence, mark progress stale and show when it was last confirmed. Only the coordinator can declare an interruption or release a reservation. A lost browser connection changes the display immediately. It never implies the worker stopped.
- Process durable events promptly. Coalesce sensor redraws to at most once per second in the first profile, with faster bounded playback for a selected timeline. Pause offscreen chart rendering. Keep historical pages bounded and fetch older ranges on demand. Expose data age even on a healthy connection.

| Condition | Operator experience |
| --- | --- |
| Initial load | Render the shell, name the resource being fetched and reserve plot space. No placeholder measurements. |
| First use | Explain the missing prerequisite and offer one safe action. A known empty collection can display a count of zero. |
| Filter with no matches | Preserve the query and offer **Clear filters**. |
| Unavailable or denied | Distinguish unsupported capability, missing rights and permission withdrawal. Remove revoked content and link to local review. |
| Invalid request | Preserve the draft and focus the error summary. Link to the affected field with the allowed constraint. |
| Disconnected or stale | Label the last verified snapshot and disable unsafe changes. Offer reconnect. Reconcile before restoring actions. |
| Job failure | Show a redacted cause, safe recovery point, request reference, affected resource and next step. Preserve unrelated jobs. |
| Insufficient storage or memory | Show the limiting resource and projected shortfall if known. Offer a revised draft or storage review. Never silently change the run. |

### Keyboard and learning

Start with a skip link. Use semantic landmarks and a single page heading. Tab follows source order. Inside a focused timeline, Left and Right move one sample, Home and End select the permitted ends and Space toggles playback. Every gesture has visible controls, including zoom, pan, file selection and panel sizing. Escape closes the active overlay and returns focus to its trigger. A confirmation traps focus only while modal and defaults to the non-destructive choice. Status changes use brief announcements. Repetitive telemetry remains silent. Honor reduced motion and avoid auto-playing replays.

Educational mode opens a contextual explanation without changing the selection. Each metric definition gives its formula, units, denominator, purpose, better direction if meaningful, abnormal patterns and one follow-up check. The explanation distinguishes a measured change from a possible explanation.

| Where | Proposed explanation |
| --- | --- |
| Inspector | A neural network transforms features through connected layers. In a dense layer, a neuron multiplies inputs by learned weights and adds a bias. An activation function can bend that straight-line relationship. Select a layer to follow its input and output shapes. |
| Training | Loss measures the training mistake. Backpropagation finds how changing each weight affects that loss. Gradient descent uses this direction to update weights. The learning rate scales the update. Batch size counts examples processed together. An epoch is one pass through the training set. |
| History | Validation checks examples held out from fitting. A shrinking training loss alongside rising validation loss can suggest overfitting. Poor results on both sets can suggest underfitting. Check the split, coverage and simple baseline before changing the model. |
| Prediction | Endpoint error measures the distance from a guess to the actual position in world units. Smaller is closer. Compare with velocity on the same samples. If errors spike near turns, inspect a few trajectories and verify the alignment. |
| Simulation | In reinforcement learning, a policy chooses actions and a reward scores events. A value estimate predicts future return. Exploration tries alternatives while exploitation uses what currently works. If return rises but objectives stall, inspect the reward breakdown. |
| Arena | Self-play trains against other versions of a policy. Better results against a recent opponent can hide a loss of earlier skills, called catastrophic forgetting. Repeat the old evaluation with the same rules and frozen opponents. |

## Acceptance checks for implementation

Apply each test to the delivered scope. P2 uses synthetic motion checks, a saved block cursor, read-only storage inventory and a sensor timeline. File selection, neural checkpoints, forecast reveal, simulation and cleanup need later implementation. Use synthetic fixtures in public CI and reserve the laptop, scoped recordings and authorized matches for private checks. Record the actual environment and evidence for each pass.

| Test | Exercise | Required observation |
| --- | --- | --- |
| UI-01 · First run | Start with no data and an unavailable power sensor. Navigate to a planned page by URL. | A next step is offered. No fake curve or zero-watt reading appears. The unavailable route has a recovery link. |
| UI-02 · Keyboard | At 1920×1080 and 1366×768, then 200% zoom, select a file, scrub, inspect a layer and cancel a dialog using only the keyboard. | Focus remains visible, controls remain reachable and closing the dialog restores focus. The table exposes each plotted value. |
| UI-03 · Permissions | Import duplicate content under two grants, withdraw one and try direct player, map, observation and reveal URLs for a sealed group. | No duplicate training rows. No scope escalation or held-out detail appears, including in caches or exports. |
| UI-04 · One start | Double-click Start, lose the response, reconnect and resubmit the same command. Send a different body under that key. | One job and one reservation exist. A changed body is rejected. A stale second tab cannot overwrite settings. |
| UI-05 · Pause and restart | Request pause, close the browser during `PAUSING`, reopen after checkpoint publication, restart the host and resume. Repeat with a damaged newest checkpoint. | Last committed state, verified checkpoint and sample cursor agree. Corruption blocks unsafe resume and preserves the prior copy. |
| UI-06 · Event loss | Drop heartbeats and an event, replay a duplicate, expire the cursor and restore the connection. | A stale warning appears at the configured boundary. One refreshed projection matches the authoritative job and leases. |
| UI-07 · Blind forecast | Inspect payloads, accessibility text and plot bounds. Change hidden future rows, commit guesses, reveal, then change the anchor during an in-flight request. | The anchor choices up to the selected time and the preview are unchanged. Only authorized committed guesses can reveal. Stale responses are ignored. Check the [worked arithmetic](../tutorials/first-prediction.md). |
| UI-08 · Inspector | Compare graph totals with model metadata, disconnect sampling, and try an invalid draft connection. | Shapes and totals agree, missing samples remain unknown and invalid shapes block launch. |
| UI-09 · Simulation | Replay a fixed seed at two speeds, toggle spectator mode and inspect an incomplete opponent pair. | Agent inputs and state digests match. Playback leaves training alone. Incomplete results cannot justify promotion. |
| UI-10 · Cleanup | Preview a cache removal, pin the artifact elsewhere, then confirm the old preview. | Stale cleanup is rejected and a fresh preview explains protection. |
| UI-11 · Responsiveness | Follow the [benchmark protocol](../benchmarks/README.md). At each laptop size, warm up and time five blocks of at least 30 filter, focus and timeline actions with dense histories and a worker active. | Measure input-to-visible-feedback p50 and p95 plus missed updates. Proposed p95 target is under 100 ms for local feedback. Report service latency separately. |

Close each implementation milestone with the [testing strategy](../../specs/28-testing-strategy.md). Preserve failed cases and privacy-safe measurements. A design review alone cannot validate a working console.

For the delivered P2 subset, [browser verification](../../tests/ui/verify_console.py) covers empty states, navigation, keyboard inspection, a lost response, tab closure and reconnect. [Worker tests](../../tests/storage/test_supervisor.py) cover process loss, pause, pressure and restart. [UI-11 on Windows](../benchmarks/phase-2.md) met the local feedback target at both specified sizes. The reflow check uses reduced CSS viewport dimensions. Physical zoom, research workspaces and destructive operations remain unverified.
