# Mirage dataset pilot

**2026-12-30 · P4 and P5 · Private preparation complete.** The [review guide](../tutorials/private-pilot.md) covers local verification. No forecast was fitted or scored.

## Population and evidence

The owner supplied archives and confirmed private extraction, analysis and dataset preparation with no expiry. This review relies on the owner's confirmation. It grants no training, redistribution or publication of recordings, identities, measurements or derived data. The earlier developer fixtures remain intake-only.

The design uses one Mirage recording per independent match. Review archive checksums, member checksums, map, distinct match identities and catalog bindings before parsing. Freeze five groups with seed 17 into three training groups, one validation group and one sealed test group. Reserve inspected examples for training. Structural checks cover every split. Visual and reader comparisons use training only.

## What passed

- On Windows x64 with CPython 3.12.16, [the selected profile](../decisions/ADR-013-private-pilot.md) covered builds 10680 and 10752, protocol 14141. For each, compare one live training round to the reference reader and inspect native rows at freeze end, one second later, deaths and round end. Sampled position, side and ordered death checks agreed. Ignore a leading tick-zero end outside live play. Check clock origin, progression and duration per recording.
- Each group has Zstd Parquet tables for rounds, deaths, replay, observations, anchors and labels plus quality counts. A second build reproduced the group outputs and training transform byte for byte. The separate reference check reconstructed anchor keys and displacements, compared transformed terminal frames and checked full windows at segment and batch edges.
- Compare row groups of 8,192, 32,768 and 65,536 with zero, one and two groups of read-ahead on one training group. The selected layout uses 32,768 rows per group. This trial gives no general throughput guarantee.
- Verify permission changes, interrupted builds, damaged files and holdout rejection with [generated tests](../../tests/datasets/test_pilot.py). The private browser check covered repeated seeking and removal of the review when unavailable.

Exact exclusions, coverage, timings, resource samples, input bindings and hashes stay in the private version and local evidence directory. The [console](../tutorials/command-center.md) shows aggregate counts only on the paired host.

## Limits

Ambiguous round ends are excluded. Death and discontinuity censor future labels. The preview deliberately selects two continuous survivors, which biases the displayed paths. A death marker may belong to another player. World coordinates are precise replay proxies. No map artwork, verified floor geometry, physical controls or player visibility can be inferred from them. A single held-out match gives no evidence of generalization to unseen players. Training and evaluation require separate review.
