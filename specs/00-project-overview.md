# 00 · Project overview

[Index](README.md) · Foundation · [Delivery plan](../IMPLEMENTATION_PLAN.md)

SYNAPSE is a local research platform for learning from authorized Counter-Strike 2 replays, consenting human demonstrations and an original, observable simulation. Its first result should be a reproducible comparison anyone can interpret by looking at one trajectory.

## First experiment

Given a single player's last 32 self-state samples at 16 Hz on Mirage, forecast the horizontal displacement 0.5 s ahead. Compare staying still, continuing at the last velocity and a fitted linear model with a feedforward network and a small recurrent network. Partition by independent match groups, fit statistics on training matches only and lock the evaluation set. Report errors even when the simplest rule wins.

A forecast describes a possible endpoint. To claim control, a policy must consume legal observations, choose valid actions and survive closed-loop evaluation in the original simulator. No module sends actions to a game client.

## Who uses it

- A researcher inspects data quality, freezes a split, reruns a configuration and traces each reported number back to a manifest and checkpoint.
- A learner hides a future path, commits two forecasts, reveals the real endpoint and explores why errors increase on turns.
- A maintainer resumes from [the ledger](../state.md), verifies contracts independently and changes a parser or machine without invalidating past experiments.

## Boundaries and milestones

P0 produces specifications, research, validation and a local Git checkpoint. The owner reviews it before implementation. P1–P2 establish laptop measurements and a small operating interface. P3–P5 produce a rights-checked, inspectable dataset. P6–P7 deliver the first comparative report and educational tools. P8–P15 are conditional research branches. See the [roadmap](../ROADMAP.md).

Public material stays limited to safe code, synthetic examples, documentation and cleared aggregate findings. Real demos, personal traces, models and private metadata stay local. An absent data grant blocks the professional result, while synthetic development can proceed within authorized phases.

## Evidence of success

A reviewer can identify the split, the permitted inputs, the exact time horizon, the strongest baseline, the resources used and how to reproduce or challenge a conclusion. A negative finding with verified methodology counts as progress. Start with [Requirements and release evidence](02-requirements.md), [Dataset engineering](08-dataset-engineering.md) and [Evaluation metrics](29-evaluation-metrics.md).
