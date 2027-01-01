# Phase 15 readiness review

2027-01-01 · Development branch only · [Plan](../../IMPLEMENTATION_PLAN.md#p15--long-term-research)

| Capability | Witnessed check | Limit |
| --- | --- | --- |
| Public source | Reviewed staged blobs and restored a temporary index checkout. Offline development sync, schema, docs and Python tests passed without private files. | File checks are a review aid. They cannot prove licensing, permission or absence of secrets. |
| Base CLI | Help, version, CPU diagnostic, lock drift failure and recovery | Requires the pinned interpreter, trusted package manager and populated local cache for offline setup. |
| Console | Build, navigation, session recovery, job control, two sampling rates and CPU timing views | Private studies need matching local receipts. Public CI receives only fixtures. |
| Frozen HLTV inference | Private [evaluation](../experiments/inference.md) with equivalent predictions on a previously reviewed match | No claim of unseen-match accuracy, GPU speedup or end-to-end production latency. |
| Scripted squads and unseen layouts | [Two final simulator panels passed](../experiments/qualification.md#objective-priority). [Independent recordings](../experiments/independent.md) appear separately in Transfer. | Scripted policy only. Earlier misses retained. |
| Gameplay video fusion and personal adaptation | [Transfer boundaries](../research/transfer.md) | Unsupported or blocked. No new panel, camera alignment or permission inferred. |
| Release | No release prepared | Integrated hardware qualification, rights and owner approval remain outstanding. |

## Source and recovery checks

Run `python -B tools/check_public_tree.py --staged` on the reviewed index. After committing, omit `--staged` and compare its tree ID to `git rev-parse HEAD^{tree}`. The checker reads Git blobs directly, rejects unexpected modes, paths, formats, binary data, size overages and selected credential and host-path markers. A new file category requires explicit review. Inspect the actual diff, commit metadata, third-party notices and rights separately. This is a current-tree check with no history or remote artifact scan.

Run `.\.venv\Scripts\python.exe -B tools/check_lock.py` on a provisioned checkout. It creates a temporary base install, checks the CLI and verifies that a modified dependency declaration fails offline before recovery. Follow [console setup](../tutorials/command-center.md), [documentation checks](checks.md) and [the benchmark procedure](../experiments/inference.md). A green branch still needs fresh independent evidence and a full integrated installation and recovery rehearsal before a release.

## Compatibility and rollback

The new aggregate route and private report folder are additive. No database migration or checkpoint rewrite is required. Old clients can continue using the earlier Transfer report. Recover a previous version in a separate checkout at `212fe49` and rebuild its console. Preserve the original private directories in place. Verify grants, restore matching source and model bindings, and use the matching client and server together. An older reader has no inference route. Never rewrite a receipt to make it appear compatible.

Before any future tag review the exact commit, restore drill, support matrix, release notes, distribution permissions and license decision with the owner. This branch confers no release approval.
