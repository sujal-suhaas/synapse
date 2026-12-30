# 08 · Dataset engineering

[Index](README.md) · P5 · immutable sample contract · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Group, split, then build

1. Resolve replay checksums and alternate views to one canonical match group. Co-group maps from a series if they share a match identity or leakage risk. Quarantine ambiguous duplicates. Freeze the sorted list and record seed, grouping rule, algorithm version and a checksum of the exact assignment.
2. One demo is for engineering diagnostics. Five independent eligible Mirage groups use 3 train, 1 validation and 1 sealed test. At scale target 70/15/15 by group count. Reserve groups inspected during parser development, calibration or exploratory review for training or exclude them. Apply a seeded group permutation to the remaining groups, using largest remainders with documented ties and at least one group per split. If there are too few untouched groups, block freezing until a new cohort is available. Report actual group, player and row distributions. Never tune the split against results.
3. Assign **before** generating sequences. For later expansion preserve previous evaluation groups, version changes and retire repeatedly inspected test sets. A match holdout alone cannot establish generalization to unseen players. Use a separate cohort for that claim.
4. Fit continuous feature normalization and any data-dependent threshold on training rows only. Save counts, means, scales, constant-column handling, units and training IDs. Score other splits with the frozen transform. Test labels stay outside the training loader.

## Reviewed groups v1

[ADR-011](../docs/decisions/ADR-011-match-partitions.md) defines the [planner](../src/synapse/datasets/splits/manifest.py). Supply a reviewed SHA-256, pseudonymous match key, leakage group key and inspection status per recording. Exact content duplicates collapse, retaining the stricter inspection status. Conflicting match or group claims and outstanding reviews stop the freeze. The caller must establish permissions and identity first.

The five-group rule takes precedence. For larger groups floor each quota, then assign leftover seats by decreasing fractional remainder with ties in train, validation, test order. Ten groups give 7/2/1. Keep inspected groups in training. Rank remaining keys by SHA-256 of the ASCII string `reviewed-groups-v1/<decimal seed>/<group>`, breaking ties by group key, and fill the three quotas in order.

Persist `Plan.encode()` bytes and `Plan.checksum` separately in the private version record. Rebuild with `verify` from the reviewed inventory, seed and verified parent. A revision keeps the seed, assignments and prior files, including retired holdouts. Mark a holdout used for tuning as retired. Its history remains in the manifest and it cannot reenter training or evaluation. Block if existing assignments leave no feasible allocation. The [tests](../tests/datasets/test_splits.py) cover refusal and reconstruction. The [private builder](../scripts/build_pilot.py) binds the split, code, parser locks, source digests and grants to a version. Verify receipts before reusing a completed group. The [pilot](../docs/experiments/mirage-pilot.md) requires exact slots at 16 Hz and a prior native tick for velocity.

## Time and validity

Default to an integer 62,500 µs grid. For anchor `t` take slots `t−31Δ … t` in the trailing interval `(t−2 s,t]`. The 32 timestamps span 1.9375 s from first to last. Target is `t+8Δ`. Require a single match, round, player, life and valid live segment through the label. Track reconnects, side changes, pauses, unavailable intervals and deaths as boundaries.

Set the grid origin from the first calibrated live timestamp of a segment, independently of future events. For the preceding 31 slots use the latest verified state no later than its slot and at most 31,250 µs old. Compute derivatives from actual elapsed source time. The primary comparison requires a recorded position exactly at the anchor and another exactly 500,000 µs later on the calibrated clock. No future interpolation. If coverage is inadequate, report the shortfall and revise the protocol before scoring.

For a separately declared sensitivity study only, allow the nearest target within ±31,250 µs, ties earlier, retaining the exact anchor. Record the realized interval in scoring metadata only. Never pool these scores with the exact-horizon pilot. Never bridge a discontinuity. Report exclusions by cause, timing and phase, including survival bias from deaths before the horizon. Maintain a past-valid anchor index independent of label eligibility. The training and scoring readers intersect it with valid target keys.

Support 4, 8, 16, 32 Hz and validated native times with lengths 16, 32, 64 or 128 as explicit profiles. Derive horizon by elapsed time. Reject profiles without adequate coverage or defined sample tolerance.

## Packaging and tests

Partition by version, split and match. Store compressed Parquet rows once and small valid anchor indexes, assemble windows lazily within a segment. Bound row groups, open shards and prefetch. Preserve lookback across batch boundaries without repeating anchors. A manifest binds source IDs, grants, build, parser, features, transforms, label, split, exclusions, schema, bytes, counts and file digests. Never mutate a published version.

Validate full and chunked output equality, exact boundary examples, reproducible assignment, empty partitions, bad hashes and isolated future mutations. Refuse mixed schemas or corrupt shards. Rebuild a new version from verified parents. See [Feature engineering](09-feature-engineering.md) and [Storage management](27-storage-management.md).
