# 27 · Storage management

[Index](README.md) · P1 quotas · P3 onward forecasting · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Initial envelope

The following decimal GB figures are planning ceilings for roughly 300 GB of additional available space. Measure free bytes on every involved volume. Existing installations should not be charged twice.

| Allocation | GB | Accounting |
| --- | ---: | --- |
| Raw professional demos | 60 | Content-addressed originals and retained archives |
| Processed datasets | 70 | Parsed tables, feature rows, masks, indexes and manifests |
| Personal and visual | 40 | Recordings, labels and derived embeddings |
| Checkpoints | 20 | Training, exports, best, latest and frozen policies |
| Simulation | 10 | Episode traces, scenario packs and replays |
| Dependencies | 15 | Environments, packages and caches |
| Logs and temporary | 10 | Journals, extraction, staging and rotating logs |
| Reserved free | 75 | Recovery and unrelated operating-system needs |
| **Total** | **300** | **225 GB planned use plus 75 GB reserve** |

## Forecast before admission

For each volume estimate remaining free space as current free minus outstanding reservations minus peak additional bytes. Include compressed input, maximum bounded extraction, final shards, staged copies, metadata backup and concurrent checkpoint write. Reserve before dispatch and release after reconciliation. Avoid double counting a rename on the same volume. Reject unknown unbounded expansion. Do not spend the reserve automatically. Warn below the 75 GB plan and block new growth that would breach the 50 GB safety floor. If already below the floor allow inspection and a separately reserved safe-stop path.

Measure unique physical bytes, logical references, compression ratio, temporary peak, elapsed processing and expansion by build after 1, 5, 25, 100, 250, 500 and 1,000+ demos. Show median and upper-tail forecasts with sample counts. At small counts use observed maximum plus explicit uncertainty. Reconfigure quotas or request more space only with measured evidence. See [sizing examples](../docs/research/laptop-budget.md).

## First local profile

The [laptop profile](../configs/hardware/laptop.json) puts all managed roots on the project volume. [Admission](../src/synapse/core/resources.py) checks a single request's final, staging and recovery bytes together, counts pending reservations across categories and serializes the decision using [rollback journaling](../docs/decisions/ADR-006-sqlite-metadata-storage.md). Re-evaluate current usage before releasing a hold. This protects cooperating work in one checkout. Recheck headroom during long jobs because unrelated applications can still consume space. Follow the [setup procedure](../docs/tutorials/local-setup.md).

## Phase 2 inventory

[Storage](../frontend/src/operations/Storage.tsx) shows logical category sizes, current project-volume free space, active holds and the projection for one more diagnostic. The [inventory](../src/synapse/monitoring/space.py) shares one bounded scan between tabs and refreshes after 60 seconds on demand. The initial read can be pending. Mark missing or over-budget counts explicitly. Never infer reclaimable physical bytes from this view. Revalidate the temporary quota, exclusive slot and recovery reserve before dispatch.

## Lifecycle

The [P3 pilot](../docs/tutorials/demo-intake.md) charges inbox files, retained packages and generated vault objects to the demo category. Previews project final, staging and recovery bytes. Each new attempt reserves its peak before writing. Rejected links below the inbox count no target bytes. Never traverse them. Unfinished objects remain charged and excluded pending review.

Separate original, derived, regenerable, temporary, protected and unknown files. Pin in-use and referenced artifacts. Show a dry-run inventory with dates, bytes reclaimable after shared references, affected experiments and recovery source. Require confirmation for removal, recheck digest, ownership and active use at execution. Never auto-delete originals, models or unknown files. Archive by copy, verify restore and request separate authorization to remove any source. Test duplicate references, concurrent reservations, interrupted copy, missing volume, lock errors and quota overflow.
