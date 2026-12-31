# Experiment index

[CPU inference](inference.md) · Paired predictions and timing with frozen models.

[Recorded rate sensitivity](transfer.md) · Frozen motion predictions on the same Mirage moments.

[Recorded Mirage teams](recorded-teams.md) · Private HLTV forecasts and actual 2v2 windows.

[Crosswind](crosswind.md) · Two teammates, nine controllers and a failed first panel.

[Beacon Lane](beacon.md) · Three visual encoders, independent clock anchors and matched probes on generated images.

[Meridian duel league](meridian.md) · 384 training episodes, 1,000 held-out duels and paired promotion evidence.

[Original relay comparison](relay-policy.md) · CPU PPO, cloning, warm starts and evidence for eight curriculum gates.

The [private Mirage pilot](mirage-pilot.md) passed dataset verification. See the [dated comparison protocol](phase-6.md) and [operator guide](../tutorials/forecasting.md).

| Protocol | Question | Status | Result |
| --- | --- | --- | --- |
| [Movement pilot](movement-protocol.md) | Does history improve the 0.5-second endpoint estimate on one held-out Mirage match? | Scored once | [Private review procedure and limits](movement-review.md) |
| [Speed and movement](behavior.md) | Can observed speed guide a specialist without degrading movement? | Exploratory comparison complete | [Private review](behavior.md#private-review) |

## Recording an experiment

1. Assign a unique opaque experiment ID in the local registry and name the question. Use one run ID per configuration and seed, with attempt IDs for interruption history.
2. Copy the [report template](TEMPLATE.md) to a uniquely named Markdown file when a real experiment exists. Fill in hypothesis, primary score, eligibility, stop conditions, resource budgets and selection rules before accessing test results.
3. Preserve raw traces and private provenance locally. Use public-safe cohort summaries, digests where permitted and reproduction steps for an authorized holder. Require an independent check for identifiers, asset rights, private paths, secret values and sensitive examples.
4. Add one index row per reviewed report with date, status, question and link. Distinguish proposed, running, incomplete, negative, inconclusive and supported findings. Do not replace an old finding when a later run changes the conclusion. Link amendments and reasons.

See [experiment management](../../specs/24-experiment-management.md), [scoring](../../specs/29-evaluation-metrics.md) and [benchmarks](../benchmarks/README.md).
