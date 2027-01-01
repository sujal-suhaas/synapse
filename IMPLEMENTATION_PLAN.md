# SYNAPSE implementation plan

[Project ledger](state.md) · [Specification index](specs/README.md) · [Public roadmap](ROADMAP.md) · [Decision log](docs/decisions/README.md)

**Current scope** · [Source-only v1.0.0](https://github.com/sujal-suhaas/synapse/releases/tag/v1.0.0) published from `feat/phase-15-qualification` at `8d8d701`. See the [support matrix](docs/development/readiness.md) and [negative optimization result](docs/experiments/inference.md#five-match-replication). Preserve main.

**Previous scope** · Local [qualification follow-up](docs/experiments/qualification.md) on `feat/qualification-13-14`. The owner approved real movement analysis and separate offline trials. Preserve prior branches. The revised scripted team passed level 12 on two fresh panels. Phase 14 is complete for the scoped offline studies.

**Previous scope** · The owner authorized [Phase 15](#p15--long-term-research) preparation with real data and publication to `feat/phase-15` alone. Preserve main and earlier branches. P14-M02-T001 was blocked at that checkpoint. The CPU comparison and source checks neither promote a model nor authorize a release.

## Find a phase

| Foundation and first result | Later research |
| --- | --- |
| [P0 Project foundation](#p0--project-foundation) | [P8 Advanced imitation](#p8--advanced-imitation) |
| [P1 Local environment](#p1--local-environment) | [P9 Original simulation](#p9--original-simulation) |
| [P2 Command center foundation](#p2--command-center-foundation) | [P10 Reinforcement learning](#p10--reinforcement-learning) |
| [P3 Demo intake](#p3--demo-intake) | [P11 Self-play](#p11--self-play) |
| [P4 Demo parsing and visualization](#p4--demo-parsing-and-visualization) | [P12 Computer vision](#p12--computer-vision) |
| [P5 Dataset engineering](#p5--dataset-engineering) | [P13 Multi-agent intelligence](#p13--multi-agent-intelligence) |
| [P6 First neural network](#p6--first-neural-network) | [P14 Offline evaluation](#p14--offline-evaluation) |
| [P7 Training command center](#p7--training-command-center) | [P15 Long-term research](#p15--long-term-research) |

## Reading and updating this plan

Each task lists its purpose and work, direct dependencies, authoritative specifications, expected files, ordered subtasks, required resources, size, status, acceptance gate, verification and documentation. The [definition of done](specs/35-agent-workflow.md) also applies to every task. Units under effort are focused person-days for one contributor with an existing toolchain, including review and tests. XS 0.25–1, S 1–3, M 3–7, L 7–15 and XL 15–30. These are rough complexity bands for planning, not calendar commitments or measured effort. Exclude time for permissions, new hardware, data access and long training runs. Split work beyond a band into new IDs without renumbering predecessors.

Each phase has an outcome epic and measurable milestones. A milestone delivers the listed artifacts when all its in-scope tasks pass. Conditional studies may be deferred with a recorded reason and cannot be claimed as delivered. A scientific null result can pass a protocol. A missing prerequisite cannot. Status terms follow [agent workflow](specs/35-agent-workflow.md). P0 is reviewed as one foundation commit. Its internal dependencies order the artifact work and share a final verification gate.

| Resource | Requirement |
| --- | --- |
| D | Documentation, source review and local Git only. Network for primary-source research where needed. |
| C | CPU-capable development host with synthetic or sanitized fixtures. Confirm Windows-specific behavior on Windows. |
| W | Real target Windows laptop, local storage and system measurements. |
| G | Qualified accelerator for the GPU-specific proof. A CPU smoke test covers only the CPU path. |
| R | At least one real demo with documented, purpose-specific permission. |
| F | Five independent approved professional Mirage match groups at minimum, with additional cohort clearance when expanding. |
| V | Explicitly consenting authorized recording or approved visual session, with a privacy test before capture. |
| O | Owner decision, specific permission or additional scope review as described in the task. |

## Critical path and independent work

For the first result, P0 review unlocks inventory and locks. Metadata and jobs unlock a usable local console. Real permission, a field audit and verified map/timing evidence unlock the five-group pilot. The strongest simple control is fixed before neural evaluation. The GRU and recovery branches must both pass before the sealed comparison. Laptop qualification joins at the feedforward trainer. This is a dependency path, not a calendar estimate.

```mermaid
flowchart TD
    P0[Reviewed foundation] --> P1[Inventory and CPU lock]
    P1 --> P2[Coordinator and console]
    P2 --> P3[Permitted import]
    P3 --> P4[Parser and replay]
    P4 --> P5[Group splits and pilot]
    P5 --> B[Mathematical controls]
    P1 --> G[Device qualification]
    G --> F[Feedforward]
    B --> F
    F --> R[GRU]
    F --> C[Recovery proof]
    C --> E[Sealed evaluation]
    R --> E
    E --> U[Inspect and compare]
```

- After owner authorization, CPU runtime, storage profile and inventory evidence let service and UI work proceed while CUDA is checked. Profile selection alone does not qualify a GPU.
- Parser-free split tests, map transforms and synthetic intake tests can progress before real files arrive. The professional path stops without rights. A synthetic demonstration cannot replace a required professional match.
- Original simulation mechanics can branch from the CPU lock. A PPO integration later requires the recovery system. Vision waits for the structured baseline and explicit consent. The team branch later joins historical evaluation. The P13 and P14 gates complete late curriculum levels.
- Keep owners on separate branches. Coordinate migrations, shared types, the ledger and lockfile edits before merging. Revalidate after any integration. The default sequence is the public roadmap. Earlier work on an independent branch still requires its phase to be in scope.
- P0 contains the publication checklist. A hosting decision is independent of scientific progress. Earlier authorized milestones may use the same release procedure from [GitHub strategy](docs/development/github.md). The final release tasks concern the integrated platform only.

## Complete dependency graph

Each arrow means the left task supplies a prerequisite of the right task. Expand a section to inspect its prerequisites. The seven views partition edges by the destination phase. A node repeated across views is the same task. Task headings below are the editable source of truth. Update both endpoints and this graph when dependencies change.

<details>
<summary>P0–P3 · Foundation, environment, console and intake</summary>

```mermaid
flowchart TD
    t0_1_1["P0-M01-T001"]
    t0_1_2["P0-M01-T002"]
    t0_2_1["P0-M02-T001"]
    t0_2_2["P0-M02-T002"]
    t0_2_3["P0-M02-T003"]
    t0_2_4["P0-M02-T004"]
    t0_3_1["P0-M03-T001"]
    t0_3_2["P0-M03-T002"]
    t1_1_1["P1-M01-T001"]
    t1_1_2["P1-M01-T002"]
    t1_2_1["P1-M02-T001"]
    t1_2_2["P1-M02-T002"]
    t1_3_1["P1-M03-T001"]
    t2_1_1["P2-M01-T001"]
    t2_1_2["P2-M01-T002"]
    t2_2_1["P2-M02-T001"]
    t2_2_2["P2-M02-T002"]
    t3_1_1["P3-M01-T001"]
    t3_1_2["P3-M01-T002"]
    t3_1_3["P3-M01-T003"]
    t3_2_1["P3-M02-T001"]
    t0_1_1 --> t0_1_2
    t0_1_2 --> t0_2_1
    t0_2_1 --> t0_2_2
    t0_2_2 --> t0_2_3
    t0_2_3 --> t0_2_4
    t0_2_4 --> t0_3_1
    t0_3_1 --> t0_3_2
    t0_3_2 --> t1_1_1
    t1_1_1 --> t1_1_2
    t1_1_1 --> t1_2_1
    t1_2_1 --> t1_2_2
    t1_1_2 --> t1_2_2
    t1_2_2 --> t1_3_1
    t1_2_1 --> t2_1_1
    t1_1_2 --> t2_1_1
    t2_1_1 --> t2_1_2
    t1_2_1 --> t2_2_1
    t2_1_2 --> t2_2_2
    t2_2_1 --> t2_2_2
    t2_1_1 --> t3_1_1
    t3_1_1 --> t3_1_2
    t2_1_2 --> t3_1_2
    t3_1_2 --> t3_1_3
    t3_1_2 --> t3_2_1
    t2_2_2 --> t3_2_1
```

</details>

<details>
<summary>P4–P5 · Parsing, coordinates and datasets</summary>

```mermaid
flowchart TD
    t4_1_1["P4-M01-T001"]
    t3_2_1["P3-M02-T001"]
    t4_1_2["P4-M01-T002"]
    t4_2_1["P4-M02-T001"]
    t2_2_2["P2-M02-T002"]
    t4_2_2["P4-M02-T002"]
    t5_1_1["P5-M01-T001"]
    t3_1_1["P3-M01-T001"]
    t2_1_1["P2-M01-T001"]
    t5_1_2["P5-M01-T002"]
    t5_1_3["P5-M01-T003"]
    t5_2_1["P5-M02-T001"]
    t3_2_1 --> t4_1_1
    t4_1_1 --> t4_1_2
    t2_2_2 --> t4_2_1
    t4_1_2 --> t4_2_2
    t4_2_1 --> t4_2_2
    t3_1_1 --> t5_1_1
    t2_1_1 --> t5_1_1
    t5_1_1 --> t5_1_2
    t4_1_2 --> t5_1_2
    t5_1_2 --> t5_1_3
    t5_1_3 --> t5_2_1
    t4_2_2 --> t5_2_1
```

</details>

<details>
<summary>P6–P7 · Prediction, recovery and inspection</summary>

```mermaid
flowchart TD
    t6_1_1["P6-M01-T001"]
    t5_2_1["P5-M02-T001"]
    t6_1_2["P6-M01-T002"]
    t1_3_1["P1-M03-T001"]
    t6_1_3["P6-M01-T003"]
    t6_2_1["P6-M02-T001"]
    t2_1_2["P2-M01-T002"]
    t6_2_2["P6-M02-T002"]
    t7_1_1["P7-M01-T001"]
    t2_2_2["P2-M02-T002"]
    t7_1_2["P7-M01-T002"]
    t7_2_1["P7-M02-T001"]
    t7_2_2["P7-M02-T002"]
    t5_2_1 --> t6_1_1
    t6_1_1 --> t6_1_2
    t1_3_1 --> t6_1_2
    t6_1_2 --> t6_1_3
    t6_1_2 --> t6_2_1
    t2_1_2 --> t6_2_1
    t6_1_3 --> t6_2_2
    t6_2_1 --> t6_2_2
    t6_2_1 --> t7_1_1
    t2_2_2 --> t7_1_1
    t7_1_1 --> t7_1_2
    t6_2_2 --> t7_1_2
    t6_1_3 --> t7_2_1
    t2_2_2 --> t7_2_1
    t7_1_2 --> t7_2_2
    t7_2_1 --> t7_2_2
```

</details>

<details>
<summary>P8–P11 · Imitation, simulation, reinforcement and self-play</summary>

```mermaid
flowchart TD
    t8_1_1["P8-M01-T001"]
    t6_2_2["P6-M02-T002"]
    t8_1_2["P8-M01-T002"]
    t8_2_1["P8-M02-T001"]
    t9_1_1["P9-M01-T001"]
    t1_2_1["P1-M02-T001"]
    t9_1_2["P9-M01-T002"]
    t9_2_1["P9-M02-T001"]
    t2_2_2["P2-M02-T002"]
    t1_3_1["P1-M03-T001"]
    t10_1_1["P10-M01-T001"]
    t10_1_2["P10-M01-T002"]
    t6_2_1["P6-M02-T001"]
    t10_2_1["P10-M02-T001"]
    t10_2_2["P10-M02-T002"]
    t11_1_1["P11-M01-T001"]
    t7_1_2["P7-M01-T002"]
    t11_1_2["P11-M01-T002"]
    t11_2_1["P11-M02-T001"]
    t6_2_2 --> t8_1_1
    t8_1_1 --> t8_1_2
    t8_1_2 --> t8_2_1
    t1_2_1 --> t9_1_1
    t9_1_1 --> t9_1_2
    t9_1_2 --> t9_2_1
    t2_2_2 --> t9_2_1
    t1_3_1 --> t9_2_1
    t9_1_2 --> t10_1_1
    t10_1_1 --> t10_1_2
    t9_2_1 --> t10_1_2
    t6_2_1 --> t10_1_2
    t10_1_2 --> t10_2_1
    t6_2_2 --> t10_2_1
    t10_1_2 --> t10_2_2
    t10_1_2 --> t11_1_1
    t7_1_2 --> t11_1_1
    t11_1_1 --> t11_1_2
    t11_1_2 --> t11_2_1
    t10_2_2 --> t11_2_1
```

</details>

<details>
<summary>P12 · Recording and visual learning</summary>

```mermaid
flowchart TD
    t12_1_1["P12-M01-T001"]
    t6_2_2["P6-M02-T002"]
    t2_2_2["P2-M02-T002"]
    t12_1_2["P12-M01-T002"]
    t12_2_1["P12-M02-T001"]
    t1_3_1["P1-M03-T001"]
    t12_2_2["P12-M02-T002"]
    t8_1_2["P8-M01-T002"]
    t6_2_2 --> t12_1_1
    t2_2_2 --> t12_1_1
    t12_1_1 --> t12_1_2
    t12_1_2 --> t12_2_1
    t1_3_1 --> t12_2_1
    t12_2_1 --> t12_2_2
    t8_1_2 --> t12_2_2
```

</details>

<details>
<summary>P13 · Team learning</summary>

```mermaid
flowchart TD
    t13_1_1["P13-M01-T001"]
    t9_1_2["P9-M01-T002"]
    t10_2_2["P10-M02-T002"]
    t13_1_2["P13-M01-T002"]
    t11_1_2["P11-M01-T002"]
    t13_2_1["P13-M02-T001"]
    t11_2_1["P11-M02-T001"]
    t9_1_2 --> t13_1_1
    t10_2_2 --> t13_1_1
    t13_1_1 --> t13_1_2
    t11_1_2 --> t13_1_2
    t13_1_2 --> t13_2_1
    t11_2_1 --> t13_2_1
```

</details>

<details>
<summary>P14–P15 · Transfer and release readiness</summary>

```mermaid
flowchart TD
    t14_1_1["P14-M01-T001"]
    t10_2_1["P10-M02-T001"]
    t12_2_1["P12-M02-T001"]
    t14_2_1["P14-M02-T001"]
    t13_2_1["P13-M02-T001"]
    t12_2_2["P12-M02-T002"]
    t15_1_1["P15-M01-T001"]
    t15_2_1["P15-M02-T001"]
    t7_2_2["P7-M02-T002"]
    t1_3_1["P1-M03-T001"]
    t15_2_2["P15-M02-T002"]
    t10_2_1 --> t14_1_1
    t12_2_1 --> t14_1_1
    t14_1_1 --> t14_2_1
    t13_2_1 --> t14_2_1
    t12_2_2 --> t14_2_1
    t14_2_1 --> t15_1_1
    t14_2_1 --> t15_2_1
    t7_2_2 --> t15_2_1
    t1_3_1 --> t15_2_1
    t15_2_1 --> t15_2_2
```

</details>

## P0 · Project foundation

**Epic** · Make the project recoverable without previous chat history.

### P0-M01 · Reproducible handoff

#### P0-M01-T001 · Initialize continuity

Preserve the source and give a new contributor a reliable starting point.

- **Status** COMPLETED
- **Depends on** None
- **Specifications** [00](specs/00-project-overview.md), [32](specs/32-documentation-strategy.md), [35](specs/35-agent-workflow.md)
- **Deliverables** state.md, AGENTS.md, MASTER_PROMPT.md
- **Effort** XS · **Resources** D
- **Steps** Inspect for existing state and Git. Create the ledger first, define the agent workflow, then copy the complete brief verbatim.
- **Accept** Original digest matches, all eleven ledger sections exist and P1 is explicitly held.
- **Verify** Compare input and saved SHA-256. Walk the startup sequence from a clean directory view.
- **Document** Log initial condition, ownership and first checkpoint.

#### P0-M01-T002 · Review technical feasibility

Separate published capabilities, legal constraints and hypotheses before designing modules.

- **Status** COMPLETED
- **Depends on** P0-M01-T001
- **Specifications** [03](specs/03-hardware-constraints.md), [05](specs/05-technology-stack.md), [06](specs/06-data-acquisition.md), [33](specs/33-risk-assessment.md)
- **Deliverables** docs/research/ and source notes
- **Effort** S · **Resources** D
- **Steps** Inspect source terms, CS2 format, papers, library metadata and Windows compatibility. Identify experiments that require local evidence.
- **Accept** Every research family has dated primary evidence, limitations, laptop implications and a next decision. Access restrictions have a fallback.
- **Verify** Review links, wheel tags, engine bounds, assumptions and sizing arithmetic.
- **Document** Preserve the research index and dated findings at design sign-off.

### P0-M02 · Feasibility and design

#### P0-M02-T001 · Specify subsystem boundaries

Make all 25 subsystems and their information flows reviewable.

- **Status** COMPLETED
- **Depends on** P0-M01-T002
- **Specifications** [02](specs/02-requirements.md), [04](specs/04-system-architecture.md), [08](specs/08-dataset-engineering.md), [09](specs/09-feature-engineering.md), [28](specs/28-testing-strategy.md), [33](specs/33-risk-assessment.md)
- **Deliverables** specs/00–35, specs/README.md, docs/architecture/boundaries.md
- **Effort** L · **Resources** D
- **Steps** Define responsibilities and inputs. Set measurable requirements, failure responses and checks. Index every specification.
- **Accept** All 36 focused specifications and 25 contract rows exist. Hidden information and artifact ownership are separated.
- **Verify** Trace one replay through the system, check lower-level constraints and count every expected file.
- **Document** Index specs and record alternatives in decisions.

#### P0-M02-T002 · Plan incremental delivery

Turn the research sequence into independently verifiable work.

- **Status** COMPLETED
- **Depends on** P0-M02-T001
- **Specifications** [01](specs/01-project-vision.md), [02](specs/02-requirements.md), [31](specs/31-github-workflow.md), [34](specs/34-future-expansion.md), [35](specs/35-agent-workflow.md)
- **Deliverables** IMPLEMENTATION_PLAN.md, ROADMAP.md, docs/diagrams/README.md
- **Effort** M · **Resources** D
- **Steps** Assign permanent IDs, effort and resources. Connect prerequisites. Draw system, data, learning and session flows.
- **Accept** P0–P15 have milestones, epics, gates and next steps. All prerequisites resolve acyclically and review points are explicit.
- **Verify** Validate task fields and diagrams, follow both the first result path and an independent branch.
- **Document** Explain milestone versions and critical dependencies.

#### P0-M02-T003 · Specify interactive and durable contracts

Align every command center workflow with an API, storage model and recovery path.

- **Status** COMPLETED
- **Depends on** P0-M02-T002
- **Specifications** [20](specs/20-command-center.md), [21](specs/21-frontend-design.md), [22](specs/22-backend-api.md), [23](specs/23-database-design.md), [24](specs/24-experiment-management.md), [25](specs/25-model-management.md)
- **Deliverables** docs/architecture/command-center.md, docs/architecture/data-model.md, docs/api/contracts.md
- **Effort** M · **Resources** D
- **Steps** Detail pages and keyboard flows. Map operations to validated routes, transitions and database keys. Walk a disconnect and a crash.
- **Accept** Fifteen views, ten durable job states and core entities agree across diagrams, requests and schema.
- **Verify** Trace start, duplicate, pause, restart and expired event cursor. Review layout and token contrast.
- **Document** Publish the UI, API and relational contracts as proposals.

#### P0-M02-T004 · Record research decisions

Make each major choice reversible using explicit criteria.

- **Status** COMPLETED
- **Depends on** P0-M02-T003
- **Specifications** [05](specs/05-technology-stack.md), [10](specs/10-neural-network-architecture.md), [12](specs/12-reinforcement-learning.md), [15](specs/15-computer-vision.md), [24](specs/24-experiment-management.md), [33](specs/33-risk-assessment.md)
- **Deliverables** docs/research/, docs/decisions/, docs/experiments/, docs/benchmarks/
- **Effort** M · **Resources** D
- **Steps** Consolidate findings and open risks. Write decisions, experiment and benchmark protocols. Register the first research question.
- **Accept** Each decision has alternatives, costs and a reconsideration trigger. No measured results are invented.
- **Verify** Check citations, compare current proposals to the brief and inspect the report template field list.
- **Document** Maintain decision, experiment and risk indexes.

### P0-M03 · Public foundation and verification

#### P0-M03-T001 · Prepare a local public-facing repository

Create a usable reading path and review workflow before any release.

- **Status** COMPLETED
- **Depends on** P0-M02-T004
- **Specifications** [30](specs/30-security-and-privacy.md), [31](specs/31-github-workflow.md), [32](specs/32-documentation-strategy.md), [35](specs/35-agent-workflow.md)
- **Deliverables** README.md, public policies, .github/, .gitignore, .gitattributes, docs/devlogs/, tools/
- **Effort** M · **Resources** D
- **Steps** Write public pages and issue forms. Define documentation CI and exclusions. Initialize local main if absent. Record the founding journal entry.
- **Accept** Readers can distinguish future work from completed artifacts. No remote, commercial assets, selected license, secrets or placeholders.
- **Verify** Exercise ignore cases, inspect action pins and forms, follow entry links and review Git status.
- **Document** Add the unreleased changelog and contribution process.

#### P0-M03-T002 · Validate and commit the foundation

Leave one reviewable local checkpoint with a precise P1 handoff.

- **Status** COMPLETED
- **Depends on** P0-M03-T001
- **Specifications** [28](specs/28-testing-strategy.md), [31](specs/31-github-workflow.md), [32](specs/32-documentation-strategy.md), [35](specs/35-agent-workflow.md)
- **Deliverables** tools/check_docs.py, tools/test_check_docs.py, state.md, reviewed Git tree
- **Effort** S · **Resources** D
- **Steps** Run positive and negative validation. Resolve cross-document drift. Update status and next task. Review staged files, commit and verify a clean checkout.
- **Accept** All P0 documentation checks pass and the local root commit resolves. No P1 code, remote or release tag exists.
- **Verify** Run the documented suites, check cached whitespace, inspect committed master digest, history and clean status.
- **Document** Record commands, limitations and owner review hold in state.md.

## P1 · Local environment

**Epic** · Measure the actual laptop and protect its resources before training.

### P1-M01 · Read-only inventory

#### P1-M01-T001 · Capture a read-only Windows inventory

Establish what the actual laptop exposes before selecting a runtime or workload.

- **Status** COMPLETED
- **Depends on** P0-M03-T002
- **Specifications** [03](specs/03-hardware-constraints.md), [26](specs/26-hardware-optimization.md), [27](specs/27-storage-management.md), [28](specs/28-testing-strategy.md), [30](specs/30-security-and-privacy.md)
- **Deliverables** scripts/inspect-host.ps1, tests/host/, docs/benchmarks/host-inventory.md
- **Effort** S · **Resources** W O
- **Steps** After owner review, implement a read-only probe with optional providers and a sanitized summary. Separate driver, toolkit, runtime and framework evidence. Include device selection and volume availability.
- **Accept** Report exact CPU, GPU and dedicated memory, RAM, free space, OS build and tool availability with units, timestamps and honest unknowns. No machine identifiers leave local storage.
- **Verify** Test missing sensors, two adapters, permission denial and redaction. Compare the real inventory with Windows and vendor displays.
- **Document** Update ledger environment and document discrepancies, with no benchmark claims.

#### P1-M01-T002 · Define the first resource profile

Convert inventory into conservative local reservations and a non-destructive storage layout.

- **Status** COMPLETED
- **Depends on** P1-M01-T001
- **Specifications** [03](specs/03-hardware-constraints.md), [26](specs/26-hardware-optimization.md), [27](specs/27-storage-management.md), [30](specs/30-security-and-privacy.md)
- **Deliverables** configs/hardware/, configs/local/ (ignored), tests/host/
- **Effort** S · **Resources** W
- **Steps** Select roots and device by reviewed aliases. Calculate per-volume headroom. Separate reserved data, cache and crash-recovery space.
- **Accept** The 300 GB plan reconciles against actual free bytes. Unsafe writes are denied without touching existing files.
- **Verify** Exercise low-space, missing-volume and concurrent reservation fixtures.
- **Document** Record units, thresholds and root-selection procedure in the setup guide.

### P1-M02 · Locked runtime and storage

#### P1-M02-T001 · Lock a minimal CPU runtime

Provide a reproducible Windows entry point before adding optional accelerator packages.

- **Status** COMPLETED
- **Depends on** P1-M01-T001
- **Specifications** [05](specs/05-technology-stack.md), [28](specs/28-testing-strategy.md), [31](specs/31-github-workflow.md)
- **Deliverables** pyproject.toml, uv.lock, src/synapse/core/, tests/core/, .github/workflows/
- **Effort** M · **Resources** W
- **Steps** Verify the selected x64 Python. Create a project environment, lock minimum dependencies, implement diagnostic CLI and add locked dependency, lint, types and test checks.
- **Accept** A clean locked install runs version, help and CPU diagnostics offline after provisioning. Missing optional groups produce clear messages.
- **Verify** Rebuild from the lock on Windows, run lint, types and unit tests, then deliberately change the manifest to trigger drift detection.
- **Document** Document exact setup, lock regeneration and removal.

#### P1-M02-T002 · Qualify PyTorch and CUDA

Determine whether an approved Windows wheel actually runs on the selected adapter.

- **Status** COMPLETED
- **Depends on** P1-M02-T001, P1-M01-T002
- **Specifications** [03](specs/03-hardware-constraints.md), [05](specs/05-technology-stack.md), [26](specs/26-hardware-optimization.md), [28](specs/28-testing-strategy.md)
- **Deliverables** pyproject.toml, uv.lock, src/synapse/monitoring/, tests/smoke/
- **Effort** M · **Resources** W G
- **Steps** Check the driver against current official wheel guidance. Lock an isolated CPU control and GPU profile. Verify allocation, arithmetic and a synthetic autograd step.
- **Accept** Record runtime, device, supported operations and finite CPU/GPU parity within a declared tolerance. Missing CUDA keeps GPU qualification open.
- **Verify** Test absent GPU, CPU-only build and real device. Confirm no game process or driver settings are modified.
- **Document** Publish sanitized compatibility results and fallback instructions.

### P1-M03 · Benchmark and diagnose

#### P1-M03-T001 · Benchmark and expose diagnostics

Select a safe starting workload from repeatable measurements.

- **Status** COMPLETED
- **Depends on** P1-M02-T002
- **Specifications** [03](specs/03-hardware-constraints.md), [26](specs/26-hardware-optimization.md), [27](specs/27-storage-management.md), [29](specs/29-evaluation-metrics.md)
- **Deliverables** src/synapse/monitoring/, scripts/bench/, configs/hardware/, docs/benchmarks/
- **Effort** M · **Resources** W G
- **Steps** Implement the fixed synthetic shape sweep, warm-up and sustained pass. Measure runtime, resources and pressure handling. Expose a machine-readable report.
- **Accept** A repeat run gives comparable units, configuration, variability and peaks. Chosen limits have measured headroom and bounded retry behavior.
- **Verify** Run the benchmark protocol, trigger simulated memory pressure, compare cold and warm runs and inspect sensor gaps.
- **Document** [Measurements and headroom](docs/benchmarks/phase-1.md), [selection decision](docs/devlogs/003-batch-size.md) and [setup tutorial](docs/tutorials/local-setup.md).

## P2 · Command center foundation

**Epic** · Close and reconnect a browser without disturbing a worker.

All four tasks passed on the [Phase 2 branch](https://github.com/sujal-suhaas/synapse/tree/feat/phase-2), separate from the public foundation. The [operating guide](docs/tutorials/command-center.md), [recovery case](docs/devlogs/004-command-center.md) and [Windows measurements](docs/benchmarks/phase-2.md) record the delivered scope. Follow the [responsiveness protocol](docs/benchmarks/console-protocol.md) to repeat the measurement.

### P2-M01 · Durable local service

#### P2-M01-T001 · Persist jobs and artifacts

Establish a recoverable coordinator with exclusive resource ownership.

- **Status** COMPLETED
- **Depends on** P1-M02-T001, P1-M01-T002
- **Specifications** [04](specs/04-system-architecture.md), [22](specs/22-backend-api.md), [23](specs/23-database-design.md), [27](specs/27-storage-management.md)
- **Deliverables** src/synapse/storage/, src/synapse/core/jobs/, tests/storage/
- **Effort** L · **Resources** C
- **Steps** Create versioned metadata migrations, reservations, receipts, event sequencing and a synthetic worker. Add backup and attempt fencing.
- **Accept** Exactly one owner can publish. A stopped worker is reconciled without losing committed events or duplicating reservations.
- **Verify** Run concurrent claims, migration rollback, interrupted writes and backup/restore tests on Windows.
- **Document** [Schema 1 and recovery playbook](docs/tutorials/job-recovery.md).

#### P2-M01-T002 · Expose loopback operations

Connect the coordinator to a typed, authenticated snapshot and event API.

- **Status** COMPLETED
- **Depends on** P2-M01-T001
- **Specifications** [22](specs/22-backend-api.md), [23](specs/23-database-design.md), [30](specs/30-security-and-privacy.md)
- **Deliverables** src/synapse/api/, tests/api/, docs/api/
- **Effort** M · **Resources** C
- **Steps** Implement local sessions, status, settings, job commands, logs and versioned stream. Add origin checks and payload limits.
- **Accept** Two clients converge, duplicate keys have one effect, unsupported operations are rejected and a closed browser leaves work active.
- **Verify** Test out-of-order delivery, expired cursor, malformed input, unauthorized origin, stale revision and coordinator restart.
- **Document** [Implemented protocol and errors](docs/api/local-v1.md), [generated contract](docs/api/v1.json).

### P2-M02 · First operating console

#### P2-M02-T001 · Build the accessible shell

Deliver navigable, truthful screens while job services mature.

- **Status** COMPLETED
- **Depends on** P1-M02-T001
- **Specifications** [20](specs/20-command-center.md), [21](specs/21-frontend-design.md), [28](specs/28-testing-strategy.md), [31](specs/31-github-workflow.md)
- **Deliverables** frontend/, .github/workflows/, tests/ui/
- **Effort** M · **Resources** C
- **Steps** Lock the frontend toolchain. Implement shell, routes, focus behavior, educational help and capability-aware empty states. Add lint, types, UI tests and build checks.
- **Accept** Keyboard navigation works at both laptop sizes. Missing data produces actions and explanations, with no fabricated metrics.
- **Verify** Exercise deep linking, contrast, zoom, reduced motion and a clean production build.
- **Document** Document tokens, navigation and component ownership.

#### P2-M02-T002 · Connect health, project and jobs

Let an operator diagnose the host and manage a real synthetic job through the browser.

- **Status** COMPLETED
- **Depends on** P2-M01-T002, P2-M02-T001
- **Specifications** [20](specs/20-command-center.md), [21](specs/21-frontend-design.md), [22](specs/22-backend-api.md), [26](specs/26-hardware-optimization.md), [27](specs/27-storage-management.md)
- **Deliverables** frontend/src/operations/, src/synapse/monitoring/, tests/integration/
- **Effort** L · **Resources** W
- **Steps** Connect Overview, Hardware, Storage, Settings and Project pages to bounded real data. Add stale indicators, event recovery and job controls.
- **Accept** A supported sensor is time-labelled, an unavailable sensor is explicit and a job survives tab closure. Tracker uses sanitized files only.
- **Verify** Run a real diagnostic, disconnect and reconnect, simulate a busy queue and measure interaction latency.
- **Document** Publish the first operator walkthrough and constraints.

## P3 · Demo intake

**Epic** · Admit only authorized, deduplicated source material.

Three required tasks passed on [feat/phase-3](https://github.com/sujal-suhaas/synapse/tree/feat/phase-3). The [operating guide](docs/tutorials/demo-intake.md) covers the local workflow. The [private check](docs/devlogs/005-demo-intake.md) confirmed reuse and recovery on one Mirage fixture. [Direct downloads](docs/tutorials/download-hltv.md) are in isolated testing. A separate [local replay command](docs/tutorials/local-replays.md) tested bounded RAR5 processing. The browser adapter remains disabled. This source has intake permission only.

### P3-M01 · Permission and import

#### P3-M01-T001 · Enforce source permissions

Keep provenance and eligibility attached to every input.

- **Status** COMPLETED
- **Depends on** P2-M01-T001
- **Specifications** [06](specs/06-data-acquisition.md), [23](specs/23-database-design.md), [30](specs/30-security-and-privacy.md), [33](specs/33-risk-assessment.md)
- **Deliverables** src/synapse/acquisition/rights/, tests/acquisition/
- **Effort** M · **Resources** C
- **Steps** Define source categories, scope, evidence references, expiry and withdrawal. Gate each downstream purpose.
- **Accept** Unknown, expired or revoked grants cannot enter processing. A duplicate retains separate provenance without permission escalation.
- **Verify** Run synthetic allowed, denied and mixed-grant cases including withdrawal after manifest creation.
- **Document** Record the rights review checklist and field dictionary.

#### P3-M01-T002 · Import local files safely

Build resumable, bounded ingestion for single, batch, folder and ZIP sources.

- **Status** COMPLETED
- **Depends on** P3-M01-T001, P2-M01-T002
- **Specifications** [06](specs/06-data-acquisition.md), [07](specs/07-demo-parsing.md), [27](specs/27-storage-management.md), [30](specs/30-security-and-privacy.md)
- **Deliverables** src/synapse/acquisition/, tests/acquisition/, src/synapse/api/
- **Effort** L · **Resources** C
- **Steps** Validate scoped handles, content and byte budgets. Stream to staging. Deduplicate and register candidate metadata. Persist per-item retry progress.
- **Accept** Synthetic candidates survive interruption. Invalid, enormous, linked and duplicate entries are isolated. Header checks never grant training eligibility.
- **Verify** Test traversal, locked files, expansion limits, hash races, cancellation and retry with synthetic bytes.
- **Document** Describe supported formats, quarantine and recovery.

#### P3-M01-T003 · Assess optional source adapters

The [local RAR5 profile](docs/tutorials/local-replays.md) passed private intake. [Direct transfer](docs/tutorials/download-hltv.md) has offline tests only. Live provider delivery remains unverified and outside this pilot.

- **Status** COMPLETED
- **Depends on** P3-M01-T002
- **Specifications** [06](specs/06-data-acquisition.md), [30](specs/30-security-and-privacy.md), [33](specs/33-risk-assessment.md)
- **Deliverables** src/synapse/acquisition/adapters/, tests/acquisition/, docs/research/
- **Effort** M · **Resources** C O
- **Steps** Review reader licensing and source-specific consent. Implement only an approved bounded adapter. Keep default network access disabled.
- **Accept** Supported adapters enforce the same limits as local ZIP. Unapproved adapters remain disabled with a clear reason.
- **Verify** Test local fixtures, denied hosts, redirect boundaries, timeouts and cancellation without contacting restricted providers.
- **Document** Record approval basis and per-adapter limitations.

### P3-M02 · Registry and intake UI

#### P3-M02-T001 · Operate the registry

Make ingestion evidence visible and review one eligible file.

- **Status** COMPLETED
- **Depends on** P3-M01-T002, P2-M02-T002
- **Specifications** [06](specs/06-data-acquisition.md), [20](specs/20-command-center.md), [22](specs/22-backend-api.md), [23](specs/23-database-design.md)
- **Deliverables** frontend/src/datasets/, src/synapse/storage/, tests/integration/
- **Effort** M · **Resources** C R
- **Steps** Add source selection, rights review, queue, progress, duplicate report, retry and search. Register one authorized Mirage candidate with a private evidence reference.
- **Accept** One verified local import shows bytes, provenance, digest, metadata gaps and status. A repeated copy adds no second content item.
- **Verify** Exercise the complete UI on synthetic cases then one cleared demo. Verify original bytes remain unchanged.
- **Document** Record real intake measurements privately and sanitized findings in the journal.

## P4 · Demo parsing and visualization

**Epic** · Inspect a trusted trajectory before treating it as evidence.

The [generated grid](docs/tutorials/calibration.md) passed calibration. A [private comparison](docs/experiments/mirage-pilot.md) verified two builds and one training preview within [ADR-013](docs/decisions/ADR-013-private-pilot.md).

### P4-M01 · Field reliability

#### P4-M01-T001 · Select a parser profile

Find which recorded fields and timing survive a real build.

- **Status** COMPLETED
- **Depends on** P3-M02-T001
- **Specifications** [07](specs/07-demo-parsing.md), [09](specs/09-feature-engineering.md), [26](specs/26-hardware-optimization.md), [29](specs/29-evaluation-metrics.md)
- **Deliverables** src/synapse/parsing/adapters/, tests/parsing/, docs/research/
- **Effort** M · **Resources** W R
- **Steps** Compare two adapters on identical content and requested columns. Examine one round independently. Record provenance, timebase, gaps and performance.
- **Accept** The chosen profile has an auditable tick-to-time conversion, measured disagreement and documented unsupported fields. Block on unresolved core timing.
- **Verify** Cross-check round boundaries, roster, event order, sampled positions and units. Measure peak memory and elapsed time.
- **Document** Write the parser decision and per-build coverage report.

#### P4-M01-T002 · Publish normalized replay tables

Turn trusted parser output into stable, reviewable segments.

- **Status** COMPLETED
- **Depends on** P4-M01-T001
- **Specifications** [07](specs/07-demo-parsing.md), [08](specs/08-dataset-engineering.md), [23](specs/23-database-design.md), [28](specs/28-testing-strategy.md)
- **Deliverables** src/synapse/parsing/, src/synapse/preprocessing/, tests/parsing/
- **Effort** L · **Resources** C R
- **Steps** Build match, player and event tables, stable IDs, masks and contiguous life segments. Register versioned outputs and quality reports.
- **Accept** Repeated processing preserves normalized keys. Invalid ranges, resets and missing fields have counts and reasons.
- **Verify** Test truncated files, reconnects, side changes, simultaneous events, invalid time and manual real-round checks.
- **Document** Publish schema lineage and quality rules.

### P4-M02 · Coordinate review

#### P4-M02-T001 · Validate spatial transforms

Make positions inspectable without licensed imagery.

- **Status** COMPLETED
- **Depends on** P2-M02-T002
- **Specifications** [16](specs/16-map-intelligence.md), [21](specs/21-frontend-design.md), [28](specs/28-testing-strategy.md)
- **Deliverables** src/synapse/spatial/, frontend/src/maps/, tests/spatial/
- **Effort** M · **Resources** C
- **Steps** Define coordinate profiles, forward/inverse transforms, zoom, floor filtering and occupancy binning. Build a synthetic coordinate grid.
- **Accept** Corners, orientation and known distances round-trip within the specified tolerance. Missing imagery works by design.
- **Verify** Test cardinal movement, floor overlap, discontinuities and conservation of dwell time.
- **Document** Add a coordinate calibration guide.

#### P4-M02-T002 · Review a professional replay

Connect real trajectories to a scrubber, heatmap and matched player comparison.

- **Status** COMPLETED
- **Depends on** P4-M01-T002, P4-M02-T001
- **Specifications** [07](specs/07-demo-parsing.md), [16](specs/16-map-intelligence.md), [20](specs/20-command-center.md), [21](specs/21-frontend-design.md)
- **Deliverables** frontend/src/maps/, frontend/src/players/, src/synapse/api/, tests/ui/
- **Effort** L · **Resources** W R
- **Steps** Connect timeline and layer toggles. Add player filters and contextual distributions. Check real calibration and sampled events.
- **Accept** A reviewer can inspect a round, compare matched denominators and distinguish recorded, derived and unknown fields.
- **Verify** Check a permitted round against raw audit rows, playback speed, frame stepping, filters, keyboard access and memory under scrubbing.
- **Document** Document verified map support and remaining ambiguity.

## P5 · Dataset engineering

**Epic** · Turn match histories into bounded, auditable examples.

The [private pilot](docs/experiments/mirage-pilot.md) passed the 3/1/1 split, causal window, recovery and repeat-build checks. Follow the [review guide](docs/tutorials/private-pilot.md) on the authorized host. Verify [launcher recovery](docs/troubleshooting/README.md) separately from missing data.

### P5-M01 · Grouped causal examples

#### P5-M01-T001 · Freeze match partitions

Prevent alternate recordings and related windows crossing evaluation boundaries.

- **Status** COMPLETED
- **Depends on** P3-M01-T001, P2-M01-T001
- **Specifications** [06](specs/06-data-acquisition.md), [08](specs/08-dataset-engineering.md), [23](specs/23-database-design.md), [29](specs/29-evaluation-metrics.md)
- **Deliverables** src/synapse/datasets/splits/, tests/datasets/
- **Effort** S · **Resources** C
- **Steps** Group canonical matches and uncertain duplicates. Restrict previously inspected groups to training or exclude them. Assign deterministic partitions before windowing. Store group membership, seed and checksums.
- **Accept** Five groups yield 3/1/1. Larger cohorts apply the declared rounding policy. Ambiguous overlaps cannot be frozen.
- **Verify** Shuffle file order, add a duplicate and inspect repeated membership and group disjointness.
- **Document** Document the grouping key, split algorithm and holdout retirement.

#### P5-M01-T002 · Construct causal channels and targets

Create the versioned observation builder and isolated half-second labels.

- **Status** COMPLETED
- **Depends on** P5-M01-T001, P4-M01-T002
- **Specifications** [07](specs/07-demo-parsing.md), [08](specs/08-dataset-engineering.md), [09](specs/09-feature-engineering.md), [10](specs/10-neural-network-architecture.md)
- **Deliverables** src/synapse/features/, src/synapse/datasets/windows/, tests/features/
- **Effort** L · **Resources** C R
- **Steps** Calibrate sample grid, segment life histories, compute masks and train-only statistics. Build labels in a separate reader.
- **Accept** Every scored anchor has 32 causal slots and recorded endpoints exactly 500,000 µs apart. Past-valid teaching anchors may lack a future label. No sequence crosses an invalid boundary.
- **Verify** Run future mutation, withheld extrema, stationary, wrap, gap, chunk edge and deliberately leaked-column tests.
- **Document** Publish feature order, units, exclusions and observability caveats.

#### P5-M01-T003 · Stream repeatable shards

Keep dataset size independent of working memory and preserve anchor identity.

- **Status** COMPLETED
- **Depends on** P5-M01-T002
- **Specifications** [08](specs/08-dataset-engineering.md), [23](specs/23-database-design.md), [26](specs/26-hardware-optimization.md), [27](specs/27-storage-management.md)
- **Deliverables** src/synapse/datasets/, configs/datasets/, tests/datasets/
- **Effort** M · **Resources** W
- **Steps** Write scoped Parquet partitions, lazy anchor indexes and integrity manifests. Add progress, restart and dataset inspection.
- **Accept** Bounded loader and direct reference yield the same eligible keys and values. Corrupt shards block use without losing originals.
- **Verify** Sweep row-group sizes and prefetch, interrupt and retry publication, modify a synthetic digest and verify rejection.
- **Document** Record throughput, peak RAM and bytes per group.

### P5-M02 · Frozen five-match pilot

#### P5-M02-T001 · Seal the Mirage pilot

Collect five independent, explicitly cleared professional match groups.

- **Status** COMPLETED
- **Depends on** P5-M01-T003, P4-M02-T002
- **Specifications** [06](specs/06-data-acquisition.md), [08](specs/08-dataset-engineering.md), [09](specs/09-feature-engineering.md), [20](specs/20-command-center.md), [27](specs/27-storage-management.md), [29](specs/29-evaluation-metrics.md)
- **Deliverables** src/synapse/datasets/, frontend/src/datasets/, docs/experiments/
- **Effort** M · **Resources** W F
- **Steps** Review permissions and observed storage. Freeze assignments, build the dataset and inspect distributions and exclusions without examining test outcomes.
- **Accept** One immutable digest, five independent groups, 3/1/1 membership and zero leakage failures. Quality and selection limitations are visible.
- **Verify** Verify full lineage, duplicate detection, mask rates, train-only normalization and manifest reconstruction on a second pass.
- **Document** Log a sanitized cohort report and private references.

## P6 · First neural network

**Epic** · Compare forecasts and recover a real interrupted run.

The [private comparison](docs/experiments/movement-review.md) was scored once. Recovery was verified across fresh processes on both architectures. A full Windows reboot remains untested under the feasibility clause in [25](specs/25-model-management.md).

See [the fixed protocol](docs/experiments/phase-6.md), [operator guide](docs/tutorials/forecasting.md) and [recovery decision](docs/decisions/ADR-014-movement.md).

### P6-M01 · Controls and trainers

#### P6-M01-T001 · Establish movement controls

Provide a simple reference that a neural model must earn its way past.

- **Status** COMPLETED
- **Depends on** P5-M02-T001
- **Specifications** [10](specs/10-neural-network-architecture.md), [24](specs/24-experiment-management.md), [29](specs/29-evaluation-metrics.md)
- **Deliverables** src/synapse/evaluation/, tests/evaluation/, docs/experiments/
- **Effort** M · **Resources** C F
- **Steps** Predeclare the comparison. Implement stationary, constant velocity and training-fitted linear predictors with independent metrics and anchor checks.
- **Accept** Analytic cases agree and all three controls produce validation predictions on identical keys without opening test labels.
- **Verify** Check straight motion, turns, rank deficiency, known 3–4–5 error and duplicated windows.
- **Document** Record the baseline protocol, seeds and validation evidence.

#### P6-M01-T002 · Train a small feedforward reference

Verify that supervised optimization, storage and monitoring work before recurrence.

- **Status** COMPLETED
- **Depends on** P6-M01-T001, P1-M03-T001
- **Specifications** [10](specs/10-neural-network-architecture.md), [24](specs/24-experiment-management.md), [26](specs/26-hardware-optimization.md), [28](specs/28-testing-strategy.md)
- **Deliverables** src/synapse/models/, src/synapse/imitation/, configs/training/, tests/ml/, .github/workflows/
- **Effort** L · **Resources** W G F
- **Steps** Build the flattened model, deterministic CPU smoke path, loss and metric logging. Run tiny overfit, then bounded training and validation within the profile.
- **Accept** Inputs, targets, outputs and finite gradients pass. Tiny deterministic loss falls by a predeclared amount. Validation records actual throughput and resource peaks.
- **Verify** Run synthetic CPU CI, real hardware parity, invalid-shape and NaN tests, then inspect validation errors and stop conditions.
- **Document** Document the trainer contract and reference run.

#### P6-M01-T003 · Evaluate a short-history GRU

Test if temporal memory adds useful signal under the same protocol.

- **Status** COMPLETED
- **Depends on** P6-M01-T002
- **Specifications** [09](specs/09-feature-engineering.md), [10](specs/10-neural-network-architecture.md), [11](specs/11-imitation-learning.md), [26](specs/26-hardware-optimization.md), [29](specs/29-evaluation-metrics.md)
- **Deliverables** src/synapse/models/, configs/models/, tests/ml/
- **Effort** M · **Resources** W G F
- **Steps** Implement the audited shape chain and explicit dropout. Reset state per window. Compare fixed-seed validation with controls.
- **Accept** Parameter count agrees with the formula, predictions are independent of preceding batches, early stopping and per-epoch metrics are traceable.
- **Verify** Check finite gradients, batch-one, state reset, precision parity and memory headroom. Compare paired validation anchors.
- **Document** Record gains, regressions and operating cost.

### P6-M02 · Recovery and held-out report

#### P6-M02-T001 · Prove checkpoint recovery

Allow safe interruption before relying on longer runs.

- **Status** COMPLETED
- **Depends on** P6-M01-T002, P2-M01-T002
- **Specifications** [22](specs/22-backend-api.md), [23](specs/23-database-design.md), [24](specs/24-experiment-management.md), [25](specs/25-model-management.md), [26](specs/26-hardware-optimization.md)
- **Deliverables** src/synapse/storage/checkpoints/, src/synapse/imitation/, tests/recovery/
- **Effort** L · **Resources** W G
- **Steps** Persist complete optimizer-boundary state and publish verified pointers. Add pause, resume, manual save, retention and bounded failure paths.
- **Accept** A restart resumes the next sample within declared tolerances. Damaged newest state never destroys the last good copy.
- **Verify** Test deterministic CPU continuation, restore after four non-improving epochs with patience five, true machine restart, GPU tolerance, partial file, full disk, stale process and incompatible version. Repeat against each model before final scoring.
- **Document** Publish exact recovery limits and operator steps.

#### P6-M02-T002 · Score the sealed comparison

Answer the first question with a reproducible report and inspectable errors.

- **Status** COMPLETED
- **Depends on** P6-M01-T003, P6-M02-T001
- **Specifications** [10](specs/10-neural-network-architecture.md), [16](specs/16-map-intelligence.md), [24](specs/24-experiment-management.md), [25](specs/25-model-management.md), [29](specs/29-evaluation-metrics.md)
- **Deliverables** src/synapse/evaluation/, frontend/src/predictions/, docs/experiments/
- **Effort** M · **Resources** W G F
- **Steps** Verify recovery for the GRU. Freeze choices and predictions, unlock the sealed test once, compute metrics and draw observed versus predicted endpoints.
- **Accept** Five predictors have identical support, primary and tail errors, per-slice coverage and cost. Any negative result is reported with pilot limits.
- **Verify** Recompute scores independently from frozen predictions. Inspect an endpoint, label timing and a failure example. Verify absence of post-test selection.
- **Document** Publish the sanitized report and first learning journal entry.

## P7 · Training command center

**Epic** · Operate training and explain a single error from the interface.

See the [operator procedure](docs/tutorials/training.md), [decision](docs/decisions/ADR-015-training.md) and [verification](docs/devlogs/011-training.md) for the bounded CPU profile.

### P7-M01 · Run controls and lineage

#### P7-M01-T001 · Operate a training run

Make configuration, resource checks and recovery available without editing Python.

- **Status** COMPLETED
- **Depends on** P6-M02-T001, P2-M02-T002
- **Specifications** [20](specs/20-command-center.md), [21](specs/21-frontend-design.md), [22](specs/22-backend-api.md), [24](specs/24-experiment-management.md), [25](specs/25-model-management.md)
- **Deliverables** frontend/src/training/, src/synapse/api/, tests/ui/
- **Effort** L · **Resources** W
- **Steps** Build beginner and advanced drafts, effective-setting diff, estimates, confirmation, monitor and recovery controls.
- **Accept** Start, pause, resume, save, evaluate, duplicate and graceful stop reflect durable state. A retry cannot launch duplicate work.
- **Verify** Run browser workflows against a real local small trainer, including reconnection, stale settings, failed pause and low space.
- **Document** Publish control semantics and troubleshooting.

#### P7-M01-T002 · Compare experiments and manage versions

Tie run history to verified models and rollback.

- **Status** COMPLETED
- **Depends on** P7-M01-T001, P6-M02-T002
- **Specifications** [20](specs/20-command-center.md), [23](specs/23-database-design.md), [24](specs/24-experiment-management.md), [25](specs/25-model-management.md)
- **Deliverables** frontend/src/models/, frontend/src/experiments/, src/synapse/api/
- **Effort** M · **Resources** C
- **Steps** Connect search, configuration diffs, aligned curves, model compatibility, export preview and reversible promotion.
- **Accept** Incompatible comparisons are labelled. Every version traces to a run. Rollback preserves model bytes and history.
- **Verify** Test mismatched datasets, missing checkpoint, protected deletion, duplicate export, archive restore and failed promotion.
- **Document** Document compatibility and redaction.

### P7-M02 · Model inspection and explanation

#### P7-M02-T001 · Explain the network from metadata

Teach shapes, layers and gradients without inventing neuron behavior.

- **Status** COMPLETED
- **Depends on** P6-M01-T003, P2-M02-T002
- **Specifications** [10](specs/10-neural-network-architecture.md), [20](specs/20-command-center.md), [21](specs/21-frontend-design.md), [26](specs/26-hardware-optimization.md)
- **Deliverables** frontend/src/inspector/, src/synapse/monitoring/, tests/ui/
- **Effort** M · **Resources** W
- **Steps** Build a schema-limited architecture editor and a read-only graph from actual model metadata. Sample bounded distributions only when enabled.
- **Accept** Shape incompatibility prevents a launch. Each layer has an accessible explanation and real counts. Unsupported measurements show a reason.
- **Verify** Cross-check actual layer shapes, parameter totals, keyboard selection, sampling overhead and unsubscribed operation.
- **Document** Publish measurement and sensitivity caveats.

#### P7-M02-T002 · Reveal individual prediction errors

Connect education, forecast comparison and model versioning in one workflow.

- **Status** COMPLETED
- **Depends on** P7-M01-T002, P7-M02-T001
- **Specifications** [16](specs/16-map-intelligence.md), [20](specs/20-command-center.md), [21](specs/21-frontend-design.md), [22](specs/22-backend-api.md), [29](specs/29-evaluation-metrics.md)
- **Deliverables** frontend/src/predictions/, src/synapse/evaluation/, tests/ui/
- **Effort** M · **Resources** C F
- **Steps** Select eligible context, hide future, commit forecasts, reveal actual movement and compare layer details across versions.
- **Accept** No future value reaches the preview client before reveal. Time changes clear stale predictions and maintain provenance.
- **Verify** Inspect response shapes and a withheld trace, keyboard step, reconnect, matched scores and no-label cases.
- **Document** Publish a measured example only with clearance.

## P8 · Advanced imitation

**Epic** · Evaluate another behavior only when its labels support the claim.

### P8-M01 · Data expansion and label quality

#### P8-M01-T001 · Review expansion and labels

Determine which additional behaviors are reliably observed.

- **Status** COMPLETED
- **Depends on** P6-M02-T002
- **Specifications** [06](specs/06-data-acquisition.md), [07](specs/07-demo-parsing.md), [11](specs/11-imitation-learning.md), [27](specs/27-storage-management.md)
- **Deliverables** src/synapse/datasets/, configs/datasets/, docs/research/
- **Effort** M · **Resources** W F O
- **Steps** Recheck rights and per-group cost before the next cohort. Sample candidate actions and compare annotation or event agreement.
- **Accept** Provide defensible reliability gates, ambiguities and stage capacity. Unreliable targets are excluded even if the cohort grows.
- **Verify** Audit sampled labels across roles and versions, independent matches, exclusion bias and projected disk use.
- **Document** Report cohort and label decisions including denied expansions.

#### P8-M01-T002 · Add one verified behavior head

Measure additional supervision without changing the reference cohort.

- **Status** COMPLETED
- **Depends on** P8-M01-T001
- **Specifications** [09](specs/09-feature-engineering.md), [10](specs/10-neural-network-architecture.md), [11](specs/11-imitation-learning.md), [29](specs/29-evaluation-metrics.md)
- **Deliverables** src/synapse/imitation/, src/synapse/models/, tests/ml/
- **Effort** M · **Resources** W G F
- **Steps** Choose one reliable target, define loss and mask, fit a simple control and compare a separate versus shared head.
- **Accept** Per-target support, calibration or error, movement regression and costs are reported on identical eligible splits.
- **Verify** Check missing labels, imbalance, masked gradients, future independence and held-out behavior.
- **Document** File a report with one declared architectural change.

### P8-M02 · Comparable behavior experiments

#### P8-M02-T001 · Test specialization or longer memory

Investigate a measured P6 or P8 failure with one competing design.

- **Status** COMPLETED
- **Depends on** P8-M01-T002
- **Specifications** [10](specs/10-neural-network-architecture.md), [11](specs/11-imitation-learning.md), [18](specs/18-agent-intelligence.md), [24](specs/24-experiment-management.md), [34](specs/34-future-expansion.md)
- **Deliverables** configs/models/, src/synapse/imitation/, docs/experiments/
- **Effort** L · **Resources** W G F
- **Steps** Choose a specialist, LSTM or causal attention ablation from evidence. Freeze control budget. Evaluate across groups and memory limits.
- **Accept** One interpretable comparison with unrelated changes held fixed and explicit reasons to retain or retire the candidate.
- **Verify** Repeat multiple seeds, inspect role leakage and bound latency and memory.
- **Document** Log a decision and limitations even when the reference wins.

## P9 · Original simulation

**Epic** · Create a controlled environment where a policy can make mistakes.

See [relay operation](docs/tutorials/simulation.md), [the physics decision](docs/decisions/ADR-017-relay.md) and [measured throughput](docs/benchmarks/relay.md).

### P9-M01 · Deterministic mechanics

#### P9-M01-T001 · Build a deterministic original world

Make navigation learnable and testable without model or game dependencies.

- **Status** COMPLETED
- **Depends on** P1-M02-T001
- **Specifications** [17](specs/17-simulation-engine.md), [28](specs/28-testing-strategy.md), [30](specs/30-security-and-privacy.md)
- **Deliverables** src/synapse/simulation/world/, configs/simulation/, tests/simulation/
- **Effort** L · **Resources** C
- **Steps** Define original layouts and seeds. Implement fixed-step movement, acceleration, collision, goal, timer and serialized actions.
- **Accept** An action trace recreates the same state digests on a fixed platform. No illegal overlap or unbounded speed.
- **Verify** Test high speed, narrow gaps, corners, invalid spawns, reset and replay after serialization.
- **Document** Document units, ordering and reproducibility scope.

#### P9-M01-T002 · Expose partial observations and objectives

Provide a verified single-agent interface with scripted opponents.

- **Status** COMPLETED
- **Depends on** P9-M01-T001
- **Specifications** [12](specs/12-reinforcement-learning.md), [17](specs/17-simulation-engine.md), [18](specs/18-agent-intelligence.md)
- **Deliverables** src/synapse/simulation/env/, tests/simulation/
- **Effort** L · **Resources** C
- **Steps** Implement reset/step, action limits, sight masks, finite health and ammunition, objectives, scripted controls and audit-only truth.
- **Accept** Valid observations never expose invisible entities. Terminal and truncated episodes are distinguished, bounded and replayable.
- **Verify** Run the environment checker, scripted wins and losses, hidden-state mutation, invalid actions and timeout scenarios.
- **Document** Publish the observation/action schema.

### P9-M02 · Interactive lab and throughput

#### P9-M02-T001 · Inspect and benchmark simulations

Measure interaction speed and make episode mistakes observable.

- **Status** COMPLETED
- **Depends on** P9-M01-T002, P2-M02-T002, P1-M03-T001
- **Specifications** [17](specs/17-simulation-engine.md), [20](specs/20-command-center.md), [21](specs/21-frontend-design.md), [26](specs/26-hardware-optimization.md)
- **Deliverables** frontend/src/simulation/, src/synapse/api/, scripts/bench/
- **Effort** L · **Resources** W
- **Steps** Add lab playback, step, headless, observation overlay and recorded episode review. Sweep feasible parallel counts.
- **Accept** Headless and rendered traces match and a bounded stable worker count is selected from measured results.
- **Verify** Run 1, 2, 4, 8 and conditionally 16 workers. Test slow clients, reset and replay mismatch detection.
- **Document** Record measured tradeoffs and document playback.

## P10 · Reinforcement learning

**Epic** · Separate reward optimization from task improvement.

See the [registered comparison and gate results](docs/experiments/relay-policy.md). Completion records the evaluation. Level 1 remains unpassed.

### P10-M01 · Reward audit and PPO

#### P10-M01-T001 · Audit a configurable reward engine

Ensure rewards describe the intended task and expose incentives to exploit it.

- **Status** COMPLETED
- **Depends on** P9-M01-T002
- **Specifications** [12](specs/12-reinforcement-learning.md), [13](specs/13-curriculum-learning.md), [17](specs/17-simulation-engine.md)
- **Deliverables** src/synapse/reinforcement/rewards/, configs/reinforcement/, tests/rewards/
- **Effort** M · **Resources** C
- **Steps** Implement component events with unique attribution, immutable per-run settings and an outcome-only comparison.
- **Accept** Component sums reconcile exactly. No repeated terminal bonus, friendly-fire gain or credit for ineffective damage.
- **Verify** Use hand-computed episodes, inactivity, loops, farming, teammate harm and objective-abandonment traces.
- **Document** Record weight semantics and abuse cases.

#### P10-M01-T002 · Run a bounded PPO baseline

Train and recover a small simulated agent with an independent score.

- **Status** COMPLETED
- **Depends on** P10-M01-T001, P9-M02-T001, P6-M02-T001
- **Specifications** [12](specs/12-reinforcement-learning.md), [17](specs/17-simulation-engine.md), [24](specs/24-experiment-management.md), [25](specs/25-model-management.md), [26](specs/26-hardware-optimization.md)
- **Deliverables** src/synapse/reinforcement/ppo/, frontend/src/simulation/, tests/rl/
- **Effort** L · **Resources** W
- **Steps** Start with CPU PPO. Validate rollout arithmetic, immutable reward controls, reset masks and update-boundary snapshots. Monitor training and task success.
- **Accept** A bounded run emits all required metrics, finite updates, a verified restart and disjoint evaluation episodes.
- **Verify** Check a short known return, termination, truncation, corrupt resume and policy evaluation on frozen scripts.
- **Document** Report throughput, reward versus success and failure cases.

### P10-M02 · Comparison and progression

#### P10-M02-T001 · Compare cloning, PPO and warm starts

Test whether demonstrations improve interaction efficiency.

- **Status** COMPLETED
- **Depends on** P10-M01-T002, P6-M02-T002
- **Specifications** [11](specs/11-imitation-learning.md), [12](specs/12-reinforcement-learning.md), [18](specs/18-agent-intelligence.md), [29](specs/29-evaluation-metrics.md)
- **Deliverables** src/synapse/reinforcement/transfer/, docs/experiments/, tests/rl/
- **Effort** L · **Resources** W
- **Steps** Audit action and observation compatibility. Collect simulator demonstrations as needed. Run A/B/C controls under comparable budgets.
- **Accept** Report each arm, effective pretraining cost, interactions, held-out objective score and uncertainty. No unsupported weight transfer.
- **Verify** Inject incompatible schemas, run paired seed panels and audit selection and interaction accounting.
- **Document** Publish a treatment table and transfer limitations.

#### P10-M02-T002 · Gate the first eight levels

Make progression measurable and preserve earlier skills.

- **Status** COMPLETED
- **Depends on** P10-M01-T002
- **Specifications** [12](specs/12-reinforcement-learning.md), [13](specs/13-curriculum-learning.md), [20](specs/20-command-center.md)
- **Deliverables** src/synapse/reinforcement/curriculum/, frontend/src/simulation/, tests/rl/
- **Effort** L · **Resources** W
- **Steps** Create levels 1–8, holdout panels, override records, retention checks and resettable progression.
- **Accept** Verified passes alone auto-advance. Manual changes are marked. Failed or missing evidence and forgetting halt progression.
- **Verify** Test boundary scores, missing observations, retained-skill regressions, restart and real panel evaluation.
- **Document** Report highest evidenced level, even if no level passes.

## P11 · Self-play

**Epic** · Compare generations against stable, diverse opposition.

See the [paired tournament](docs/experiments/meridian.md) and [arena walkthrough](docs/tutorials/arena.md).

### P11-M01 · Local opponent population

#### P11-M01-T001 · Train against a frozen opponent pool

Support reproducible training against diverse, bounded opponents.

- **Status** COMPLETED
- **Depends on** P10-M01-T002, P7-M01-T002
- **Specifications** [14](specs/14-self-play.md), [25](specs/25-model-management.md), [27](specs/27-storage-management.md)
- **Deliverables** src/synapse/selfplay/population/, src/synapse/selfplay/training/, tests/selfplay/
- **Effort** L · **Resources** W
- **Steps** Register compatible snapshots, scripts and randomized opponents. Keep evaluation opponents and draws separate. Persist seeds, sample weights and cursor. Run a bounded training round against frozen policies and freeze a new candidate generation.
- **Accept** Repeated draws match for the same pool version and seed. Only the learner is updated. Opponent digests stay fixed and a new generation is recoverable.
- **Verify** Check empirical frequencies, empty and incompatible pools, protected pins and storage limits. Interrupt and restore a round and verify opponent immutability and evaluation isolation.
- **Document** Publish the sampling, update and retention policy plus measured contributions by opponent bucket.

#### P11-M01-T002 · Score a paired tournament

Detect cycling or collapse that a single rating can conceal.

- **Status** COMPLETED
- **Depends on** P11-M01-T001
- **Specifications** [13](specs/13-curriculum-learning.md), [14](specs/14-self-play.md), [29](specs/29-evaluation-metrics.md)
- **Deliverables** src/synapse/selfplay/league/, tests/selfplay/
- **Effort** L · **Resources** W
- **Steps** Schedule side swaps, record outcomes, update deterministic ratings and compute pairwise score bounds and diversity.
- **Accept** A tournament replays from immutable inputs. Duplicated receipts do not affect counts. Cyclic dominance is visible.
- **Verify** Use known equal-rating, draw and rock-paper-scissors outcomes, then a bounded real simulator panel.
- **Document** Report per-opponent support and uncertainty.

### P11-M02 · Promotion and replay

#### P11-M02-T001 · Watch and reverse promotions

Make the policy lineage understandable through the arena.

- **Status** COMPLETED
- **Depends on** P11-M01-T002, P10-M02-T002
- **Specifications** [14](specs/14-self-play.md), [20](specs/20-command-center.md), [25](specs/25-model-management.md)
- **Deliverables** frontend/src/arena/, src/synapse/api/, tests/integration/
- **Effort** M · **Resources** W
- **Steps** Add match replay, generation comparisons, promotion gates and explicit rollback. Recheck prior skills before a pointer change.
- **Accept** The displayed evidence reproduces each decision and an interrupted promotion leaves one valid champion.
- **Verify** Test failed retention, inadequate samples, restart races, historical playback and rollback.
- **Document** Record an arena walkthrough and generation report.

## P12 · Computer vision

**Epic** · Measure what an authorized viewpoint adds. [Practice, consent and offline clips](docs/tutorials/vision.md) and [Beacon results](docs/experiments/beacon.md) cover the generated domain. The separate private replay reconstruction check passed. Its training loss cannot be compared with generated classification accuracy.

### P12-M01 · Consenting data and alignment

#### P12-M01-T001 · Qualify consent-bound recording

Allow authorized personal sessions without collecting unrelated content.

- **Status** COMPLETED
- **Depends on** P6-M02-T002, P2-M02-T002
- **Specifications** [15](specs/15-computer-vision.md), [20](specs/20-command-center.md), [27](specs/27-storage-management.md), [30](specs/30-security-and-privacy.md)
- **Deliverables** src/synapse/vision/capture/, frontend/src/datasets/, tests/privacy/
- **Effort** L · **Resources** W O V
- **Steps** Review provider rights and recording method. Implement source preview, explicit controls, voluntary scoped labels, consent ledger and automatic stop on uncertainty.
- **Accept** Only the selected permitted source is recorded after explicit start. Focus loss and withdrawal stop capture and block downstream use.
- **Verify** Test synthetic window replacement, consent denial and unrelated text exclusion before a real approved short session.
- **Document** Document controls, exclusions and retention.

#### P12-M01-T002 · Audit aligned visual labels

Create clock-aware, domain-separated visual data with traceable validity.

- **Status** COMPLETED
- **Depends on** P12-M01-T001
- **Specifications** [08](specs/08-dataset-engineering.md), [09](specs/09-feature-engineering.md), [15](specs/15-computer-vision.md), [30](specs/30-security-and-privacy.md)
- **Deliverables** src/synapse/vision/alignment/, tests/vision/
- **Effort** M · **Resources** W V
- **Steps** Calibrate clocks, exclude privileged overlays, mask uncertain labels and split by session before generating frame indexes.
- **Accept** The declared timing bound holds on independent anchors and no related session spans splits. Invalid samples retain reasons.
- **Verify** Test drift, frame gaps, duplicate presentation times, spectator overlays, revoked sessions and cold reconstruction.
- **Document** Publish aggregate alignment and coverage findings.

### P12-M02 · Perception and fusion

#### P12-M02-T001 · Benchmark perception independently

Select a compact encoder from measured quality and latency.

- **Status** COMPLETED
- **Depends on** P12-M01-T002, P1-M03-T001
- **Specifications** [15](specs/15-computer-vision.md), [26](specs/26-hardware-optimization.md), [29](specs/29-evaluation-metrics.md)
- **Deliverables** src/synapse/vision/encoders/, configs/models/, tests/vision/
- **Effort** L · **Resources** W G V
- **Steps** Compare lightweight CNN and matched backbones at staged resolutions. Evaluate frozen features, cached storage and batch-one latency.
- **Accept** Report held-out metrics by class, preprocessing time, peak RAM/VRAM and cache invalidation. No private frames appear in public results.
- **Verify** Check class balance, alignment sensitivity, frame skipping, digest changes, throughput and device fallback.
- **Document** Record a resource-quality comparison. Track the private replay reconstruction smoke test separately under this task. It cannot supply aligned action labels.

#### P12-M02-T002 · Measure multimodal and personal transfer

Determine whether visual history or optional personal data adds value.

- **Status** COMPLETED
- **Depends on** P12-M02-T001, P8-M01-T002
- **Specifications** [11](specs/11-imitation-learning.md), [15](specs/15-computer-vision.md), [18](specs/18-agent-intelligence.md), [24](specs/24-experiment-management.md)
- **Deliverables** src/synapse/models/fusion/, docs/experiments/, tests/vision/
- **Effort** L · **Resources** W G V F
- **Steps** Compare frozen visual features with structured and time-only controls on compatible labels. Run a separate personal-versus-pooled mixture study only with explicit opt-in. Otherwise record that it was omitted and make no personal-learning claim.
- **Accept** Each domain has its own support, effective mix and score. A missing common task blocks that comparison. Personal reports stay private.
- **Verify** Verify no cross-session leakage, no missing-modality shortcuts, no cache reuse after withdrawal and matched inference budgets.
- **Document** Document ablations and personalized learning limits.

## P13 · Multi-agent intelligence

**Epic** · Test cooperation without giving actors privileged knowledge. [Crosswind](docs/experiments/crosswind.md) compares fixed controllers in one CPU environment. [Team replay](docs/tutorials/teams.md) exposes the failed first panel and the retained curriculum block. No larger run or historical team promotion is authorized by this evidence.

### P13-M01 · Independent team actors

#### P13-M01-T001 · Isolate shared 2v2 actors

Establish decentralized team behavior and per-agent memory. For the recorded follow-up, isolate current teammate features from future endpoints, enemy positions and identities under [ADR-022](docs/decisions/ADR-022-recorded-teams.md).

- **Status** COMPLETED
- **Depends on** P9-M01-T002, P10-M02-T002
- **Specifications** [13](specs/13-curriculum-learning.md), [17](specs/17-simulation-engine.md), [18](specs/18-agent-intelligence.md), [19](specs/19-multi-agent-learning.md)
- **Deliverables** src/synapse/agents/, src/synapse/simulation/team/, tests/team/
- **Effort** L · **Resources** W
- **Steps** Implement simultaneous 2v2 actions, actor masks, independent memory, explicit roles and individual versus team rewards.
- **Accept** Ordering does not change valid transitions. Actors cannot read hidden teammates, critic features or stale memory.
- **Verify** Mutate hidden observations, permute actor order, simulate actor loss and evaluate paired level 9 episodes.
- **Document** Publish interface and isolation evidence.

#### P13-M01-T002 · Compare coordination mechanisms

Test whether cooperation emerges under limited communication. The owner-requested [HLTV comparison](docs/experiments/recorded-teams.md) is now the primary Teams view. Fit and replay private forecasts separately from the archived simulation. Validate whole-match splits, restricted 2v2 support and stale evidence. Recorded predictions cannot satisfy promotion gates.

- **Status** COMPLETED
- **Depends on** P13-M01-T001, P11-M01-T002
- **Specifications** [14](specs/14-self-play.md), [18](specs/18-agent-intelligence.md), [19](specs/19-multi-agent-learning.md), [29](specs/29-evaluation-metrics.md)
- **Deliverables** src/synapse/agents/team/, configs/reinforcement/, tests/team/
- **Effort** XL · **Resources** W G
- **Steps** Compare shared and independent policies, then one role, messaging, hierarchical or centralized-critic change at a time.
- **Accept** Report paired teammate swaps, credit assignment, timing, objective participation and isolated actor export.
- **Verify** Run critic-removal, message-drop, hidden-state and deadline tests with unseen partners.
- **Document** Record effect size and additional compute per change.

### P13-M02 · Cooperation and generalization

#### P13-M02-T001 · Qualify larger teams and historical panels

Attempt levels 10–11 only after verified 2v2 skills and measured headroom. The [Rally worker](scripts/bench/rally.py) first checks retained individual skills and two independent 2v2 panels. The [5v5 and historical evaluation](docs/experiments/qualification.md#five-versus-five) passed for the scripted lane controller. The learned policy remains separate.

- **Status** COMPLETED
- **Depends on** P13-M01-T002, P11-M02-T001
- **Specifications** [13](specs/13-curriculum-learning.md), [14](specs/14-self-play.md), [19](specs/19-multi-agent-learning.md), [26](specs/26-hardware-optimization.md)
- **Deliverables** src/synapse/simulation/team/, frontend/src/arena/, docs/experiments/
- **Effort** XL · **Resources** W G
- **Steps** Check the smaller-team gate. Profile a single 5v5 environment, then evaluate fixed teams and historical diversity before promotion.
- **Accept** Resource gate, observed level status and failure reasons are explicit. No larger run starts after a failed prerequisite.
- **Verify** Inspect role coverage, team symmetry, retained levels, collapse and latency under increasing agent counts.
- **Document** Publish witnessed results and any scaling ceiling.

## P14 · Offline evaluation

**Epic** · Bound transfer claims on genuinely unseen cases.

### P14-M01 · Transfer boundaries

#### P14-M01-T001 · Define offline transfer tests

Identify which comparisons are valid across recording, simulation and demonstration domains. The [compatibility table](docs/research/transfer.md) and [real match check](docs/experiments/transfer.md) cover the approved mapping.

- **Status** COMPLETED
- **Depends on** P10-M02-T001, P12-M02-T001
- **Specifications** [09](specs/09-feature-engineering.md), [15](specs/15-computer-vision.md), [17](specs/17-simulation-engine.md), [30](specs/30-security-and-privacy.md), [34](specs/34-future-expansion.md)
- **Deliverables** src/synapse/evaluation/transfer/, docs/research/
- **Effort** M · **Resources** C O V
- **Steps** Review current interface permissions as documentation only. Define units, clock, viewpoint and shared target mappings. Reject unsupported action or feature transfer.
- **Accept** The compatibility table lists approved comparisons, unavailable fields and forbidden interactions. No game control code exists.
- **Verify** Test conflicting coordinate frames, missing inputs and inaccessible recordings with offline fixtures.
- **Document** Record permissions, support evidence and limitations.

### P14-M02 · Independent evidence

#### P14-M02-T001 · Evaluate unseen conditions

Measure generalization and the transfer gap under frozen choices. The inspected pilot and unaligned training clip cannot serve as independent evidence. The first two scripted attempts missed the transfer limit. A revised controller passed fresh paired panels. All layouts are retired. All five new recordings were scored and retired in the [independent movement comparison](docs/experiments/independent.md). Two repeats matched. The [simulator result](docs/experiments/qualification.md#objective-priority) is separate from the recorded scores. [Restart recovery](docs/tutorials/transfer.md#restart-recovery) continues deferred verification while idle. The [qualification audit](scripts/bench/qualification.py) checks spent hashes and formation support on known validation only.

- **Status** COMPLETED
- **Depends on** P14-M01-T001, P13-M02-T001, P12-M02-T002
- **Specifications** [13](specs/13-curriculum-learning.md), [19](specs/19-multi-agent-learning.md), [24](specs/24-experiment-management.md), [29](specs/29-evaluation-metrics.md), [34](specs/34-future-expansion.md)
- **Deliverables** configs/evaluation/, src/synapse/evaluation/, docs/experiments/
- **Effort** L · **Resources** W F V
- **Steps** Review P8 behavior and P12 fusion evidence. Freeze untouched layouts and eligible recorded cohorts. Run paired controls and level 12 evaluation. Retire inspected holdouts.
- **Accept** Separate in-domain scores, shift, uncertainty, resource cost and unsupported cells are visible. No interface writes to a game.
- **Verify** Audit group overlap, unseen layouts, matched support and blind rerun by manifest.
- **Document** Publish a transfer report with failure cases.

## P15 · Long-term research

**Epic** · Extend and distribute only what can be reproduced.

### P15-M01 · Extension studies

#### P15-M01-T001 · Select an evidence-led extension

Investigate one measured obstacle such as new maps, continual learning or inference cost. The [frozen CPU comparison](docs/experiments/inference.md) is a preparatory measurement on known data. The [five-match replication](docs/experiments/inference.md#five-match-replication) reproduced the forecasts and missed the full-pipeline target. Retain the existing predictor.

- **Status** COMPLETED
- **Depends on** P14-M02-T001
- **Specifications** [01](specs/01-project-vision.md), [24](specs/24-experiment-management.md), [29](specs/29-evaluation-metrics.md), [34](specs/34-future-expansion.md)
- **Deliverables** docs/research/, configs/evaluation/, docs/experiments/
- **Effort** XL · **Resources** W O
- **Steps** Prioritize a falsifiable question. Reassess rights and resources. Run one controlled extension with old-skill checks.
- **Accept** A comparable new result or documented negative finding justifies keeping, revising or retiring the extension.
- **Verify** Verify identical controls, resource accounting, regression checks and reproducible configuration.
- **Document** Add a decision, journal entry and follow-up IDs.

### P15-M02 · Release readiness

#### P15-M02-T001 · Rehearse a reproducible release

Validate an integrated build and public evidence without exposing private artifacts. [Source and recovery checks](docs/development/readiness.md) can run independently. The Windows clean checkout and private recovery rehearsal passed. The owner approved a source-only release.

- **Status** COMPLETED
- **Depends on** P14-M02-T001, P7-M02-T002, P1-M03-T001
- **Specifications** [28](specs/28-testing-strategy.md), [30](specs/30-security-and-privacy.md), [31](specs/31-github-workflow.md), [32](specs/32-documentation-strategy.md), [35](specs/35-agent-workflow.md)
- **Deliverables** README.md, CHANGELOG.md, docs/development/, .github/workflows/
- **Effort** L · **Resources** W G
- **Steps** Run fresh setup, synthetic CI, real local verification, recovery and redaction checks. Review migration paths and declared supported features. Exclude unverified optional adapters, studies and personal-data capabilities from release claims.
- **Accept** Release notes match witnessed functionality. Clean restoration, known limitations and rollback are documented. Pending permissions remain explicit.
- **Verify** Test clean checkout, reproducible locks, browser flows, interrupted training and public artifact inventory.
- **Document** Write evidence-backed release notes and a support matrix.

#### P15-M02-T002 · Publish only an authorized version

Owner approved only the public source release v1.0.0 from feat/phase-15-qualification after verification. Preserve main and the existing licensing decision.

- **Status** COMPLETED
- **Depends on** P15-M02-T001
- **Specifications** [30](specs/30-security-and-privacy.md), [31](specs/31-github-workflow.md), [32](specs/32-documentation-strategy.md)
- **Deliverables** CHANGELOG.md, docs/development/, approved remote and release metadata
- **Effort** S · **Resources** D O
- **Steps** Reconfirm owner, name, visibility, licensing and explicit publication scope. Verify history, citations, rights and release contents. Tag and publish only the approved commit.
- **Accept** An authorized release maps exactly to the reviewed tested commit, with notes and no restricted files. Without authorization remain blocked.
- **Verify** Verify remote identity, visibility, tag target, downloaded contents and public links against local evidence.
- **Document** Record release and rollback references in state.md.
