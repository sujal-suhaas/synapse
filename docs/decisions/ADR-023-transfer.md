# ADR-023 · Compare recorded sampling rates on the same clock

Accepted 2027-01-01 · P14-M01-T001 · [Boundaries](../research/transfer.md) · [Evidence](../experiments/transfer.md)

## Question

The owner requested real data. The [recorded team models](ADR-022-recorded-teams.md) have verified world coordinates and a fixed horizon. The reviewed video lacks alignment anchors, and the simulator uses a different observation space. What can be measured without guessing a correspondence?

## Options and decision

- Comparing game recording pixels to world positions would require camera geometry, visibility labels, matching identity and independently verified timestamps. Those inputs are missing.
- Comparing simulated wins to demo movement error would mix outcome definitions, physical units and information available to the forecaster. The larger team gate is also closed.
- Recomputing motion from a lower sampling rate keeps the player, moment, endpoint, coordinate system, checkpoint and team support fixed. It can quantify sensitivity to the time between observations within an inspected recording.

Use the third option. Freeze the 8 Hz reference and 4 Hz probe, a 500 ms horizon, overlapping eligibility, a constant velocity control and two recorded regressions. Compare only moments present on both clocks. Report both window and round weighting. The slower observation cannot identify instantaneous velocity. Its longer average is the change under study.

## Consequences

This yields a repeatable local comparison with no new training or source acquisition. It cannot test a fresh match, visual perception, intervention or transfer to another environment. Use synthetic data only for isolated correctness tests. Keep the Phase 14 independent task blocked until the [team gate](../experiments/crosswind.md) passes and a separate, eligible panel exists. Revisit specific unsupported mappings when the evidence in the compatibility table becomes available.
