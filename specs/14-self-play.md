# 14 · Self-play

[Index](README.md) · P11 · bounded local league · [Delivery plan](../IMPLEMENTATION_PLAN.md)

The [implemented trial](../docs/experiments/meridian.md) uses three bounded tabular generations, an original simultaneous duel and three evaluation scripts. [ADR-019](../docs/decisions/ADR-019-meridian.md) separates the study pointer and curriculum. [Operator commands](../docs/tutorials/arena.md) cover training, replay and rollback. Pin every generation, draw list and evidence file, cap studies at eight and refuse an incompatible resume. G1 is the initial incumbent of this independent league. G2 must also pass fresh destination panels because no earlier curriculum level was earned.

## Population and selection

Freeze a policy, preprocessing, environment contract, reward version, seed set and digest together. Keep immutable references to the current candidate, champion, prior champion, a bounded set of historical opponents, fixed scripts and randomized controls. Reject incompatible observations or action vocabularies before scheduling. Pin references used in reports.

Start with a configurable opponent mixture of 40% recent historical policies, 30% diverse older snapshots, 20% scripted and 10% randomized. A missing bucket redistributes its mass proportionally across eligible buckets and records the effective distribution. If none remain, stop with an actionable reason. Record sample seed, chosen opponent and side. Use separate training and evaluation pools. A candidate cannot choose its own promotion panel.

## Training a generation

Freeze the current champion, training pool, seed manifest and interaction budget before updating a separate candidate. Collect rollouts against sampled frozen opponents, update only the candidate and checkpoint the sampler cursor, optimizer and generation ID. Confirm all opponent digests remain unchanged. Freeze the resulting candidate under a new immutable version before the paired evaluation. Exclude the evaluation draw list and evaluation seeds from optimization. The next generation samples only from approved snapshots under the retention limit.

## Match records and ratings

Fix a paired seed and swap sides. Record policy versions, layout, outcome, duration, objective metrics, behavior summaries, invalid episodes and replay digest. Count a win as 1, draw 0.5, loss 0. Start comparable cohorts at 1500 and test `K=16`. Expected score for A is `1/(1+10^((ratingB−ratingA)/400))`. Apply equal opposite deltas in a deterministic match order. Do not mix incompatible environments.

Display raw win/draw/loss counts, sample sizes, head-to-head matrix, side effects and uncertainty alongside rating. Watch for cycles where A beats B, B beats C and C beats A. Compare route occupancy, action entropy, goal completion, opponent concentration and old-scenario regression to detect repetitive behavior or collapse.

## Promotion and recovery

Before a trial freeze at least 50 side-swapped pairs versus the champion and an independent panel of at least three historical or scripted opponents. Average the candidate’s two side-swapped scores for each seed against the incumbent. Bootstrap complete seed pairs and require the lower 95% bound on the candidate’s mean score to exceed 0.5. Also require no historical-panel score regression above 10 percentage points relative to the incumbent on identical seeds and sides, intact curriculum retention and no invalid episodes. Otherwise retain the incumbent. Small samples can be inconclusive.

Promotion moves a pointer atomically with a reason. Rollback restores the last verified pointer without rewriting results. Bound storage using [Model management](25-model-management.md) and [Storage management](27-storage-management.md). Test replay determinism, equal-rating draws, duplicate match receipts, cyclic results, missing opponents, interrupted promotion and rollback. The arena must replay saved matches without invoking training.
