# SYNAPSE · Project ledger

**Read this first, then [AGENTS.md](AGENTS.md). Phase 3 is authorized on feat/phase-3. Read the source limits in E.** Check Git, files and test evidence whenever resuming. [Next session](#j-next-session-instructions) · [Plan](IMPLEMENTATION_PLAN.md) · [Specs](specs/README.md) · [Roadmap](ROADMAP.md)

## A. Project identity

SYNAPSE studies tactical FPS behavior through authorized offline demonstrations, supervised learning and later original simulations. The first question is whether 32 observations at 16 Hz can predict horizontal movement 0.5 seconds ahead on an unseen Mirage match better than simple controls. Make the comparison inspectable and reproducible on a laptop.

**2026-12-30 · v0.1.0 console target, unreleased · Phase 3 in development from the [Phase 2 branch](https://github.com/sujal-suhaas/synapse/tree/feat/phase-2).** [GitHub](https://github.com/sujal-suhaas/synapse) is public with licensing undecided. The foundation remains on `main`. The [Phase 1 branch](https://github.com/sujal-suhaas/synapse/tree/feat/phase-1) is preserved.

## B. Environment information

| Source | Current knowledge |
| --- | --- |
| Owner report | Windows 11, AMD Ryzen 5 7000 series, RTX 3050 Laptop with 6 GB dedicated VRAM, 24 GB RAM, roughly 300 GB free with a possible extra 60–150 GB. Steam and CS2 reported installed. |
| Verified for documentation | Windows PowerShell session, Git 2.55.0.windows.5, Python 3.12.10 and Node.js 26.13.1 used for the foundation checks. |
| [P1 inventory](docs/benchmarks/host-inventory.md) | Windows 11 x64 26300.10253, Ryzen 5 7235HS (4 cores, 8 logical), 24 GiB installed RAM, RTX 3050 Laptop 6 GiB, 356.740 GB free on project volume. NVIDIA 617.42 reports CUDA 13.4, nvcc 13.4.92. Existing PyTorch metadata 2.15.0+cpu, no framework execution during inventory. |
| Project runtime | [Locked development profile](docs/tutorials/local-setup.md) uses CPython 3.12.16 x64, SQLite 3.55.0, uv 0.14.0, Ruff 0.17.8, mypy 2.5.0 and pytest 9.2.0. The locked frontend uses Node.js 26.13.1, npm 11.20.0, React 19.3.1, TypeScript 7.1.2 and Vite 8.4.6. Chromium 158.0.8127.18 was exercised with local Playwright 1.65.1. |
| [Qualified profiles](docs/benchmarks/qualification.md) | Separate CPU and CUDA 13.4 PyTorch 2.16.0 wheels, compute capability 8.6, 6,441,926,656 bytes visible to CUDA. Combined managed dependencies 4,116,731,095 bytes at qualification. |
| [Measured workload](docs/benchmarks/phase-1.md) | Seed 17, 32 steps, 16 channels, batch 32, FP32. One GPU trial averaged 7,993.6 sequences/s over 600.025 timed seconds. Peak GPU temperature 72 °C. CPU temperature unavailable. |
| [Console measurements](docs/benchmarks/phase-2.md) | 50 verified quick jobs, 900 keyboard changes and 300 snapshot reads. Slowest keyboard p95 of 38.7 ms on the two headless viewports. Across 737 samples, peak GPU temperature was 64 °C with no vendor warning. |

## C. Current development status

S011 · Codex, sole owner and integrator · `feat/phase-3` from `8550b56`. Owner approved Phase 3, publishing this branch only and finding downloadable demos for private intake. Keep `main` and prior feature branches unchanged. P3-M02-T001 is active in `frontend/src/datasets/`, `src/synapse/monitoring/`, `tests/ui/` and the console guides. Next checkpoint is browser verification with generated inputs, then one approved developer test recording. Keep the manual acquisition record private. No prior edits, interrupted jobs, reservations or other worktrees at start.

The shared Phase 0 checkpoint is the root commit titled **docs: establish the SYNAPSE Phase 0 research foundation**. Resolve its exact ID with `git rev-list --max-parents=0 HEAD`. The brief has SHA-256 `b2d8d2bf0beb64a8ced2bcdd51a2a7a57e734685a57ccb521ddce9b9997fabb8`.

## D. Completed work

All eight Phase 0 tasks closed together on 2026-12-29 in S003 under the root commit above. Session IDs identify the contributors to each deliverable. Results apply only to Phase 0 artifacts.

| Task | Sessions | Files and verification | Remaining limit |
| --- | --- | --- | --- |
| P0-M01-T001 | S001, S003 | [Brief](MASTER_PROMPT.md), ledger and [procedure](AGENTS.md). Attachment digest matched and A–K validated. | Verify against history when resuming. |
| P0-M01-T002 | S001, S002 | [Research](docs/research/README.md). Reviewed primary sources, package metadata, permissions and budget arithmetic. | No binary installation or real-data validation. |
| P0-M02-T001 | S001, S002 | [36 specifications](specs/README.md) and [25 component contracts](docs/architecture/boundaries.md) checked against scope. | Proposed behavior. |
| P0-M02-T002 | S001, S002 | [Plan](IMPLEMENTATION_PLAN.md), [roadmap](ROADMAP.md), [diagrams](docs/diagrams/README.md). Verified 16 phases, 34 milestones, 63 tasks, 96 edges and 17 rendered diagrams across the repository. | Estimates are provisional. |
| P0-M02-T003 | S001, S002 | [15 workspaces](docs/architecture/command-center.md), [API](docs/api/contracts.md), [catalog](docs/architecture/data-model.md). Matched route dependencies and ten job states. Parsed seven synthetic JSON examples. | No server, UI or database executed. |
| P0-M02-T004 | S002 | [Eight decisions](docs/decisions/README.md), [risks](specs/33-risk-assessment.md), [pilot](docs/experiments/movement-protocol.md) and [report form](docs/experiments/TEMPLATE.md) reviewed. | No experiment run. |
| P0-M03-T001 | S002, S003 | [README](README.md), public policies, [journal](docs/devlogs/README.md), [.github workflow](.github/workflows/documentation.yml), forms and Git exclusions. YAML, actionlint and ignore checks passed locally. | No hosted execution or publication. |
| P0-M03-T002 | S002, S003 | [Checker](tools/check_docs.py), [synthetic tests](tools/test_check_docs.py), plan and ledger. Documentation audit and 18 tests passed. Verified staging, root commit and clean checkout. | Recheck external links, rendering and private resource requirements separately. |

### Phase 1

| Task | Evidence | Remaining limit |
| --- | --- | --- |
| P1-M01-T001 | [Inventory](docs/benchmarks/host-inventory.md) and 34 passing assertions. See [S005](docs/development/session-history/phase-0-and-1.md) for the commit. | Snapshot only. No framework qualification. |
| P1-M01-T002 | [Resource setup](docs/tutorials/local-setup.md) and [measured fit](docs/devlogs/001-inventory.md). Ten resource tests passed ten times. | One checkout, project volume only. Interrupted holds need explicit reconciliation. |
| P1-M02-T001 | [Development environment](docs/tutorials/local-setup.md#offline-verification-and-lock-maintenance) and [CLI](src/synapse/core/cli.py). Fresh offline install and deliberate drift recovery passed. | System Python and global packages untouched. Accelerator untested at this step. |
| P1-M02-T002 | [Numerical check](docs/benchmarks/qualification.md) passed with exact analytical and cross-wheel agreement. The absent, CPU-only and hidden GPU cases were refused. | Tiny FP32 control on one GPU. No model claim. |
| P1-M03-T001 | [Two sweeps per device and ten sustained GPU intervals](docs/benchmarks/phase-1.md). Both pressure simulations and trace checks passed. The final minute was 1.80% slower than the first. | Resident synthetic inputs on one laptop. No real OOM or training pipeline. |

### Phase 2

| Task | Evidence | Remaining limit |
| --- | --- | --- |
| P2-M01-T001 | [Windows process, transaction and recovery tests](docs/tutorials/job-recovery.md) passed. | One CPU slot and generated input. Restore rehearsal is isolated. |
| P2-M01-T002 | [Local operations API](docs/api/local-v1.md) and [generated protocol](docs/api/v1.json). Seven socket tests passed. | One trusted local owner. Research operations remain unavailable. |
| P2-M02-T001 | [Locked console](docs/tutorials/command-center.md), 9 frontend tests, keyboard, responsive navigation and browser worker checks. | The live resource and project feeds belong to P2-M02-T002. |
| P2-M02-T002 | [Live readings, storage and project](docs/api/local-v1.md#read-operating-data), [browser recovery](docs/devlogs/004-command-center.md) and [a full timing run](docs/benchmarks/phase-2.md). All six local feedback p95 values were below 100 ms. | One Windows laptop. CPU temperature unavailable. Headless Chromium and reduced viewport reflow. Storage inventory is read only. |

### Phase 3

| Task | Verified outcome | Boundary |
| --- | --- | --- |
| P3-M01-T001 | [Source decisions](docs/tutorials/source-review.md), upgrade from prior catalogs, mixed authorization, revocation and restore tests. | A local reviewer verifies the private grant. No permission follows from a digest. |
| P3-M01-T002 | [Inbox, ZIP and durable imports](docs/tutorials/demo-intake.md) with [real HTTP tests](tests/integration/test_intake.py). | Header candidates only. Interrupted members restart from byte zero. |

## E. Pending work

See the [plan](IMPLEMENTATION_PLAN.md#p3--demo-intake) for the approved scope. The owner requested a private acquisition check using internet sources. Source permissions remain independent of that request. Keep raw files, evidence and source locations out of Git. No training, game interaction, remote intake service or redistribution.

| Task · milestone | Priority · size · status | Dependencies and blockers | Acceptance |
| --- | --- | --- | --- |
| P3-M01-T003 · P3-M01 | Conditional · M · DEFERRED | Separate reader or provider review | RAR and direct-link adapters stay disabled. |
| P3-M02-T001 · P3-M02 | 3 · M · IN_PROGRESS | Import, P2 monitor and a privately reviewed Mirage fixture | Exercise registry, repeat import, compare original bytes. |

## F. Important architectural decisions

Recorded 2026-12-29 and 2026-12-30. The [decision index](docs/decisions/README.md) links status, alternatives, consequences and reversal conditions.

| Decision | Reason and consequence |
| --- | --- |
| [ADR-001](docs/decisions/ADR-001-local-first-architecture.md) · Local coordinator | One spawned worker survives tab closure. A service-side guard holds dispatch and pauses at a saved boundary under pressure. |
| [ADR-002](docs/decisions/ADR-002-pytorch-framework.md) · FP32 diagnostics | Explicit CPU and GPU profiles passed the 15-value operation test. Use batch 32 only for this measured workload. |
| [ADR-003](docs/decisions/ADR-003-parquet-dataset-storage.md) · Parquet candidate | Store rows once instead of duplicating windows. Validate bounded scans across chunk edges. |
| [ADR-004](docs/decisions/ADR-004-gru-initial-model.md) · Small GRU candidate | Compare recurrence with formula, linear and feedforward controls before a larger model. |
| [ADR-005](docs/decisions/ADR-005-react-command-center.md) · Local browser client | A single loopback origin serves the locked client and API. Job events and ephemeral hardware sequences have separate cursors. Recheck the [latency budget](docs/benchmarks/console-protocol.md) when workloads change. |
| [ADR-006](docs/decisions/ADR-006-sqlite-metadata-storage.md) · SQLite catalog | One rollback transaction commits the slot and reservation. Verify small staged outputs separately. |
| [ADR-007](docs/decisions/ADR-007-permissions-and-observations.md) · Purpose and evidence separation | Bind exact review IDs to one selection and purpose. A restored copy needs re-review. Delay truth until forecasts are committed. |
| [ADR-008](docs/decisions/ADR-008-original-simulation.md) · Original world | A controlled simulator enables repeatable actions beyond fixed recordings. Measure domain gaps. No commercial game control. |
| [ADR-009](docs/decisions/ADR-009-local-intake.md) · Private inbox | Bind a short-lived handle and a single-use preview. Publish a verified object through a committed source link. |

## G. Machine learning state

No registered dataset version. Zero imported or processed demos in SYNAPSE. Private intake fixtures are available for engineering checks only. No model training run, checkpoint, epoch or prediction metric exists. The [hardware diagnostic](docs/benchmarks/environment-protocol.md) and [console workload](docs/benchmarks/phase-2.md) use generated inputs only. The synthetic motion error checks the worker and has no real-data interpretation. The [movement protocol](docs/experiments/movement-protocol.md) is a proposal. Resume instructions for future runs are in [checkpoint management](specs/25-model-management.md).

## H. Known issues and technical debt

| ID · severity · status | Reproduce or detect | Workaround and resolution |
| --- | --- | --- |
| K01 · high · BLOCKED for professional data | Check the [source review](docs/research/demos-and-rights.md). No grant for professional training is recorded. | Use synthetic fixtures. Obtain purpose-specific written clearance or a separately authorized source before real intake. |
| K05 · high · verified for named P1 and P2 workloads only | Ten minutes of fixed FP32 work passed with 4,663,914,496 or more GPU bytes free. The CPU console trial met its feedback budget after cooling. CPU temperature remains unavailable. | Recheck changed workloads, real input costs, optimizer state and recovery independently. |
| K14 · medium · initial hosting resolved | The owner confirmed public visibility and no license for now. The private reporting API returned enabled. | Keep future licensing, release, funding and LFS decisions separate. |

## I. Failed approaches

- An early timing tolerance changed the actual interval between endpoints. A straight-line forecast could incur error despite correct velocity. The primary pilot now requires exact endpoints. Revisit only through a separate measured coverage analysis.
- The initial forecast picker lacked a past-only selection route. A spectator lookup could disclose the future. Added a separate observation index and missing-label behavior. Verify with future mutation in P7.
- Several horizontal graphs parsed but rendered too small at a 960 px reading width. Vertical views split by destination phase fixed the issue. Keep visual review separate from syntax checks.
- A temporary diagram dependency install resolved to a parent npm project. The install log identified all additions. They were isolated and the original three package records checked against the unchanged lockfile. Use an explicit temporary prefix for future external review tools.
- Windows PowerShell 5.1 rejected an inline conditional inside a hash literal. Subexpressions resolved it. The validator also rejected the first four links into code because its traversal stopped at the P0 directories. Extended only public trees and added a regression test that private configuration stays outside the walk.
- uv creates a Windows junction for the managed interpreter's minor version. The first reconciliation refused the link. Skip only the verified alias to the exact pinned sibling, count its actual files once and refuse any redirected target. The initial workflow command contained an unquoted colon in a YAML scalar. A block scalar passed local parsing.
- The [first Linux lock check](https://github.com/sujal-suhaas/synapse/actions/runs/52457383087) did not observe the expected stale-lock error from a version-only mutation. The local Windows check had passed. Change an actual base dependency, check failure and restoration separately, and retain the original lock bytes. Verify on both hosts.
- [Retry](https://github.com/sujal-suhaas/synapse/actions/runs/52457654168) rejected the stale manifest with exit 1. An empty uv cache reproduced exits 0, 1, 0 for the valid, changed and restored manifest. A runner can have wheels without the registry metadata needed for a new resolution. Accept only explicit lock update or missing offline resolver metadata failures between two successful checks. See `fix: verify offline lock rejection with a cold index cache`.
- An older drift test waiting on shared cache entries exited with an unrelated error during the accelerator install. Isolation of the test index avoids that contention. The revised [hosted environment check](https://github.com/sujal-suhaas/synapse/actions/runs/52458002043) passed and the fresh offline run also passed with the optional profiles in the lock.
- In S009, `.\.venv\Scripts\python.exe -B -m pytest tests/smoke/test_comparison.py -q` first accepted three deliberately inconsistent reports. Matching timing totals alone missed changes in completion stage, total step count and loader workers. The [reader](src/synapse/monitoring/review.py) now checks those fields, sequential block numbers and the recorded timing policy. Keep these cases when adding a schema.

- S010 · A manifest change left only the editable package out of sync in both tensor environments. Charging a full 11 GB CUDA install in addition to the existing 4.16 GB would exceed the budget. An offline dependency-only check now allows a 128 MiB refresh reservation before an exact sync. Missing dependencies retain the original full estimate. The first in-process test client warned about a deprecated adapter. Removed that dependency and tested the production transport on loopback instead.

- S010 · The first SPA fallback made `POST /api/v1/training` return 405. Restricting it to one segment preserved the 404 contract. In `python -B tests/ui/verify_console.py`, a blocking test pipe stalled a spawned worker in PREPARING on Windows. A nonblocking Python 3.12 pipe check fixed dispatch. An interactive terminal check separately reached RUNNING in 1.83 s and exited normally with `q`. The browser test scopes “Paused” to the job because the filter can also contain that label. A CSS import in Vitest supplied no token values. The palette test now reads the actual source directly.

- S010 · The first narrow hardware chart could overlap time labels when the initial reading arrived before a chart existed. Bind the width observer when the graph becomes available and test label bounds at six widths. A test wait that relied on dynamic evaluation was refused by the browser policy. Keep that policy and wait on observable chart state. On 2026-12-29 at 18:23 UTC the selected GPU reported 89 °C and thermal slowdown before the full benchmark. Preflight refused to launch and left zero holds. After the warning cleared, repeat inventory, rehearsal and full trial passed with no vendor changes. Keep the preflight before every repeat.

- **S011 · Source terms.** Several apparent fixture leads either point back to professional collections or grant rights to metadata alone. Check provenance and actual permitted operations before downloading. Limit the reviewed regression package to private format testing. Reconsider broader use only with independent clearance.

- **S011 · Windows file identities.** A generated ZIP preview returned `source_changed` before reading. Path and descriptor timestamps differed only in legacy `st_ctime_ns`. Use the matching Windows birth time with device, file ID, length and modification time. The original selection and hash-race checks now pass. A schema 1 projection also queried a future slot table. Version-gated reads and the version 1 and 2 migration drills cover this regression.

## J. Next session instructions

1. Read [AGENTS.md](AGENTS.md), the [Phase 2 handoff](IMPLEMENTATION_PLAN.md#p2--command-center-foundation), the [next milestone](IMPLEMENTATION_PLAN.md#p3--demo-intake) and [specification index](specs/README.md). Verify that `6ab9fdb` and the report commit in C are present. Preserve the current local worktree and public default branch.
2. Check for active work and repeat the documentation evidence from the project root. Apply the local RTK prefix where configured.

```powershell
git status --short --branch
git diff
git diff --cached
git log -10 --oneline --decorate
git worktree list
git rev-list --max-parents=0 HEAD
python -B -W error tools/check_docs.py
python -B -W error -m unittest discover -s tools -p "test_*.py"
```

3. Run `powershell -NoProfile -NonInteractive -File tests/host/test-inventory.ps1` and `powershell -NoProfile -NonInteractive -File scripts/inspect-host.ps1 -RequireComplete` locally. Recheck aliases, capacity and free bytes.
4. Follow the [local fit, lock and development tests](docs/tutorials/local-setup.md). Run `.\.venv\Scripts\python.exe -B -m pytest -q` and the [client and browser checks](docs/tutorials/command-center.md#verify-a-build) when verifying functionality. Review both benchmark reports before starting another workload. Keep host selection, pairing material, catalog, previews and traces private.
5. Phase 3 work and a push to `feat/phase-3` only are approved. Read [06](specs/06-data-acquisition.md), [23](specs/23-database-design.md), [30](specs/30-security-and-privacy.md), [33](specs/33-risk-assessment.md), [ADR-007](docs/decisions/ADR-007-permissions-and-observations.md) and the [source review](docs/research/demos-and-rights.md). Review each source before acquiring it. No owner approval for merging or training.
6. Continue P3-M02-T001. Read [20](specs/20-command-center.md), [21](specs/21-frontend-design.md), the [intake guide](docs/tutorials/demo-intake.md) and [contract](docs/api/local-v1.md#review-and-import). Use synthetic cases first. Verify an authorized Mirage fixture once and repeat with checksum comparison. Keep every real identifier, measurement and screenshot private.

## K. Session history

[S001–S009 · Foundation, publication and environment checks](docs/development/session-history/phase-0-and-1.md) cover 2026-12-28 through 2026-12-29. The entries below continue on the Phase 2 branch.

- **S010 · 2026-12-29 · Codex · P2-M01-T001 · feat/phase-2.** `feat: persist and recover bounded local diagnostic jobs`. A clean `6f5bf3f` checkout had no active holds or other worktrees. Baseline 68 tests and offline lock verification passed. Added schema 1, command receipts, recovery, durable events and the spawned CPU worker. `.\.venv\Scripts\python.exe -B -m pytest tests/storage -q` passed twice with 11 cases. The full run passed 79 cases with 15 subtests and strict mypy on 25 files. Windows uses `PipeConnection` for the spawned channel. The initial generic annotation failed strict typing and was replaced with a platform-specific alias. See the [recovery drill](docs/tutorials/job-recovery.md). Next is P2-M01-T002.
- **S010 continued · 2026-12-29 · Codex · P2-M01-T002 · feat/phase-2.** [Hosted environment](https://github.com/sujal-suhaas/synapse/actions/runs/52504870431) and [documentation](https://github.com/sujal-suhaas/synapse/actions/runs/52504870980) passed at `1d9d92e`. `feat: authenticate the loopback service and replay durable events` introduces [local browser sessions and the event feed](docs/api/local-v1.md). `.\.venv\Scripts\python.exe -B -m pytest tests/api tests/core -W error -q` passed 23 cases, including two concurrent HTTP clients. `.\.venv\Scripts\python.exe -B scripts/check_protocol.py` validates the exported schema. All three offline profiles are synchronized. Next is P2-M02-T001.
- **S010 continued · 2026-12-29 · Codex · P2-M02-T001 · feat/phase-2.** At `43a882a` [environment](https://github.com/sujal-suhaas/synapse/actions/runs/52506357385) and [documentation](https://github.com/sujal-suhaas/synapse/actions/runs/52506357327) passed. `feat: build the accessible local command center shell` implements [local operation](docs/tutorials/command-center.md). Ran the setup script with `--install` and again with `--install --offline`. All 102 lock entries passed review, 47 packages installed and both builds produced the same asset names. Lint, typecheck and 9 Vitest tests passed. Vite reports two Lucide client-only directives when bundling this browser-only application. The [browser check](tests/ui/verify_console.py) passed with and without private previews, using 1920×1080, 1366×768, 683×384 for 200% reflow, 390×844 and 320×568. A real job progressed with all tabs closed. The Python suite passed 96 cases and 15 subtests, Ruff 52 files, strict mypy 32 sources, inventory 34 assertions and documentation validator 19 tests. The protocol, lock rejection and recovery checks passed. Next is P2-M02-T002.
- **S010 continued · 2026-12-30 · Codex · P2-M02-T002 · feat/phase-2.** At `9708b8b` the [environment](https://github.com/sujal-suhaas/synapse/actions/runs/52552017733), [documentation](https://github.com/sujal-suhaas/synapse/actions/runs/52552017742) and [frontend](https://github.com/sujal-suhaas/synapse/actions/runs/52552018046) passed. `feat: connect live operating views and pause jobs under pressure` adds [three read operations](docs/api/local-v1.md#read-operating-data), a synchronized chart and table, reviewed project progress, pressure-aware dispatch, [recovery](docs/tutorials/job-recovery.md) and a [benchmark protocol](docs/benchmarks/console-protocol.md).
  - On resumption `powershell -NoProfile -NonInteractive -File scripts/inspect-host.ps1 -Adapter gpu-0 -RequireComplete` reported 352,041,066,496 bytes free. The GPU cooled to 73 °C before browser verification. At 20:09 UTC `python -B tests/ui/measure_console.py --smoke` completed a second harness check with 17 contiguous events and 9 readings. The report reader rejected it as required. Full timing remains open.
  - `.\.venv\Scripts\python.exe -B -m pytest -q --tb=short` passed 130 cases and 15 subtests. The [environment workflow commands](.github/workflows/environment.yml) passed Ruff on 62 files, strict mypy on 38, the diagnostic, HTTP and socket schema check, dependency and offline lock checks. Section J checks passed 34 inventory assertions and 19 validator tests. The [build commands](docs/tutorials/command-center.md#verify-a-build) passed lint, typecheck, 16 Vitest tests and production build. `python -B tests/ui/verify_console.py --preview` passed including the six-width chart check, 320 px table scroll, lost response, stale controls, tab closure and confirmed completion. Previews remain private.
- **S010 close · 2026-12-30 · Codex · P2-M02-T002 · feat/phase-2.** `docs: publish the Phase 2 console measurements`. The [implementation](https://github.com/sujal-suhaas/synapse/commit/6ab9fdb8366249a6d097b6b465009e32277a6c68) matched GitHub's tree. [Environment](https://github.com/sujal-suhaas/synapse/actions/runs/52604247750), [frontend](https://github.com/sujal-suhaas/synapse/actions/runs/52604247486) and [documentation](https://github.com/sujal-suhaas/synapse/actions/runs/52604247586) passed. The remote default stayed at `e8e8713`.
  - `python -B tests/ui/measure_console.py` completed in 743.795 s on the trial clock. The [review commands](docs/benchmarks/console-protocol.md#evidence-boundary) accepted trial `0131e995eb504ace8f8ca70755efcb0d`. The [report](docs/benchmarks/phase-2.md) covers 50 verified quick checks, two active extended checks, 1,200 timed actions and reads, 1,487 events, zero gaps or duplicates and 737 hardware frames. Independent percentile calculation, SVG byte comparison, XML parsing and a rendered chart check passed. No raw trace or screenshot is tracked.
  - Exported `6ab9fdb` with `git archive --format=zip` to an isolated project directory. An offline `uv sync --locked --group dev --offline` with the pinned interpreter and project cache, CPU-only selection, `scripts/prepare_console.py --install --offline`, production build and `python -B tests/ui/verify_console.py` passed without Git metadata. The export used 517,299,790 managed dependency bytes and reproduced the measured JavaScript and CSS digests. Removed only the temporary export, verified zero holds and preserved every S001–S009 entry in the linked archive. Next is owner review before Phase 3.
- **S011 · 2026-12-30 · Codex · P3-M01-T001 · feat/phase-3.** `feat: bind source permissions to reviewed scopes and purposes`. Began at clean `8550b56` after 130 Python tests and 15 subtests, 34 host assertions, 19 validator tests and lock checks. At 20:39 UTC the project volume had 352,034,324,480 bytes available. Added catalog v2, [review policy](docs/tutorials/source-review.md) and [recovery checks](tests/acquisition/test_upgrade.py). First mypy run found two untyped SQLite results. Explicit row annotations resolved both. Ruff checked 70 files, strict mypy 43 sources, `.\.venv\Scripts\python.exe -B -m pytest -q --tb=short` passed 139 tests and 15 subtests. No public test reads actual demos. Next is P3-M01-T002.
- **S011 continued · 2026-12-30 · Codex · P3-M01-T002 · feat/phase-3.** At `6ca5fd8` [environment](https://github.com/sujal-suhaas/synapse/actions/runs/52611949965), [documentation](https://github.com/sujal-suhaas/synapse/actions/runs/52611949852) and [frontend](https://github.com/sujal-suhaas/synapse/actions/runs/52611949912) passed. `feat: preview and import reviewed local demo candidates` adds the local [API](docs/api/local-v1.md#review-and-import), [worker](src/synapse/acquisition/worker.py) and [storage checks](tests/acquisition/test_queue.py). Reviewed developer regression fixtures separately and verified an actual Mirage header outside the public suite. No provider downloader or training. Ruff checked 87 files, strict mypy 56 sources, `.\.venv\Scripts\python.exe -B -m pytest -q --tb=short` passed 179 tests and 15 subtests, and 34 host assertions passed. Rebuilt the contract with `.\.venv\Scripts\python.exe -B scripts/check_protocol.py --write`. Next is P3-M02-T001.
