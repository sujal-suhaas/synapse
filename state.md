# SYNAPSE · Project ledger

**Read this first, then [AGENTS.md](AGENTS.md). Phase 2 is authorized and in progress.** Check Git, files and test evidence whenever resuming. [Next session](#j-next-session-instructions) · [Plan](IMPLEMENTATION_PLAN.md) · [Specs](specs/README.md) · [Roadmap](ROADMAP.md)

## A. Project identity

SYNAPSE studies tactical FPS behavior through authorized offline demonstrations, supervised learning and later original simulations. The first question is whether 32 observations at 16 Hz can predict horizontal movement 0.5 seconds ahead on an unseen Mirage match better than simple controls. Make the comparison inspectable and reproducible on a laptop.

**2026-12-29 · v0.1.0 environment target, unreleased · P1 complete on [feat/phase-1](https://github.com/sujal-suhaas/synapse/tree/feat/phase-1).** [GitHub](https://github.com/sujal-suhaas/synapse) is public with no license or release tag. The foundation remains on `main`.

## B. Environment information

| Source | Current knowledge |
| --- | --- |
| Owner report | Windows 11, AMD Ryzen 5 7000 series, RTX 3050 Laptop with 6 GB dedicated VRAM, 24 GB RAM, roughly 300 GB free with a possible extra 60–150 GB. Steam and CS2 reported installed. |
| Verified for documentation | Windows PowerShell session, Git 2.55.0.windows.5, Python 3.12.10 and Node.js 26.13.1 used for the foundation checks. |
| [P1 inventory](docs/benchmarks/host-inventory.md) | Windows 11 x64 26300.10253, Ryzen 5 7235HS (4 cores, 8 logical), 24 GiB installed RAM, RTX 3050 Laptop 6 GiB, 356.740 GB free on project volume. NVIDIA 617.42 reports CUDA 13.4, nvcc 13.4.92. Existing PyTorch metadata 2.15.0+cpu, no framework execution during inventory. |
| Project runtime | [Locked development profile](docs/tutorials/local-setup.md) uses CPython 3.12.16 x64, SQLite 3.55.0, uv 0.14.0, Ruff 0.17.8, mypy 2.5.0 and pytest 9.2.0. The locked frontend uses Node.js 26.13.1, npm 11.20.0, React 19.3.1, TypeScript 7.1.2 and Vite 8.4.6. Chromium 158.0.8127.18 was exercised with local Playwright 1.65.1. |
| [Qualified profiles](docs/benchmarks/qualification.md) | Separate CPU and CUDA 13.4 PyTorch 2.16.0 wheels, compute capability 8.6, 6,441,926,656 bytes visible to CUDA. Combined managed dependencies 4,116,731,095 bytes at qualification. |
| [Measured workload](docs/benchmarks/phase-1.md) | Seed 17, 32 steps, 16 channels, batch 32, FP32. One GPU trial averaged 7,993.6 sequences/s over 600.025 timed seconds. Peak GPU temperature 72 °C. CPU temperature unavailable. |

## C. Current development status

S010 · Codex, sole owner · `feat/phase-2`. P2-M02-T002 is in testing at the commit titled **feat: connect live operating views and pause jobs under pressure**. Changes cover `src/synapse/monitoring/`, `src/synapse/api/`, the CPU supervisor and catalog, `frontend/src/operations/`, `scripts/bench/console_report.py`, `tests/` and the linked contracts. The warning observed before interruption has cleared. The compiled client, worker recovery and browser checks passed. Next checkpoint is the [guarded timing run](docs/benchmarks/console-protocol.md), aggregate report in `docs/benchmarks/`, journal, final ledger, feature branch publication and verification. No other owners or interrupted jobs.

The shared Phase 0 checkpoint is the root commit titled **docs: establish the SYNAPSE Phase 0 research foundation**. Resolve its exact ID with `git rev-list --max-parents=0 HEAD`. The brief has SHA-256 `b2d8d2bf0beb64a8ced2bcdd51a2a7a57e734685a57ccb521ddce9b9997fabb8`.

## D. Completed work

All eight tasks closed together on 2026-12-29 in S003 under the root commit above. Session IDs identify the contributors to each deliverable. Results apply only to Phase 0 artifacts.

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
| P1-M01-T001 | [Inventory](docs/benchmarks/host-inventory.md) and 34 passing assertions. See S005 for the commit. | Snapshot only. No framework qualification. |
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

## E. Pending work

Effort ranges and full dependencies are in the [plan](IMPLEMENTATION_PLAN.md). The owner authorized publishing tested Phase 2 work on `feat/phase-2` only. Leave `main` unchanged. Current scope is a local console with synthetic jobs. Real intake and model training remain out of scope.

| Task · milestone | Priority · size · status | Dependencies and blockers | Acceptance |
| --- | --- | --- | --- |
| P2-M02-T002 · P2-M02 | 4 · L · TESTING | Shell and service complete. Wait for safe host conditions. | [Verify in a browser](docs/tutorials/command-center.md#verify-a-build), reconnect and [measure](docs/benchmarks/console-protocol.md). |

## F. Important architectural decisions

Recorded 2026-12-29. The [decision index](docs/decisions/README.md) links status, alternatives, consequences and reversal conditions.

| Decision | Reason and consequence |
| --- | --- |
| [ADR-001](docs/decisions/ADR-001-local-first-architecture.md) · Local coordinator | Independent workers survive closed tabs without a cluster. Test leases and interrupted publication. |
| [ADR-002](docs/decisions/ADR-002-pytorch-framework.md) · FP32 diagnostics | Explicit CPU and GPU profiles passed the 15-value operation test. Use batch 32 only for this measured workload. |
| [ADR-003](docs/decisions/ADR-003-parquet-dataset-storage.md) · Parquet candidate | Store rows once instead of duplicating windows. Validate bounded scans across chunk edges. |
| [ADR-004](docs/decisions/ADR-004-gru-initial-model.md) · Small GRU candidate | Compare recurrence with formula, linear and feedforward controls before a larger model. |
| [ADR-005](docs/decisions/ADR-005-react-command-center.md) · Local browser client | A single loopback origin serves the locked client and API. Preserve cursor recovery, keyboard access and the latency budget. |
| [ADR-006](docs/decisions/ADR-006-sqlite-metadata-storage.md) · SQLite catalog | One rollback transaction commits the slot and reservation. Verify small staged outputs separately. |
| [ADR-007](docs/decisions/ADR-007-permissions-and-observations.md) · Purpose and evidence separation | A combined replay table risks leakage. Restrict reader access and delay truth until forecasts are committed. |
| [ADR-008](docs/decisions/ADR-008-original-simulation.md) · Original world | A controlled simulator enables repeatable actions beyond fixed recordings. Measure domain gaps. No commercial game control. |

## G. Machine learning state

No registered dataset version. Zero imported or processed demos in SYNAPSE. External availability unknown. No model training run, checkpoint, epoch or prediction metric exists. The [hardware diagnostic](docs/benchmarks/environment-protocol.md) uses generated inputs only. The [movement protocol](docs/experiments/movement-protocol.md) is a proposal. Resume instructions for future runs are in [checkpoint management](specs/25-model-management.md).

## H. Known issues and technical debt

| ID · severity · status | Reproduce or detect | Workaround and resolution |
| --- | --- | --- |
| K01 · high · BLOCKED for professional data | Check the [source review](docs/research/demos-and-rights.md). No grant for professional training is recorded. | Use synthetic fixtures. Obtain purpose-specific written clearance or a separately authorized source before real intake. |
| K05 · high · verified for P1 only | Ten minutes of fixed FP32 work passed with 4,663,914,496 or more GPU bytes free. | Recheck changed workloads, real input costs, optimizer state and recovery independently. |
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

- S010 · The first narrow hardware chart could overlap time labels when the initial reading arrived before a chart existed. Bind the width observer when the graph becomes available and test label bounds at six widths. A test wait that relied on dynamic evaluation was refused by the browser policy. Keep that policy and wait on observable chart state. On 2026-12-29 at 18:23 UTC the selected GPU reported 89 °C and thermal slowdown before the full benchmark. Preflight refused to launch and left zero holds. Wait for safe readings and repeat the initial checks before timing. No vendor settings changed.

## J. Next session instructions

1. Read [AGENTS.md](AGENTS.md), the [Phase 1 handoff](IMPLEMENTATION_PLAN.md#p1--local-environment), the [next milestone](IMPLEMENTATION_PLAN.md#p2--command-center-foundation) and [specification index](specs/README.md). Verify that the Phase 1 commits are present. The public default branch is the foundation.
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
4. Follow the [local fit, lock and development tests](docs/tutorials/local-setup.md). The Phase 1 measurements already exist. Review them without starting another workload. Keep the local profile, reservation database and trace files private.
5. Continue P2-M02-T002 on `feat/phase-2`. Read [20](specs/20-command-center.md), [21](specs/21-frontend-design.md), [22](specs/22-backend-api.md), [26](specs/26-hardware-optimization.md), [27](specs/27-storage-management.md) and the [operating guide](docs/tutorials/command-center.md). Check availability, gaps, real timestamps, pressure and missing Git metadata. Run `.\.venv\Scripts\python.exe -B -m pytest -q` and the [client and browser checks](docs/tutorials/command-center.md#verify-a-build). Measure the active-worker path at both laptop sizes. Push only the authorized feature branch. P3 requires a separate decision.

## K. Session history

- **S001 · 2026-12-28 · Codex · P0 · pre-Git.** Began in an empty directory. Created the ledger first, agent procedure, preserved brief, feasibility notes, specifications, plan and diagrams. Three contributors split command center, service contracts and validator work. Initial 12 tests passed. Public files and integration remained pending after interruption. Integrated in the foundation root commit.
- **S002 · 2026-12-29 · Codex · P0 · pre-Git to main.** Resumed with original reviewers. Corrected timing, holdout, self-play, control and validator gaps. Added decisions, public pages, templates, workflow and journal. Reviewed 17 diagrams and 18 passing tests. All agent work ended. No commit at interruption. Integrated in the foundation root commit.
- **S003 · 2026-12-29 · Codex · P0 · main.** Sole integration owner verified the recovered tree, completed plan status and this ledger, reviewed privacy and checked the local foundation commit described in C. Documentation audit and 18 tests passed. Hosted CI and real hardware remain unverified. Next is owner review, then P1-M01-T001.
- **S004 · 2026-12-29 · Codex · GH-001 · docs/GH-001-publication.** Recorded P1 authorization in `docs: record Phase 1 authorization and publication preflight`. The two GitHub clients agreed on the account. Reviewed all 88 files at `bd9d58b`, commit metadata, reporting policy and workflow. Git integrity, 18 validator tests and local link audit passed using the commands in J. Remote creation awaits the owner's hosting settings. P1-M01-T001 can proceed locally.
- **S005 · 2026-12-29 · Codex · GH-001 complete · docs/GH-001-publication.** In `docs: confirm public hosting and private vulnerability reporting` recorded the approved destination, scope and license decision. Verified public visibility, no license, private reporting enabled and read-only default workflow permissions. The first push contained only the root commit. `git ls-remote --symref origin HEAD refs/heads/main` matched `bd9d58b`, the GitHub commit tree matched `git rev-parse 'main^{tree}'` and the [hosted checks passed](https://github.com/sujal-suhaas/synapse/actions/runs/52454711868). Phase 1 work proceeds on a separate branch.
- **S005 continued · 2026-12-29 · Codex · P1-M01-T001 · feat/P1-M01-T001-inventory.** `feat: inspect Windows hardware without exposing host identifiers`. [Inventory evidence](docs/benchmarks/host-inventory.md) includes independent checks, 34 assertions, failure and recovery. Section J validation passed with 19 documentation tests. Public [hosting guidance checks](https://github.com/sujal-suhaas/synapse/actions/runs/52454964661) passed. Next is the resource profile.
- **S006 · 2026-12-29 · Codex · P1-M01-T002 · feat/phase-1.** Based on [verified inventory](https://github.com/sujal-suhaas/synapse/actions/runs/52455711087). `feat: guard laptop storage with durable project reservations`. The [fit check](docs/tutorials/local-setup.md) measured 56,740,222,976 surplus bytes before provisioning. Ignored local aliases select the project volume and verified GPU. Section J checks passed. Next is the CPU runtime.
- **S007 · 2026-12-29 · Codex · P1-M02-T001 · feat/phase-1.** `feat: lock the Windows runtime and add offline CPU diagnostics`. [Section J and setup commands](docs/tutorials/local-setup.md) passed with 34 inventory assertions, 19 documentation tests, 17 runtime tests, Ruff and strict mypy. A disposable version change failed lock validation and restoration passed. Managed bytes after offline dev sync were 180,484,425. The [resource branch checks](https://github.com/sujal-suhaas/synapse/actions/runs/52456369501) passed. Next is framework qualification.
- **S008 · 2026-12-29 · Codex · P1-M02-T001 follow-up · feat/phase-1.** `test: exercise a real dependency change in the offline lock check`. A Windows retry using a direct dependency instead of only a version string passed the negative and recovery cases. Hosted recheck pending. P1-M02-T002 has begun on the same branch.
- **S008 continued · 2026-12-29 · Codex · P1-M02-T002 · feat/phase-1.** The hosted [lock recovery](https://github.com/sujal-suhaas/synapse/actions/runs/52458002043) passed at `9ea2470`. `feat: qualify isolated PyTorch CPU and CUDA profiles`. Provisioned both optional profiles. On resumption verified the managed marker, disk usage and zero outstanding holds. Ran [setup and tensor checks](docs/tutorials/local-setup.md#optional-tensor-profiles), including `.\.venv\Scripts\python.exe -B tests/smoke/verify_profiles.py --cuda`. CPU and CUDA passed, maximum difference 0. All three offline syncs, lint, strict types, 35 runtime tests and 19 documentation tests passed. Next is P1-M03-T001.
- **S009 · 2026-12-29 · Codex · P1-M03-T001 · feat/phase-1.** `feat: add bounded CPU and GPU diagnostics with pressure guards` fixed the [protocol](docs/benchmarks/environment-protocol.md) before the timed runs. Ran `synapse.exe benchmark --device cpu --mode pressure` and the equivalent CUDA command from their matching profiles. Both injected two synthetic refusals, then passed the actual batch-eight step. The [hosted qualification branch checks](https://github.com/sujal-suhaas/synapse/actions/runs/52496588279) passed.
- **S009 continued · 2026-12-29 · Codex · P1-M03-T001 · feat/phase-1.** At `13bb997` the [environment](https://github.com/sujal-suhaas/synapse/actions/runs/52498051834) and [documentation](https://github.com/sujal-suhaas/synapse/actions/runs/52498051904) passed. Ran two sweeps per device and `synapse.exe benchmark --mode sustained --device cuda --batch 32`. `feat: validate and chart repeated diagnostic reports` checks the five reports and derives a static chart. Ran `.\.venv\Scripts\python.exe -B -m pytest tests/smoke/test_comparison.py tests/smoke/test_benchmark.py -q` with 32 passing tests. Both devices selected batch 32. Final reporting and checkout verification remain.
- **S009 close · 2026-12-29 · Codex · P1-M03-T001 · feat/phase-1.** `docs: publish the Phase 1 laptop measurements` records the [five timing runs and two pressure checks](docs/benchmarks/phase-1.md). The [comparison commands](docs/tutorials/local-setup.md#reproduce-the-synthetic-workload) confirmed numerical agreement and a 1.80% first-to-last decline. Regenerating the chart with `--svg` produced identical bytes. XML parsing and a rendered preview passed. Raw traces stayed local.
  - [Environment](https://github.com/sujal-suhaas/synapse/actions/runs/52500600204) and [documentation](https://github.com/sujal-suhaas/synapse/actions/runs/52500600190) passed at `60dc429`. A disposable Windows checkout at that revision passed the [CPU-only selection, fresh dev install and offline checks](docs/tutorials/local-setup.md) with 176,229,791 managed bytes after setup. The lock test refused a changed dependency and accepted restoration. The temporary checkout was removed after verification.
  - The setup guide and section J commands passed Ruff, strict mypy, 68 pytest cases with 15 subtests, 34 inventory assertions and 19 documentation tests. The 13 host Python tests are included in the pytest count. Rechecked `python -B -m src.synapse.core.provision dev --offline` and the equivalent CPU and CUDA commands. At 10:26:50 UTC `.\.venv\Scripts\python.exe -B tests/smoke/verify_profiles.py --cuda` again matched all 15 values and refused the hidden device. The monitored workload left no holds. Next is owner review of the branch.
- **S010 · 2026-12-29 · Codex · P2-M01-T001 · feat/phase-2.** `feat: persist and recover bounded local diagnostic jobs`. A clean `6f5bf3f` checkout had no active holds or other worktrees. Baseline 68 tests and offline lock verification passed. Added schema 1, command receipts, recovery, durable events and the spawned CPU worker. `.\.venv\Scripts\python.exe -B -m pytest tests/storage -q` passed twice with 11 cases. The full run passed 79 cases with 15 subtests and strict mypy on 25 files. Windows uses `PipeConnection` for the spawned channel. The initial generic annotation failed strict typing and was replaced with a platform-specific alias. See the [recovery drill](docs/tutorials/job-recovery.md). Next is P2-M01-T002.
- **S010 continued · 2026-12-29 · Codex · P2-M01-T002 · feat/phase-2.** [Hosted environment](https://github.com/sujal-suhaas/synapse/actions/runs/52504870431) and [documentation](https://github.com/sujal-suhaas/synapse/actions/runs/52504870980) passed at `1d9d92e`. `feat: authenticate the loopback service and replay durable events` introduces [local browser sessions and the event feed](docs/api/local-v1.md). `.\.venv\Scripts\python.exe -B -m pytest tests/api tests/core -W error -q` passed 23 cases, including two concurrent HTTP clients. `.\.venv\Scripts\python.exe -B scripts/check_protocol.py` validates the exported schema. All three offline profiles are synchronized. Next is P2-M02-T001.
- **S010 continued · 2026-12-29 · Codex · P2-M02-T001 · feat/phase-2.** At `43a882a` [environment](https://github.com/sujal-suhaas/synapse/actions/runs/52506357385) and [documentation](https://github.com/sujal-suhaas/synapse/actions/runs/52506357327) passed. `feat: build the accessible local command center shell` implements [local operation](docs/tutorials/command-center.md). Ran the setup script with `--install` and again with `--install --offline`. All 102 lock entries passed review, 47 packages installed and both builds produced the same asset names. Lint, typecheck and 9 Vitest tests passed. Vite reports two Lucide client-only directives when bundling this browser-only application. The [browser check](tests/ui/verify_console.py) passed with and without private previews, using 1920×1080, 1366×768, 683×384 for 200% reflow, 390×844 and 320×568. A real job progressed with all tabs closed. The Python suite passed 96 cases and 15 subtests, Ruff 52 files, strict mypy 32 sources, inventory 34 assertions and documentation validator 19 tests. The protocol, lock rejection and recovery checks passed. Next is P2-M02-T002.
- **S010 continued · 2026-12-30 · Codex · P2-M02-T002 · feat/phase-2.** At `9708b8b` the [environment](https://github.com/sujal-suhaas/synapse/actions/runs/52552017733), [documentation](https://github.com/sujal-suhaas/synapse/actions/runs/52552017742) and [frontend](https://github.com/sujal-suhaas/synapse/actions/runs/52552018046) passed. `feat: connect live operating views and pause jobs under pressure` adds [three read operations](docs/api/local-v1.md#read-operating-data), a synchronized chart and table, reviewed project progress, pressure-aware dispatch, [recovery](docs/tutorials/job-recovery.md) and a [benchmark protocol](docs/benchmarks/console-protocol.md).
  - On resumption `powershell -NoProfile -NonInteractive -File scripts/inspect-host.ps1 -Adapter gpu-0 -RequireComplete` reported 352,041,066,496 bytes free. The GPU cooled to 73 °C before browser verification. At 20:09 UTC `python -B tests/ui/measure_console.py --smoke` completed a second harness check with 17 contiguous events and 9 readings. The report reader rejected it as required. Full timing remains open.
  - `.\.venv\Scripts\python.exe -B -m pytest -q --tb=short` passed 130 cases and 15 subtests. The [environment workflow commands](.github/workflows/environment.yml) passed Ruff on 62 files, strict mypy on 38, the diagnostic, HTTP and socket schema check, dependency and offline lock checks. Section J checks passed 34 inventory assertions and 19 validator tests. The [build commands](docs/tutorials/command-center.md#verify-a-build) passed lint, typecheck, 16 Vitest tests and production build. `python -B tests/ui/verify_console.py --preview` passed including the six-width chart check, 320 px table scroll, lost response, stale controls, tab closure and confirmed completion. Previews remain private.
