# Preserving motion history at lower CPU cost

The [recorded comparison](transfer.md) identifies an important constraint. Dropping recent observations changes the velocity estimator. An engineering test should hold that estimator constant while measuring a less expensive prediction path.

For the [Phase 13 regressions](../experiments/recorded-teams.md), each input row is standardized before a matrix multiplication. For each feature divide its weight row by the stored training scale. Subtract the product of the training mean and this new matrix from the original bias. Each prediction now needs a matrix product and an addition. No private parameter values enter the source tree.

This identity applies to a fixed affine map with finite coefficients and strictly positive scales. It says nothing about image encoders, recurrent networks or simulator policies. Even with identical algebra, floating-point operation order can affect rounding. Check the original saved predictor, a cached reference and the transformed version against the same [transfer sample](../experiments/transfer.md).

Keep the existing source grants, in-memory transformations and validation-only reader. No new model fitting, additional dataset, recording, simulator trial or independent generalization claim. See [ADR-024](../decisions/ADR-024-inference.md) for alternatives and reconsideration criteria.

## Follow-up on independent inputs

The [replication](../experiments/inference.md#five-match-replication) keeps forecasts and precision fixed while accounting for row loading, feature construction and setup. Savings on a small fraction of the total work do not establish useful overall savings. Profile the remaining preparation cost before further arithmetic changes.
