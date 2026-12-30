# 11 · Imitation learning

[Index](README.md) · P6–P8 · learning from demonstrations · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Implemented Phase 8 scope

[ADR-016](../docs/decisions/ADR-016-behavior.md) selects verified native speed at the 0.5-second horizon. Check the two supported builds and both team sides, reject mismatches, and exclude unverified tactical roles. Use [masked supervision and paired holdouts](../docs/experiments/behavior.md) with a fixed CPU budget and a single speed-routing change. Keep all pilot results exploratory and private.

## Label quality before new heads

The initial task is supervised forecasting. Demonstration-to-action learning requires credible action labels and a matching action space. Many controls can produce the same observed path. Keep motion outcomes, inferred decisions and voluntary input evidence separate. Log source, confidence, ambiguity and missing count per target.

| Proposed head | Evidence and objective | Test against |
| --- | --- | --- |
| Direction and speed | Mask direction at rest. Use circular distance or unit-vector loss and robust speed regression. | Last measured direction, speed and constant velocity |
| View change | Wrapped angle deltas from past orientation to a labelled horizon. Use periodic yaw loss and bounded pitch error. | No change and last angular velocity |
| Crouch, jump, fire | Only verified states or timestamped events. Binary cross entropy per valid head. Audit imbalance and threshold choice. | Base rate, persistence, precision-recall and calibration |
| Weapon, utility, rotation, objective | Versioned categorical taxonomy, explicit unknown class or invalid mask. Use cross entropy only for reviewed intervals. | Most common valid option, role-conditioned baseline and confusion matrix |
| Positioning and engagement | Document regions and decision windows with annotator agreement before fitting. | Frequency and simple route rules on the same eligible anchors |

## Experiment ladder

Keep the P6 split and manifest for descriptive comparisons. Once previous test results have informed design, use fresh untouched groups for any confirmatory P8 claim. Train each head separately, then compare a shared temporal representation with weighted masked losses. Normalize over valid examples per head. Skip a missing head without inventing a negative. Report each metric, data coverage and effect on movement. Freeze a reference backbone before testing specialists, role-conditioned models, experts or hierarchical policies.

Expand only after per-stage resource and rights review. Compare professional, personal and simulated cohorts separately. Register explicit mixing probabilities summing to one, realized counts and per-domain validation. Personal learning requires [consented recording](15-computer-vision.md), a local-only comparison and withdrawal handling. A mixed training run cannot claim improvement on a domain it did not evaluate independently.

## Closed-loop limit

A predictor trained on expert histories may encounter unfamiliar states when controlling a simulator. Test short and longer rollouts against scripted scenarios. For incompatible actions, gather original simulator demonstrations or evaluate an encoder with a newly trained head. Keep offline RL deferred until logged actions, rewards, coverage and independent evaluation make it defensible. See [learning evidence](../docs/research/learning-from-trajectories.md).
