# Working on SYNAPSE

Every new agent must read [state.md](state.md) **first**, before implementation. These instructions apply to the entire repository. Keep the repository usable without chat history. The [original brief](MASTER_PROMPT.md) is a preserved input. Document changes to the working plan in the appropriate specification, decision record and ledger.

## Open a session in this order

1. Read [state.md](state.md), especially the handoff and outstanding risks.
2. Read this file, including the scope limits below.
3. Read [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) and locate the active milestone, prerequisites and exit tests.
4. Read the [specification index](specs/README.md).
5. Read the task's specifications, linked decisions, research and pertinent tests.
6. Inspect `git status --short --branch` and both staged and unstaged diffs.
7. Inspect `git log -10 --oneline --decorate` and compare the recorded checkpoint with history.
8. Inspect the actual implementation and reproduce the relevant checks. Resolve differences with the ledger from evidence.
9. List unfinished work, including blocked tests, unstaged work and interrupted runs.
10. Check ownership in the ledger, branches and `git worktree list`. Never discard or overwrite someone else's changes. Coordinate shared files before editing.
11. Select an authorized task with satisfied dependencies. Use a separate branch per owner, for example `feat/P1-M01-T001-inventory`. Split concurrent work by module and record who merges shared contracts.
12. Record task ID, owner, session ID, scope, branch, touched files, current step and next checkpoint in the ledger before starting. If ledger changes conflict, preserve both histories and reconcile ownership.

Respect the local command wrapper where required. With RTK installed under a rule to use it, prefix commands with `rtk` or use `rtk proxy` for raw output. Keep user-specific configuration outside this repository.

## Scope and safety

- The initial assignment ends at Phase 0. Wait for owner review and authorization before P1. Never treat a roadmap or a planned interface as permission to deploy, publish, install large dependencies or start training.
- Work locally on authorized files, private offline research and original simulations only. No live competitive automation, access bypass, unauthorized process or memory access, injection, packet manipulation, input interception or game control. Never circumvent source protections. Verify rights before acquisition or redistribution.
- Do not capture unrelated activity. Keep private data, credentials, real paths, logs, recordings, checkpoints and third-party assets out of Git, reports and CI. Do not overwrite models or delete originals without explicit authorization. Preserve laptop safety settings.
- Confirm owner, repository name, visibility and licensing decision before remote creation or publication. No license selection, funding, LFS or premature release tags. No fake measurements, dashboard states, demonstrations, screenshots or release claims.

## While working

Preserve working behavior and existing conventions. Implement one testable change at a time with typed, modular code and explicit errors. Avoid broad rewrites and new dependencies without evidence. Keep configuration separate, support Windows paths and test with small synthetic fixtures. Keep worker, data, policy and display boundaries intact.

Maintain relevant tests, public documentation, the plan and [state.md](state.md) as work advances. Give new tasks stable IDs. Record material decisions and reversals under [docs/decisions](docs/decisions/README.md). Compare alternatives using the same evidence. Log failed attempts with reproduction, evidence and conditions for reconsideration. Investigate blockers, consult primary sources, try safe alternatives and finish independent work.

Use focused conventional commits. Record exact measurements, units, environment, seeds and limitations for experiments. Never fill an unknown with zero. Keep complete replay, observations, labels and evaluation truth separate. Split matches before windowing. Budget disk, RAM, VRAM and recovery space before scaling.

## Close a session

1. Run relevant positive, negative, integration and recovery tests plus `python tools/check_docs.py` for documentation. Record exact commands and results. Use `TESTING` or `BLOCKED` for unverified requirements.
2. Review the diff, including untracked files and staged content. Check for private data, credentials, unlicensed assets and unrelated edits.
3. Review Git status and current ownership again.
4. Synchronize affected specifications, acceptance tests and decisions with actual behavior.
5. Update the implementation plan, public docs, changelog and relevant journal, benchmark or experiment entry.
6. Update ledger sections A–K. Add a chronological session record with evidence and a resolvable commit reference. A commit can refer to itself by unique subject or the first commit that introduced a file. Verify after commit.
7. Record limitations, failures, deviations, resources and outstanding verification explicitly.
8. Leave the next exact task, dependencies, files, commands, tests and approvals needed. Archive long history under `docs/development/session-history/` with links. Preserve every meaningful entry.
9. Stage only reviewed files, check `git diff --cached --check` and make a meaningful local commit for completed work. Verify its tree, checks and working status. No pushes without authorization.
10. Summarize verified results, risks and handoff. Apply the [definition of done](specs/35-agent-workflow.md) before claiming completion.
