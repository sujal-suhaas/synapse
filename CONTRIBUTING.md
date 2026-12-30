# Contributing to SYNAPSE

The [Phase 4 branch](https://github.com/sujal-suhaas/synapse/tree/feat/phase-4) contains the local console, demo intake and generated map calibration. The default branch contains the foundation. Review of the proposed experiments, privacy boundaries and platform assumptions is welcome. The repository has no software license. Do not submit third-party material or assume permission to redistribute this work.

## Useful first reviews

- Run the [console checks](docs/tutorials/command-center.md#verify-a-build) on a trusted checkout. Check keyboard access, recovery after disconnection and the explanation for each missing reading. Share only the synthetic steps and redacted outcome.

- Work through [one prediction by hand](docs/tutorials/first-prediction.md). Report any mismatch in times, axes, units or the meaning of an error.
- Trace one task in the [implementation plan](IMPLEMENTATION_PLAN.md) from prerequisite to evidence. Flag dependencies that would let a claim pass without a required test.
- Challenge the [data assumptions](docs/research/demos-and-rights.md) or [sizing calculations](docs/research/laptop-budget.md) with a primary source or a reproducible synthetic case. Avoid private examples.

## Working locally

1. Read [state.md](state.md), [AGENTS.md](AGENTS.md), the plan and the relevant [specifications](specs/README.md). Check status, history and current ownership. Confirm your task is in scope.
2. Choose one scoped task. Record ownership and use a focused branch, for example `docs/clarify-horizon`. Preserve unrelated changes. Discuss a contract change with its other consumers.
3. Write the smallest reproducible example of the issue. Change related requirements, decision records, plan and behavior together. For a scientific change name the control, evidence, units and condition that could refute it.
4. Run the following checks from the repository root with Python 3.12 and Git. They require no project dependencies.

```powershell
python tools/check_docs.py
python -m unittest discover -s tools -p "test_*.py"
git diff --check
git status --short --branch
```

5. Inspect actual diagrams, paths and cited sources when changing them. Read [validation limits](docs/development/checks.md). For runtime changes follow [local setup](docs/tutorials/local-setup.md) and the [console checks](docs/tutorials/command-center.md#verify-a-build). Keep public tests synthetic. State exactly which hardware or restricted-data checks remain open.
6. Review each staged file and `git diff --cached --check`. Use a conventional subject such as `docs: define the movement scoring horizon`. Update the ledger with the next action and meaningful evidence.

## Review standard

Make failures reproducible. State the affected task and link to the specification. Include expected and actual behavior, a small synthetic input, a verification command and its outcome. Document changes to permissions, memory, storage, compatibility, migrations or recovery. A failed hypothesis is valuable if the evidence is sound. A screenshot cannot substitute for a measured result.

Keep private material outside the tree. Do not submit source files from matches, recordings, identities, credentials, tokens, machine paths, model weights, proprietary images or unreviewed generated outputs. For sensitive findings use [the security process](SECURITY.md). Follow the [code of conduct](CODE_OF_CONDUCT.md).

For hosted work, use the [issue and milestone process](docs/development/github.md) and [pull request checklist](.github/PULL_REQUEST_TEMPLATE.md). No remote action is required to check the foundation locally.
