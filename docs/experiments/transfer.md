# Sensitivity to sampling rate in a recorded Mirage match

2027-01-01 · P14-M01-T001 completed · P14-M02-T001 blocked · [Run locally](../tutorials/transfer.md)

The later [qualification study](qualification.md) reports separate simulator results and the remaining failure on unseen layouts. The report below describes the earlier recorded comparison.

## Scope and frozen choices

How does a 4 Hz observation stream affect an 8 Hz movement forecaster? Use one previously inspected validation match from the approved HLTV pilot. The source is the recorded live replay. No simulated gameplay, generated motion, video samples or new training enter the study. The original training families, prior test and earlier [visual](beacon.md) and [behavior](behavior.md) studies supply no evaluation rows.

The [worker](../../scripts/bench/transfer.py) checks the frozen protocol in `configs/evaluation/transfer.json` and the latest approved [Phase 13 parent](recorded-teams.md). It verifies whole-match membership, grants, source and replay checksums, clock, versions and model binding. It uses the existing general shared self-only and teammate regressions, plus a constant recent velocity control. No specialist selection or tuning. Keep model weights and normalization fixed.

## Pairing

The [scorer](../../src/synapse/evaluation/transfer/paired.py) independently rebuilds 4 Hz histories from every other observation. It checks the matching 8 Hz positions, segments, timestamps, side, target, 250 ms velocities, teammate context and 2v2 membership. Any mismatch stops the run. The probe estimates the most recent velocity over 250 ms because the 125 ms position is unavailable. Recompute speed and speed interactions. Both use the preceding 500 ms and predict horizontal displacement over the next 500 ms. Require one living teammate. Identify 2v2 moments before excluding invalid future endpoints. These conditions favor surviving players.

Compute mean Euclidean endpoint error per eligible player window in world units. Separately compute paired 4 Hz minus 8 Hz differences, average within each round and weight rounds equally. A positive gap means worse predictions at 4 Hz. Use the same sampled round indices for all three predictors in each slice, 2,000 draws with replacement, NumPy default generator seed 1401, percentile bounds 2.5 and 97.5. Omit bounds for one round and omit estimates for empty slices. Overlapping windows and repeated players make the observations dependent. These intervals describe within-match variability only.

## Evidence and limitations

The private CPU run and repeat agreed on manifest, ordered anchor digest, eligible support, errors and intervals. Exact match outcomes and resource measurements stay in the local report. The report includes elapsed seconds, single-pass batched forecast time per rate and sampled parent RSS in bytes. It excludes parser child memory from the parent measurement. Runtime and memory are observations, outside the equality check. The comparison tests sampling sensitivity without measuring a change in wall-clock performance. Keep the original 8 Hz reference for the current pilot.

The [compatibility review](../research/transfer.md) excludes video-to-demo and simulation-to-demo scoring. At the time of this pilot, 5v5 and historical qualification were still pending. The subsequent [simulator study](qualification.md#objective-priority) passed. Level 12 requires untouched layouts and matched familiar controls under [the curriculum](../../specs/13-curriculum-learning.md). No panel was opened or retired. This study supplies no independent transfer estimate or model promotion.

The [later five-match study](independent.md) evaluates the frozen movement models on separate recordings. The pilot above remains validation evidence.
