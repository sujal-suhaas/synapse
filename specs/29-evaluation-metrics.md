# 29 · Evaluation metrics

[Index](README.md) · P4 onward · metrics contract · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Endpoint forecast

Let `e_i=(predicted XY − actual XY)` at 0.5 s for the same eligible anchor. Because the starting point is shared this also measures displacement error. Keep native horizontal world units and avoid unverified conversions.

| Metric | Definition and interpretation |
| --- | --- |
| Endpoint error | `d_i = sqrt(e_x² + e_y²)`. Lower is better. Report mean, median and 90th percentile. |
| Coordinate MAE | `sum(abs(e_x)+abs(e_y))/(2N)`. Also show each axis. |
| Coordinate RMSE | `sqrt(sum(e_x²+e_y²)/(2N))`. Label explicitly to avoid confusing with root mean squared Euclidean distance. |
| Primary comparison | Compute mean distance per match group then average groups equally. Report pooled figures separately. |
| Improvement | Paired baseline minus candidate error, positive favors candidate. Report relative reduction only when the baseline is positive. |

Use linear interpolation between sorted values at zero-based rank `q(N−1)` for quantiles. For a single error (3,4) expect distance 5, coordinate MAE 3.5 and coordinate RMSE √12.5. An empty group has no score and a reason. Do not omit invalid predictions to improve results. Fail a comparison if eligible anchor support differs.

## Selection and uncertainty

Use validation to choose the strongest mathematical control and one neural finalist. Freeze configuration, epochs, selection procedure, seeds and predictions before scoring the test set. Show all preregistered methods without reselection. Report naïve stationary, last velocity, linear, feedforward and GRU results. Break down by movement type, native region, phase, group and data quality with counts and missingness. Keep post-hoc analyses labelled.

Five groups provide a pipeline pilot with one test group. No population inference or uncertainty manufactured from overlapping windows. With enough independent groups resample whole groups and pair predictions within draws. Show seed and group variability separately, confidence method and practical effect threshold. Use the [prespecified protocol](../docs/experiments/movement-protocol.md).

## Other domains

Use coverage, field disagreement and valid-window yield for data. For simulation report goal rate, time, path excess, safety, side balance and independent opponent results alongside training reward. For vision measure classification/detection, alignment and latency on held-out sessions. For teams compare matched lineups, cooperation and retention. For hardware report sustained throughput, latency percentiles, memory peaks, failures and sensors available. Always attach units, sample count, version, split and comparator.

## Independent Phase 14 recordings

Freeze five evaluation-only matches disjoint from the pilot before scoring. Verify grants, parser profiles, archive and DEM identities, model and row receipts. Require identical anchor and target support for the 8 Hz and 4 Hz 500 ms forecasts. The primary statistic is the equal-match mean of horizontal Euclidean error. Report pooled scores separately. Pair comparisons within whole-match resamples. A missing stratum remains unavailable. Retire all five at manifest creation. Changed inputs invalidate verification. See [the protocol and interpretation](../docs/experiments/independent.md). Keep level 12 simulation acceptance independent.
