# First movement pilot · proposed protocol

**Original proposal.** The [dated Phase 6 protocol](phase-6.md) fixes the trial choices. The intended question is whether a 32-sample history reduces average 0.5-second horizontal endpoint error for a professional player in a held-out Mirage match compared with the strongest simple control.

## Cohort and blind boundary

1. Require five independent, authorized professional Mirage match groups that pass [field review](../../specs/07-demo-parsing.md). Lock the game-build policy, participant eligibility, annotation review and data-grant digest. Treat alternate recordings of one match as one group. If fewer than five groups qualify, stop at engineering checks.
2. Lock any group inspected during parser development, calibration or exploratory review to training or exclude it. Freeze the sorted group set and deterministic seeded permutation of the remaining groups. Record the algorithm, seed and exact assignment before generating examples. Use three training, one validation and one sealed test group. Fit normalization on training rows only. No label-dependent split balancing.
3. Use [the time grid](../../specs/08-dataset-engineering.md) with 32 slots ending at an exact recorded anchor t and an exact target at t + 500,000 µs. Test shifted target times separately and keep their offsets out of the inputs. Score every valid anchor at stride one. Reject discontinuities and unavailable labels identically across methods. Report rejection rates including deaths before the horizon and overlapping-window dependence.
4. Use only [audited self-state](../../specs/09-feature-engineering.md). No hidden opponent state, ID shortcuts or future masks. Before running confirm that perturbing hidden entities and later events leaves prefix features unchanged. Freeze masks, channel order and units.

## Controls and candidate selection

Evaluate stationary, last velocity, linear regression, feedforward network and the proposed [GRU](../../specs/10-neural-network-architecture.md). Use common anchors and unscaled scoring coordinates. Trial neural seeds 17, 41 and 73 are proposed in advance. Keep all runs, including failures. For each seed select the earliest epoch with minimum validation mean endpoint distance under the same patience and resource rules. Rank architectures by mean validation error across seeds. Break exact ties in favor of the cheaper measured method, then fixed listing order.

Select the strongest of the first three controls on validation, with the same fixed ordering for unresolved ties. Do not tune these choices after opening the test result. Lock all model and transformation digests. Produce predictions for all methods, record their digests and verify identical anchor support before joining sealed truth. Report neural scores per seed and the average of the scores. Do not silently replace that estimand with an ensemble.

## Decision and reporting

The primary score is equal-weight mean of match-level mean Euclidean endpoint distances. Positive paired improvement equals selected control error minus selected neural error. A strict positive change is a directional pilot finding only. A tie or worsening is a negative outcome for this pilot. A missing run, invalid split, failed recovery verification or different scoring support makes the primary comparison incomplete. Do not silently discard a seed.

Show pooled mean, median, p90, coordinate MAE and RMSE using [the metric definitions](../../specs/29-evaluation-metrics.md). Break down stationary, moving and turning slices and map regions using thresholds and zones frozen on training evidence. Show denominators. Keep exploratory views separate from confirmatory scores. Record training cost, p95 latency, peak memory, duration, checkpoint recovery, error examples and model complexity.

One held-out match cannot support a population interval. Seeds estimate training variability only. A broader claim requires new independent test groups, a practical threshold chosen before scoring and paired group-level uncertainty. A user-examined test set becomes historical if it informs tuning. The next confirmatory test must use new untouched groups.

## Minimal falsification checks

- A stationary path has zero stationary error. A constant-speed straight path has zero velocity error within numerical tolerance.
- Translate the start, true endpoint and predicted endpoint by the same vector. Displacement and score must be unchanged. This tests arithmetic only. A model using absolute position may predict differently after translation.
- Replacing the target with a future input column must trigger the leakage guard. Compare clean and shuffled training labels on varied independent synthetic trajectories with known predictable targets. Inspect held-out error across seeds. A model may memorize a tiny shuffled training set.
- Recompute one example manually, one complete match with a separate scoring path and one restored run against an uninterrupted CPU reference.

Use the [report template](TEMPLATE.md) and show why either the simple or learned method succeeded or failed. Keep real traces out of public files unless explicitly cleared.
