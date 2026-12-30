# Phase 8 · Can speed be labelled reliably?

Use one observable outcome, horizontal speed at the tick half a second after a valid history. It is the magnitude of the last native horizontal position difference multiplied by 64 on the [verified builds](../experiments/mirage-pilot.md). It does not establish movement keys or intent. Jump, fire, utility, tactical roles and objective decisions remain excluded for lack of verified labels.

## Agreement and selection

The [independent reader](../../scripts/datasets/native_speed.py) uses native replay positions and checks tick continuity and side within each segment. It reconstructs the 16 Hz grid from every fourth tick, then checks all keys and speeds against the stored observation projection. This checks the derivation twice from one recording. It cannot establish an independent human annotation or catch a shared source defect.

The gate in `configs/datasets/speed.json` requires both supported builds across four distinct development matches, both sides per match, exact keys and native agreement within 0.000001 world units/s. Require at least 512 valid labels and 80% coverage per side. Separate histories below 10 units/s from faster histories, requiring at least 32 labels in each side and speed stratum. These floors reject sparse comparisons. They do not certify representativeness. Team side is the only verified role-like field. No tactical role is imputed.

Preserve anchors with unavailable futures, including segment ends. Count missing labels by match, build, side and starting speed. A gap can follow death or a clock break. Accuracy is conditional on observing an endpoint, which can favor surviving players. Audited strata and costs remain in private `audit.json`. The [model procedure](../experiments/behavior.md) takes a fixed sample of past-valid anchors before applying the masks.

## Expansion decision

The existing permission covers local analysis, fitting and evaluation of the reviewed cohort. Revalidate the selection and grants before the audit and during fitting. No newly admitted groups. No new test claim. Use only train and validation projections. The old test match contributes no histories or labels.

Record actual projected table bytes per development group and the largest registered demo size. Inflate each maximum by 50% for planning. Bound potential additions by remaining category quotas and volume space after outstanding holds, a 75 GB reserve and a staging pair. This upper bound excludes provider packages and unknown acquisition overhead. Require a new source review and measured acquisition budget before adding anything. Keep a separate 800 MB checkpoint reservation for the bounded run.
