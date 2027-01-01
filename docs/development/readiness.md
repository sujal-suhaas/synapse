# Phase 15 readiness review

2027-01-01 · Source release v1.0.0 · [Plan](../../IMPLEMENTATION_PLAN.md#p15--long-term-research)

| Capability | Witnessed check | Limit |
| --- | --- | --- |
| Public source | Reviewed source blobs and cloned the candidate into an empty temporary directory. Offline development sync, schema, docs and Python tests passed without private files. | File checks are a review aid. They cannot prove licensing, permission or absence of secrets. |
| Base CLI | Help, version, CPU diagnostic, lock drift failure and recovery | Requires the pinned interpreter, trusted package manager and populated local cache for offline setup. |
| Console | Build, navigation, session recovery, job control, two sampling rates and CPU timing views | Private studies need matching local receipts. Public CI receives only fixtures. |
| Frozen HLTV inference | [Two additional CPU processes](../experiments/inference.md#five-match-replication) reproduced forecasts on five separate recordings. | Faster individual calls missed the required gain after feature construction. No model change. |
| Real CPU recovery | A training-only save resumed in a fresh interpreter. Every weight, optimizer slot, random state and progress field matched uninterrupted execution. | Short restart drill on the approved original split. Hardware power loss and other machines remain untested. |
| Scripted squads and unseen layouts | [Two final simulator panels passed](../experiments/qualification.md#objective-priority). [Independent recordings](../experiments/independent.md) appear separately in Transfer. | Scripted policy only. Earlier misses retained. |
| Gameplay video fusion and personal adaptation | [Transfer boundaries](../research/transfer.md) | Unsupported or blocked. No new panel, camera alignment or permission inferred. |
| Distribution | Owner approved public v1.0.0 source from `feat/phase-15-qualification`. | No software license selected. No binary, demo, model, recording, third-party runtime or hosted service included. |

## Source and recovery checks

Run `python -B tools/check_public_tree.py --staged` on the reviewed index. After committing, omit `--staged` and compare its tree ID to `git rev-parse HEAD^{tree}`. The checker reads Git blobs directly, rejects unexpected modes, paths, formats, binary data, size overages and selected credential and host-path markers. A new file category requires explicit review. Inspect the actual diff, commit metadata, third-party notices and rights separately. This is a current-tree check with no history or remote artifact scan.

Run `.\.venv\Scripts\python.exe -B tools/check_lock.py` on a provisioned checkout. It creates a temporary base install, checks the CLI and verifies that a modified dependency declaration fails offline before recovery. Follow [console setup](../tutorials/command-center.md), [documentation checks](checks.md) and [the benchmark procedure](../experiments/inference.md). Review the source inventory again on the exact tag. Public CI uses fixtures. Local measurements use only approved inputs.

## Integrated Windows rehearsal

At `ae80d36` a separate single-branch clone contained no private files. CPython 3.12.16 with uv 0.14.0 passed offline lock checking, locked development sync, base diagnostics, protocol and documentation checks, strict typing and 348 Python tests plus 15 subtests. The lock drift drill refused a changed dependency declaration before recovery. The frontend installed from the integrity-pinned npm cache with lifecycle scripts disabled. Node 26.13.1 and npm 11.20.0 passed lint, type checks, 26 tests and a production build. Chromium 158 verified pairing, keyboard navigation, monitoring, job interruption and recovery, tab closure and sign-out in the clean clone. The working checkout also passed training controls and the private Transfer browser checks.

The real catalog restore used a consistent SQLite snapshot inside a temporary private workspace. The standard backup and restore-check path preserved all demo records, required rechecking every restored object and left the live inventory unchanged. The copy contained metadata only. Back up raw inputs and model directories separately. The training drill below independently verified real checkpoint restoration.

The Git tag identifies this source distribution. The internal `synapse-offline` and `synapse-console` package versions remain `0.1.0.dev0` and `0.1.0-dev.0`. Their lockfiles are part of the evidence chain. No package registry publication, signing, third-party redistribution or GPU qualification is claimed. GitHub's automatic source archives contain tracked source only. Use Git for workflows requiring history or tree verification.

## Compatibility and rollback

The new aggregate route and private report folder are additive. No database migration or checkpoint rewrite is required. Old clients can continue using the earlier Transfer report. For rollback, recover the previous integrated version in a separate checkout at `89a51ab` and rebuild its console. Preserve the original private directories in place. Verify grants, restore matching source and model bindings, and use the matching client and server together. This rollback retains the Phase 14 verification fix but omits the Phase 15 replication workers. Never rewrite a receipt to make it appear compatible.

Before any future tag review the exact commit, restore drill, support matrix, release notes, distribution permissions and license decision with the owner. The current approval covers only this source version. Never retarget a published tag.

## Recovery drill on the authorized host

Use only the original training-approved pilot and the previously installed CPU and parser environments. Both processes check grants, versioned inputs, external power, available memory and storage. On Windows, from the original workspace run

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
$id = rtk proxy .venv-cpu/Scripts/python.exe -I -B scripts/bench/recover_training.py
if ($LASTEXITCODE -eq 0) {
  rtk proxy .venv-cpu/Scripts/python.exe -I -B scripts/bench/recover_training.py --resume $id
}
```

The [drill](../../scripts/bench/recover_training.py) samples 1,024 windows from each original training group, uses the feedforward model, seed 17 and batches of 512. It saves after update two and finishes a four-update reference. A different process reloads the intermediate save, repeats updates three and four and compares every serialized state field. Each process has a 180 s limit and reserves 538 MB including scratch and recovery. It creates a separate private `checkpoints/rehearsal` directory. Retain incomplete attempts. Only `complete.json` indicates success. Neither the original test partition nor the five evaluation-only recordings enter the training drill.

The clean install test also exercises catalog backup, restore into a new directory, corruption refusal and interrupted job handling. File compatibility and resumed training are different checks. No physical reset or system setting change is part of this procedure.
