# Review the private Mirage pilot

The public repository contains the builder and generated tests. The local catalog, source files, receipts and dataset stay on the authorized computer. See [what was checked](../experiments/mirage-pilot.md) before interpreting the counts.

## Verify an existing version

From the project root with the development and both parser profiles installed, use an idle workspace. Allow for a full reread of the original recordings.

```powershell
.\.venv\Scripts\python.exe -B scripts/build_pilot.py --verify --select --preview
```

Verification reconstructs the split and checks the source hashes, grants, build inputs and artifact inventories. Selection pins the version and manifest digest. Preview creates a separate private file for a training round. A conflicting selection or damaged file stops the command. Preserve the failed version and review the reported mismatch before changing anything.

Start `.\.venv\Scripts\synapse.exe console` and pair in the local browser. If an older console is running, let active work finish, press **Q** then **Enter** in that terminal and relaunch.

1. Open **Datasets → Pilot**. Compare the group counts, accepted rounds and excluded intervals. Subtract labeled examples from past-valid windows to count anchors without a continuous future.
2. Open **Maps → Review training round**. Compare the two tracks over the same time range and height filter. Step through recorded deaths. Event time comes from replay ticks, so the next displayed frame can be later. Neither track represents a prediction.
3. An empty selection, changed grant or failed integrity check can hide the review. Check the catalog and rerun verification. Withdrawing a grant suspends use. It does not erase originals or previously built versions.

## Prepare a new authorized cohort

Follow [local staging](local-replays.md), [source review](source-review.md) and [intake](demo-intake.md). Verify independent matches and resolve alternate copies before assigning groups. Obtain separate intake and analysis reviews for every exact source. Check free space for inputs, recovery and the builder's 2 GB reservation.

Keep `configs/private/pilot.json` local. Provide an object with integer `seed` (17 for this protocol) and `groups`, an ordered array of five objects. Each needs a `group` from `g0` through `g4`, a unique canonical `match` key, the catalog `source` and `demo` keys, `reviewed` set to true after review and a Boolean `inspected`. Reserve every examined group and at least one per build for training before opening gameplay. Keep two untouched groups for holdouts. Never reassign an existing holdout to training.

Run the command above without `--verify` to build. Retry the same command after interruption to verify completed groups and resume incomplete work. Keep pending files, manifests, parser output and console selections out of Git. Never change the seed to improve a result.
