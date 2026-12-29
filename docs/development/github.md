# Git and GitHub operating plan

The owner approved [sujal-suhaas/synapse](https://github.com/sujal-suhaas/synapse) as a public repository without a license on 2026-12-29. The initial `main` commit matched the reviewed local tree. [Private reporting](../../SECURITY.md) is enabled. There is no release tag, funding setup or LFS policy. [GitHub workflow](../../specs/31-github-workflow.md) sets the policy. [The implementation plan](../../IMPLEMENTATION_PLAN.md) is authoritative for IDs and acceptance tests.

## Checklist for a new destination

1. Get explicit owner approval for the GitHub owner, repository name, visibility, licensing decision and scope of the first push. Establish a verified private disclosure channel and check rights for the exact tree.
2. Inspect all history, author metadata, ignored artifacts and release contents. Check links, entry points and attribution from a clean checkout. Keep restricted game material, local paths, raw measurements, credentials, datasets and weights out of every commit.
3. Only after approval, create or inspect the authorized remote. Confirm destination and visibility before transmitting the reviewed commit. Keep funding and LFS unconfigured unless independently requested and approved.
4. Review branch protection, default token permissions and available free runner capacity before making merge checks required. Use a pull request for reviewed work. No secrets or private datasets belong on a public runner.

## Milestone mapping

Use the ID and title below as the milestone name. Within a milestone, prefix each issue title with the full task ID. For example, `P1-M01-T001` maps to the first inventory task. The last column lists task suffixes, not issue numbers. Create issues for actionable work instead of automatically opening every future research idea.

| ID | GitHub milestone title | Task suffixes |
| --- | --- | --- |
| P0-M01 | Reproducible handoff | T001, T002 |
| P0-M02 | Feasibility and design | T001, T002, T003, T004 |
| P0-M03 | Public foundation and verification | T001, T002 |
| P1-M01 | Read-only inventory | T001, T002 |
| P1-M02 | Locked runtime and storage | T001, T002 |
| P1-M03 | Benchmark and diagnose | T001 |
| P2-M01 | Durable local service | T001, T002 |
| P2-M02 | First operating console | T001, T002 |
| P3-M01 | Permission and import | T001, T002, T003 |
| P3-M02 | Registry and intake UI | T001 |
| P4-M01 | Field reliability | T001, T002 |
| P4-M02 | Coordinate review | T001, T002 |
| P5-M01 | Grouped causal examples | T001, T002, T003 |
| P5-M02 | Frozen five-match pilot | T001 |
| P6-M01 | Controls and trainers | T001, T002, T003 |
| P6-M02 | Recovery and held-out report | T001, T002 |
| P7-M01 | Run controls and lineage | T001, T002 |
| P7-M02 | Model inspection and explanation | T001, T002 |
| P8-M01 | Data expansion and label quality | T001, T002 |
| P8-M02 | Comparable behavior experiments | T001 |
| P9-M01 | Deterministic mechanics | T001, T002 |
| P9-M02 | Interactive lab and throughput | T001 |
| P10-M01 | Reward audit and PPO | T001, T002 |
| P10-M02 | Comparison and progression | T001, T002 |
| P11-M01 | Local opponent population | T001, T002 |
| P11-M02 | Promotion and replay | T001 |
| P12-M01 | Consenting data and alignment | T001, T002 |
| P12-M02 | Perception and fusion | T001, T002 |
| P13-M01 | Independent team actors | T001, T002 |
| P13-M02 | Cooperation and generalization | T001 |
| P14-M01 | Transfer boundaries | T001 |
| P14-M02 | Independent evidence | T001 |
| P15-M01 | Extension studies | T001 |
| P15-M02 | Release readiness | T001, T002 |

A tracked issue includes the linked plan section, dependencies, scope, acceptance evidence, resource flags and blocked reason if any. Record assigned issue numbers back in the plan only after they exist. Close the issue when the documented tests and review pass. Update both local and hosted status if they diverge. A milestone closes only after its deliverables are accepted or a deferred task is explicitly moved with a reason.

## Triage and review

- Use [defects](../../.github/ISSUE_TEMPLATE/bug.yml), [proposals](../../.github/ISSUE_TEMPLATE/proposal.yml) or [experiments](../../.github/ISSUE_TEMPLATE/research.yml). Keep vulnerability details out of the public tracker. Use Discussions for broad questions once enabled and moderated.
- Choose type from `bug`, `enhancement`, `documentation`, `research` or `experiment`. Select affected areas from `machine-learning`, `reinforcement-learning`, `computer-vision`, `frontend`, `backend`, `dataset`, `simulation`, `optimization` and `hardware`. Add `good-first-issue`, `help-wanted` or `blocked` only when appropriate. Define labels before configuring automatic assignment.
- Prefer short-lived branches such as `feat/P1-M01-T001-inventory`, `fix/clock-units`, `docs/pilot-guide`, `research/visibility`, `experiment/window-length` and `refactor/catalog`. Use scoped conventional commits. Review one intent at a time.
- Use the [pull request template](../../.github/PULL_REQUEST_TEMPLATE.md). Confirm data permissions and scientific meaning, test with synthetic fixtures, verify any required hardware separately, check the updated ledger and document rollback. Protect shared migrations, workflow files and the research protocol with focused review.

## CI rollout

| Stage | Checks | Limit |
| --- | --- | --- |
| Foundation | [Documentation workflow](../../.github/workflows/documentation.yml) runs validator tests and offline checks on push, pull request and manual dispatch. | Read-only contents, pinned upstream action commits, no persisted Git credentials, no GPU or project dependencies. [Initial push passed](https://github.com/sujal-suhaas/synapse/actions/runs/52454711868). |
| P1 | [Locked CPU diagnostics](../../.github/workflows/environment.yml), offline drift and recovery, Ruff, type checks, unit tests and synthetic PowerShell fixtures. | No private hardware configuration or accelerator wheels on hosted runners. |
| P2 | Locked frontend install, lint, type checking, Vitest, build and a bounded Playwright navigation check. | Run a Windows-specific subset when platform behavior matters. |
| P3–P6 | Synthetic parser, leakage and recovery tests, then a tiny CPU autograd and model-shape smoke test. | No real replay, private recording, trained weight download or hardware secrets. |
| Later | Contract, simulation, privacy and release verification. | Keep extended benchmark and GPU evidence local, link a sanitized verification record. |

Use [GitHub’s workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) and [secure-use guidance](https://docs.github.com/en/actions/reference/security/secure-use) when reviewing changes. Verify each full action commit against the [checkout release](https://github.com/actions/checkout/releases/tag/v7.0.1) and [setup-python release](https://github.com/actions/setup-python/releases/tag/v7.1.0). Keep the normal pull request event and avoid privileged execution of untrusted contributions.

## Release procedure

Rehearse a clean checkout and restore first. Update [the changelog](../../CHANGELOG.md), list exact supported tasks, migration steps, evidence, known failures and rollback commit. Confirm publication authorization, verify the release tree and tag only a tested, documented revision. Review release notes and downloadable contents again after distribution. Revert a broken release with a documented fix or a new patch version. Never repurpose a published tag.
