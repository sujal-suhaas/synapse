# Independent Mirage movement evaluation

On 2027-01-01 all five approved HLTV matches contributed to the Phase 14 comparison. Each was disjoint from the pilot by reviewed match identity and DEM digest. The team model had a small equal-match advantage over constant velocity at 8 Hz, driven by one match. The paired interval included zero. Sampling at 4 Hz increased team error in every match. Keep the current model decision. The [separate simulator study](qualification.md) still fails the second level 12 panel.

## What was measured

The fixed protocol in `configs/evaluation/independent.json` compares constant velocity, the shared self-only predictor and the teammate predictor on identical player windows at both rates. The target is horizontal displacement over 500 ms. Report mean Euclidean error in world units for each match, the equal-match mean and the window-weighted estimate separately. The difference from the known validation score also includes changes in match composition. No fitting, tuning or access to pilot test rows.

Use 10,000 paired whole-match draws with seed 1402 and the 2.5th and 97.5th percentiles. Five groups provide limited precision. Treat the intervals as descriptive. Overlapping windows are correlated. Report the 2v2 subset separately. Formation results condition on complete surviving groups. Public match outcomes may have been visible at discovery. This study supports no claims about winning, audiovisual alignment or autonomous play.

## Intake and recovery

- The prior 1 GiB limit rejected a long DEM. Select the exact Mirage member after verifying the package. [ADR-026](../decisions/ADR-026-independent.md) records the bounded change.
- The initial four-million-row check counted non-live ticks. Allow up to eight million native rows in this reader only and keep the four-million live limit. The raw check follows native allocation. Monitor the process tree during parsing.
- A restarted round can leave an unmatched freeze. Keep only unambiguous freeze and end pairs that agree with the Awpy reference. Compare first-round death order and sampled positions at 1 Hz. This check covers a sample of coordinates. Both adapters use related parsing code.
- Nullable team metadata widened the native column to floating point. Select exact playing sides before conversion. Reject any retained round disagreement or missing support. Preserve incomplete attempts outside Git.

## Verification

The Windows CPU preparation used sequential isolated readers. The first score and two independent executions of the repeat command agreed on anchors, predictions and statistics. These runs used the same panel. Exact results, support and resource observations remain private. Worker memory samples at match boundaries can miss short peaks. The development audit also sampled the process tree during a repeat.

Follow [the local instructions](../tutorials/transfer.md#independent-recordings). Further transfer qualification requires a new simulator design reviewed against the original criteria. Preserve both failed and successful evidence.
