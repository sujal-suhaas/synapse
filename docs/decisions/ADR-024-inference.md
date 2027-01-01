# ADR-024 · Check numerical equivalence before changing CPU inference

Accepted 2027-01-01 · [Study](../experiments/inference.md) · [Release limits](../development/readiness.md)

The [sampling-rate comparison](ADR-023-transfer.md) made the cost of degrading motion history visible. Can we reduce CPU work while keeping that history intact? Collecting another map changes source requirements. Replacing or retraining the model changes the forecast. Reducing precision could also introduce additional errors.

For the two general linear predictors, move per-feature standardization into their weights and intercepts once in memory. Use the same float64 features and parameters for both paths. Cache the original parameters as arrays too, so converting Python lists is outside both timings. Compare all paired predictions before timing and verify every timed output. Reject a nonfinite value or drift above the frozen limit.

The protocol in `configs/evaluation/inference.json` changes arithmetic order alone. Keep this optimization experimental. The timing target applies to the prediction call on a single host. A different model, feature width, numerical precision or processor needs new measurements. Production replacement would require an end-to-end benefit, retained correctness on qualifying independent evidence, and a separately reviewed rollout.

P14-M02-T001 remains a prerequisite for closing the long-term study. A private engineering trial on known data and a public source inventory can proceed without opening any new evaluation family. Neither qualifies a release.

## Replication decision

After P14 qualification, compare total saved-row to forecast time on the separate five-match cohort. Preserve the original gates on all calls and require the same thresholds on the complete forecasting path. Both processes missed the pipeline target even though isolated calls passed. Retain the current predictor and keep folding experimental. [Evidence and limitations](../experiments/inference.md#five-match-replication).

## Release identity

The owner authorized a source-only v1.0.0 GitHub release. Changing package versions would alter the locks pinned by model and simulation manifests and prevent verification of prior studies. Use the Git tag and exact commit for source identity. Preserve both development package versions and publish no registry package. A future package version change needs a reviewed migration for those manifests.
