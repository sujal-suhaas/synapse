# How far off was the forecast?

**A paper exercise for the planned Prediction explorer.** Work through one invented trajectory with a pencil. The values below are chosen for easy arithmetic. No demo, trained network or running application is involved.

## Freeze the clock

Suppose the player is at `(100, 40)` in horizontal world coordinates. They have been moving east at 80 world units per second. The question is where they will be **half a second later**.

Think of the history as 32 marked instants on a ruler. Adjacent marks are 1/16 second apart. The last sample is the prediction time `t`. The first is at `t − 31/16 s`, so the marks cover 1.9375 seconds inside the trailing two-second interval. Count eight more intervals from `t` to the target. Keep that part of the ruler covered.

| Time relative to prediction | X | Y | What is available |
| --- | ---: | ---: | --- |
| −0.1250 s | 90 | 40 | Observed |
| −0.0625 s | 95 | 40 | Observed |
| 0 s | 100 | 40 | Current position |
| +0.5000 s | Hidden | Hidden | Reveal after committing forecasts |

The table shows the last three history samples. The final step covers 5 units in 0.0625 seconds, consistent with the stated velocity. A bucket with no reliable position is a gap. A real trial needs the entire [valid history and target](../../specs/08-dataset-engineering.md).

## Write down three guesses

1. **Stay put.** Forecast zero change. The endpoint is `(100, 40)`.
2. **Keep moving.** Multiply velocity by time. The displacement is `(80, 0) × 0.5 = (40, 0)`. Add the current position to get `(140, 40)`.
3. **Try a turn.** For this exercise, write a hand-picked displacement of `(26, 12)`. The endpoint is `(126, 52)`. A trained network would supply two displacement values in this same format.

Circle the guess you expect to be closest before opening the solution. Each guess specifies an endpoint. Many different paths could reach it.

<details>
<summary>Reveal the endpoint and check the arithmetic</summary>

In this example the player reaches **(123, 56)**. Subtract the actual endpoint from each forecast. The length of that difference is the endpoint error.

| Guess | Difference in X and Y | Distance computation | Error in world units |
| --- | --- | --- | ---: |
| Stay put | (−23, −16) | √(529 + 256) | 28.02 |
| Keep moving | (17, −16) | √(289 + 256) | 23.35 |
| Try a turn | (3, −4) | √(9 + 16) | 5.00 |

The third guess lands 3 units too far east and 4 units too far south if positive Y points north. It beats the velocity guess by about 18.35 world units on this anchor. The prediction task is scored in world coordinates even if the plot has an inverted screen Y axis.

**Try a counterexample.** Keep the same history but let the actual endpoint be `(140, 40)`. The velocity guess now has zero error. The third guess misses by `√340 ≈ 18.44`. Relative improvement over a zero-error baseline is undefined.

</details>

## What changes in the planned explorer?

Use a permitted development example. Select a player, match, round and timestamp. Read the split and model version. Inspect the feature values at the vertical time marker, then choose the models and baseline together. Commit forecasts before choosing **Reveal endpoint**. Compare the coordinate table, residual line and error value. Changing the timestamp starts a fresh comparison.

An actual training study also includes a fitted linear control, a feedforward network and a recurrent network. A single striking example cannot establish a winner. Look for the fraction of examples that were eligible, mean and tail errors, and effects across independent matches. The first five-match pilot reserves only one test match. That limits how far its result can generalize.

Continue with the [workspace design](../architecture/command-center.md), [feature definitions](../../specs/09-feature-engineering.md) and [scoring rules](../../specs/29-evaluation-metrics.md).
