# Changelog

This log records changes to the repository. Proposed milestones live in the [roadmap](ROADMAP.md). Releases will follow [Semantic Versioning](https://semver.org/) when a tested, authorized version exists.

## v1.0.0 · 2027-01-01

First integrated source release. The Git tag identifies the source tree. The internal Python and npm development versions remain pinned for compatibility with local evidence. No installable package is published.

- Replicated CPU inference on five separate real Mirage recordings. Faster prediction calls missed the full forecasting time target. The original predictor remains active.
- Verified exact CPU checkpoint recovery in another process using the original approved training partition. Added [support, limitations and rollback instructions](docs/development/readiness.md).
- No new database migration. Preserve private workspace data and pair the matching client and server after upgrading.

- The console now continues checking authorized recordings after startup. Transfer retries pending checks and keeps the simulator result available separately.

### Phase 14 qualification

- Added all five matches to [Transfer](docs/tutorials/transfer.md#independent-recordings) with per-match scores, sampling controls and an equal-match average.
- Revised local movement and visible objective targeting in scripted 5v5. Both fresh [level 12 panels](docs/experiments/qualification.md#objective-priority) passed. The dashboard reads simulator decisions separately.

### Independent Mirage evaluation

- Raised the single DEM limit to 1.5 GiB while keeping package limits. Added exact selection of a reviewed RAR member.
- Evaluated frozen movement predictors on [five separate recordings](docs/experiments/independent.md) with matched sampling rates. The local audit excludes opened recordings from future counts. The console still shows the pilot.

### Team qualification

- Added a [recorded 2v2 formation check and a separate offline qualification runner](docs/experiments/qualification.md). Retained individual skills and paired 2v2 trials passed for the script. The larger 5v5 replication and historical script panels passed after earlier role failures. One of two unseen layout panels failed the transfer limit. The later objective revision is reported separately.

### Long-term research

- Added a [real-data CPU comparison](docs/experiments/inference.md) with frozen checkpoints, batch and latency controls and paired trace validation. Added a [public source inventory](docs/development/readiness.md). No release or model promotion.

### Offline evaluation

- Added [Transfer](docs/tutorials/transfer.md) for private, paired sampling-rate checks on a real HLTV replay. The console shows support, round-level uncertainty, 2v2 results and the independent evaluation blocker.

### Teams

- Made [recorded HLTV demos](docs/experiments/recorded-teams.md) the default Teams view. Added private movement fitting, a 2v2-only comparison, replay controls and receipt checks. Preserved Crosswind under Simulation archive.

- Added simultaneous 2v2 relay actions, per-life controllers and [paired evidence](docs/experiments/crosswind.md) across nine fixed lineups.
- Added **Interaction → Teams** with verified side swaps, frame controls and the smaller-team gate. No 5v5 run or promotion.
- Extended keyboard coverage to check Teams before navigation and follow visible resource warning links in tab order.

### Computer vision

- Added [Beacon Lane](docs/tutorials/vision.md) in Datasets with voluntary labels, local review and withdrawal.
- Compared three encoders at four sizes and corrected the half-rate control. [Results](docs/experiments/beacon.md) cover generated frames only.
- Added a separate local training check for a manually reviewed silent replay file. Verified the private reconstruction path without retaining model weights.

### Self-play

- Moved Interaction directly below Workspace so Self-play is visible when opening the menu on shorter screens.

- Added a three-generation local CPU league, immutable training checkpoints, paired tournament receipts, retention gates and transactional rollback.
- Added [interactive replay](docs/tutorials/arena.md), comparison tables and a [generation report](docs/experiments/meridian.md).

### Reinforcement learning

- Added event-level reward accounting, CPU PPO with update-boundary restore, simulator cloning and a [paired comparison](docs/experiments/relay-policy.md).
- Added eight curriculum gates, retention checks and local **Simulation → Policy study** review. The evaluated candidate remains below level 1.

### Original simulation

- Added two original relay courses, swept movement, partial observations, timed capture, a scripted sentry and four runner controllers.
- Added [playback and trace verification](docs/tutorials/simulation.md), headless runs and a [worker benchmark](docs/benchmarks/relay.md).

### Behavior study

- Verify native speed labels and compare independent, shared and speed-conditioned estimates on matching development groups. Inspect [paired results](docs/experiments/behavior.md#private-review) in the local Experiments view.

### Learning

- [Operate local CPU training](docs/tutorials/training.md) with reviewed settings, durable commands, checkpoint recovery and validation.
- Compare runs, inspect actual layers, verify and roll back local versions, and reveal errors only after committing forecasts. The frozen comparison stays separate.

### Fixed

- Pilot and Maps explain [how to restart an outdated console](docs/troubleshooting/README.md) when the service lacks pilot routes.

### Added

- [Movement forecasting](docs/tutorials/forecasting.md) with three controls, two networks, explicit checkpoint recovery and private endpoint review. Optional local Mirage artwork supports recorded playback.
- [Private Mirage pilot](docs/tutorials/private-pilot.md) with reader checks, immutable Parquet groups, causal motion windows, separate endpoint labels and permission-aware review in Datasets and Maps.
- [Offline replay preparation](docs/tutorials/local-replays.md) for local DEM, classic ZIP and a restricted Windows RAR5 profile. Existing copies survive retries.

- Deterministic [match partitions](specs/08-dataset-engineering.md) with holdout retirement and an optional [single-package downloader](docs/tutorials/download-hltv.md). No automatic results collection or archive extraction.

- [Maps](docs/tutorials/calibration.md) with generated playback, height filters, path breaks and dwell comparisons. Added [isolated parser checks](docs/research/parser-audit.md), clock and event comparisons and analysis permission tests.

- [Datasets workspace](docs/tutorials/demo-intake.md) for private permission reviews, preview, cancellation, retry and a searchable demo registry. The job monitor counts active imports separately from diagnostics. [One private Mirage fixture](docs/devlogs/005-demo-intake.md) passed repeat import and restart checks.

- [Local demo intake](docs/tutorials/demo-intake.md) for one or more inbox files, folders and bounded ZIP members. The [authenticated endpoints](docs/api/local-v1.md#review-and-import) preview space, persist per-item recovery and retain separate origins for identical bytes.

- [Intake permission reviews](docs/tutorials/source-review.md) with a separate record per origin and purpose, expiry, withdrawal and safe restoration of older catalog backups.

- [Phase 2 measurements](docs/benchmarks/phase-2.md) and a reproducible latency chart covering 900 keyboard actions, 300 snapshot reads and 1,487 ordered events. The slowest keyboard p95 was 38.7 ms. [Recovery journal](docs/devlogs/004-command-center.md).

- A keyboard-accessible [hardware timeline](docs/tutorials/command-center.md#inspect-the-same-moment-across-counters), read-only storage estimates and project status from reviewed fields. The local scheduler [pauses at a saved block](docs/tutorials/job-recovery.md#when-dispatch-is-on-hold) under pressure.
- A [local command center](docs/tutorials/command-center.md) with one-time pairing, job controls, confirmed progress, keyboard navigation, preference review and a locked Windows build.
- [Local API v1](docs/api/local-v1.md) with one-use browser pairing, typed commands, durable event replay and real loopback tests.

- A [durable synthetic CPU job and recovery drill](docs/tutorials/job-recovery.md) with exclusive claims, pause, resume, verified output, ordered events and isolated backup checks.

- [Measured CPU and GPU throughput](docs/benchmarks/phase-1.md), a ten-minute stability record and a reproducible SVG chart derived from paired sweeps.
- A [bounded synthetic workload](docs/benchmarks/environment-protocol.md), explicit pressure checks, private telemetry and repeat comparison for Phase 1.
- Separate PyTorch CPU and CUDA environments, exact wheel and index checks, and a verified [arithmetic and autograd comparison](docs/benchmarks/qualification.md).
- A locked CPython 3.12.16 environment, offline CPU diagnostic CLI and clean-install checks with deliberate manifest drift.
- A [read-only Windows host report](docs/benchmarks/host-inventory.md) with device selection, optional sensor handling and inventory tests.
- The first [resource profile](docs/tutorials/local-setup.md) checks current capacity, quotas and outstanding work. Reservations survive interruption.
- A preserved project brief, persistent ledger and agent workflow.
- A specification index, implementation tasks, dependency diagrams and a proposed release sequence.
- Feasibility research, architecture decisions, initial risk register and local resource budget.
- Proposed command center, API, relational catalog, recovery rules and educational walkthrough.
- A movement pilot protocol, benchmark procedure, experiment template and development journal.
- Contribution and security guidance, GitHub templates, local documentation checks and a [verified documentation workflow](https://github.com/sujal-suhaas/synapse/actions/runs/52454711868).

### Changed

- Completed the authorized Phase 1 environment work on a separate branch. The [local setup guide](docs/tutorials/local-setup.md) covers inventory, offline checks and diagnostic runs.
- Published the reviewed foundation on GitHub with private vulnerability reporting enabled and no software license or release tag.
- The proposed professional-data path requires documented permission for each use. Development can use synthetic fixtures while access is unresolved.

### Improved

- The storage scan reuses file metadata while rejecting unapproved links. [Paired timings](docs/benchmarks/host-inventory.md#storage-scan-follow-up) include an independent byte-count check.
- The comparison separates inspected groups from untouched evaluation material. The nominal half-second interval now has an explicit clock requirement.

### Fixed

- [Restore checks](docs/tutorials/job-recovery.md) migrate a verified legacy copy without creating a redundant nested Windows backup. The live catalog and original backup survive a failed rehearsal.

- The comparison rejects inconsistent completion stages, worker settings, total steps and block order before summarizing private results.
- The lock regression test now changes a direct dependency so the clean environment and the manifest require different packages.
- The host report checks 64-bit dedicated memory against vendor readings. The target adapter's legacy counter understated capacity.
- The documentation validator now resolves code links without inspecting private configuration.
- The design now distinguishes observation availability from future-label validity and measures a self-play challenger from its own perspective.

### Deprecated

Nothing in this foundation.

### Removed

Nothing in this foundation.

### Known limitations

Demo intake verifies the file envelope and checksum. The developer test input has no grant for analysis, training or disclosure. Optional RAR and direct-link adapters are deferred.

The hardware results cover a synthetic FP32 workload on one laptop. CPU temperature was unavailable. There is no licensed professional cohort, trained model, runtime release or distribution license.
