# 09 · Feature engineering

[Index](README.md) · P5 · causal inputs · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Four views and one clock

| View | Reader | Permitted content |
| --- | --- | --- |
| Replay | Audit and explicitly marked spectator visualization | Full recorded evidence, with reliability fields and original timestamps |
| Observation | Policy and forecast encoder | Whitelisted self-state available no later than the current slot |
| Label | Supervised objective only | Future displacement, horizon, validity and quality, joined by anchor key outside inference |
| Evaluation truth | Scorer and explicit reveal after forecast | Frozen future positions, outcome, evaluation groups and diagnostic slices |

Every feature has a versioned definition, input lineage, units, availability timestamp, transform, validity rule and inference equivalent. Include schema tests that fail on unknown columns. Keep IDs, split, outcomes, dropped-window reasons and future-valid flags outside the tensor.

## Pilot self-motion v1

Use world axes and seconds, with +Z vertical after calibration. Keep raw values for debugging. The [encoder](../src/synapse/features/motion.py) differences adjacent native ticks. Moving means speed above 0.000001 world units/s. Duck amount at least 0.5 means crouched. Grounded inverts the airborne flag. Standardize the first six channels using population statistics over unique training observations and unit scale for constants. Absolute world pose and velocity are self-state proxies, potentially more precise than human perception. Report this limitation and run a relative-position ablation. No claim of pixel-only observability.

| Offset | Value | Rule |
| --- | --- | --- |
| 0–2 | X, Y, Z | Training-standardized own position. Reject nonfinite values. |
| 3–5 | VX, VY, horizontal speed | Verified causal velocity in world units/s, otherwise backward difference using a prior valid same-segment sample and actual positive source-time difference. Flag the chosen method in the profile. |
| 6–8 | Unit VX, unit VY, moving flag | Divide by speed only above the declared stationary tolerance. Else use zero direction and clear the flag. |
| 9–11 | Sine and cosine of yaw, pitch divided by 90° | Validate angle convention and limits. Convert degrees before trigonometry. |
| 12–15 | Crouched, grounded, two known-value masks | Binary values. Fill unavailable optional flags with zero and clear their corresponding masks. |

Fit scaling for channels 0–5 on distinct training rows. Use scale one on a constant channel and flag it. A feature unavailable across a build triggers review and a new schema if removed. Derivative estimates may need a pre-window row. Exclude the anchor when that row is needed and unavailable.

## Exclusion and adversarial checks

Exclude all opponent and teammate state initially, hidden inventory or health, spectator overlays, forthcoming events, final scores, action labels, remaining life and centered smoothing. Geometry, field of view, occlusion, smoke, flash, audio and communication are unresolved for reconstructed visibility. An approximate ray cast alone cannot authorize a feature.

Hold the prefix and training transform fixed. Mutate later records, hidden positions, match outcome and validation/test extrema. Earlier features and training statistics must remain identical where their source rows are unchanged. Test angle wrap, stationary division, stale timestamps, changes at chunk edges and an intentionally leaked column. Reject a feature until its tests pass. See [Map intelligence](16-map-intelligence.md).
