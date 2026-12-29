# Experiment title

Use the actual scientific question as the title. Replace the guidance below with verified observations. Mark fields as pending, unavailable with reason or inapplicable. Never fill missing values with zero.

## Registration

| Field | Required record |
| --- | --- |
| Identity | Experiment ID, run IDs, attempt IDs, date, UTC start and end, status, author or reviewer role |
| Question and hypothesis | One falsifiable prediction, null/control, why it matters and the decision this could change |
| Design | Primary outcome, units, direction, minimum meaningful effect, secondary measures, sample count and uncertainty method |
| Selection | Eligibility, exclusions, train/validation/test separation, selection rule, stopping rule, interaction or training budget and planned ablations |
| Data | Domain, dataset version and checksum, size in bytes and samples, independent units, rights status and approved split counts |
| Preparation | Parser and build, feature order, history, horizon, time tolerances, masks, normalization and leakage tests |
| Model | Architecture version, shapes, parameter count, initial weights, hidden state reset and compatible environment |
| Hyperparameters | Loss, optimizer, learning rate, batch and accumulation, clipping, regularization, precision, epochs, reward or curriculum and all random seeds |
| Reproduction | Git commit, dirty status, dependency locks, resolved versions, schemas, private input references, sanitized configuration and command |
| Hardware | Host class, OS, CPU, GPU, driver, runtime, available memory, storage budget and sensor availability |

## Execution and recovery

Record training duration, pauses, completed batches/episodes, throughput, p50/p95 inference latency, peak VRAM allocated and reserved, total device pressure, peak RAM, peak disk growth and thermal observations. Include checkpoints, interrupts, resume verification, divergence, OOM adjustments and all deviations from the registered design. Distinguish the original run from a changed treatment.

## Results

| Method and run | Split and support | Metric with units | Estimate and spread | Paired change vs baseline | Time and resources |
| --- | --- | --- | --- | --- | --- |
| Named control | Eligible count and group count | Prespecified primary score | Observed value with uncertainty or reason unavailable | Reference | Measured cost |
| Candidate | Same support or documented invalid comparison | Same primary score | Observed value with uncertainty or reason unavailable | Signed difference | Measured cost |

Include per-group comparisons, slices, failure counts, secondary metrics, independent checks and an explanation of any unavailable denominator. Add only measured, permission-cleared charts with axis labels, alt text, units, support and text equivalents. Keep a table even when a chart is present.

## Interpretation

- Describe observations, unexpected behavior, anomalous cases, competing explanations and limitations.
- State whether this evidence supports the hypothesis and its restricted scope. Explain what would falsify the interpretation. Include negative results.
- Record the recommended next experiment, the variable to change and what stays fixed.

## Reproduction and disclosure

List exact ordered setup, data verification, training, restore and scoring steps. Provide expected checksums or tolerance criteria and replay instructions for an authorized holder. Record any nondeterministic component. Confirm privacy review, rights scope, redactions, reviewer role and remaining obstacles to independent reproduction.
