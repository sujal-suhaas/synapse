# Speed and movement · exploratory protocol

2026-12-31 · P8 · [Label audit](../research/speed-labels.md) · Settings in `configs/models/behavior.json`

Predict an observed speed in world units/s at +0.5 s alongside horizontal displacement. The [Phase 6 test split](movement-review.md) is spent. This study is descriptive. The development baseline showed different persistence errors across initial speeds. Test whether conditioning the speed correction on that one observed quantity improves errors without sacrificing movement.

## Fixed comparison

- Select 2,048 evenly spaced past-valid anchors per match. Use 32 frames of velocity, speed, unit direction and moving flag. Exclude identity, team, map position, build, future support and annotations. Use a fixed 200 units/s speed scale and 100-unit displacement scale. No statistics from another group enter the input transform.
- Fit on three training groups, then evaluate on the existing validation group. Separately hold out each training group and fit on the other two. Validation never enters fitting. These related folds share data and cannot supply independent confidence intervals.
- Fit the median valid training speed and compare last-speed persistence. Both use constant velocity for movement. Neural models learn corrections to those velocity and speed forecasts. Use a flattened 192-value input, width 64 and SiLU. Start linear readouts at zero. Clamp final speed at zero for scoring.
- **Separate** trains two independent encoders with identical initialization. **Shared** reuses one encoder. Each averages two speed outputs. **Specialist** changes only that average to a choice between the same two outputs based on final observed speed below or above the 10 units/s boundary. The upper case includes equality. The specialist and shared network have equal parameter counts.
- Train all arms for five epochs at seeds 17, 41 and 73 with identical per-epoch shuffles, FP32, two CPU threads, batch 128, AdamW at 0.001 and decay 0.0001. Clip each module's gradient norm at one. Sum equally weighted Smooth L1 losses with beta 0.25 in scaled units, taking a mean over valid coordinates per head. Skip an empty head and skip an empty update. Keep the final weights. No model selection by epoch.

## Decision before fitting

Report sample coverage, mean absolute speed error, signed bias, errors by starting speed, mean Euclidean endpoint distance and paired deltas. For each held group average the three seeds. Retain the specialist for further study only if it reduces speed MAE versus shared by at least 2% with at most 1% movement regression on validation and at least two training holdouts. Also require each specialist single-window CPU p95 at most 5 ms and sampled process RSS below 6 GB. Measure 100 forward passes after ten warmups. Timings exclude loading. Sampled RAM is a process reading, not isolated model size. No promotion or public result follows from this exploratory gate.

## Reproduce locally

From a reviewed checkout with the selected private pilot, current rights, the locked CPU and parser environments and external power, use the following commands. Comparison repeats the audit. The first command is optional.

```powershell
.\.venv-cpu\Scripts\python.exe -I -B scripts/behavior.py audit
.\.venv-cpu\Scripts\python.exe -I -B scripts/behavior.py compare
```

Each attempt creates an immutable private directory under `checkpoints/behavior-v1` with its configuration, input and code bindings, audit, initial weights for comparison, per-fold summaries and checkpoints. Only a completed comparison publishes a digest-named local summary. Keep partial attempts for inspection and rerun from a fresh attempt after fixing the cause. Use `.\.venv-cpu\Scripts\python.exe -I -B tests/ml/verify_behavior.py` for generated checks without a recording.

## Private review

The protocol was frozen in `ac22e73` before fitting. All 36 fits completed. From the paired [local console](../tutorials/command-center.md), choose **Experiments → Speed study**. Switch between the validation match and three training holdouts. Change the seed to inspect a single fit. Select all speeds, either starting-speed range or movement. The chart compares errors on identical windows. The signed table averages all seeds in that group. A negative difference favors the first named design. Open CPU cost and speed bias for training time, parameters, latency, memory and signed error.

The overall decision requires validation and at least two successful training holdouts plus the cost bound. It stays fixed when you filter the chart. Retire means to keep the shared reference for this comparison. Retain means only that more study is justified. No result changes the active Phase 7 version. Exact support, exclusion breakdowns, errors, decisions and timings remain private. Read the [journal](../devlogs/012-behavior.md) for the verification boundary.
