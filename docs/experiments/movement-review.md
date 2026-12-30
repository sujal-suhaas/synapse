# Movement pilot review · 2026-12-31

The [registered experiment](phase-6.md) completed on the five-group Mirage pilot. The operator confirmed local training, checkpoint storage and evaluation. The authorization excludes disclosure. The public record therefore covers procedure, engineering checks and limitations. The [paired local view](../tutorials/forecasting.md) contains actual scores and example endpoints.

## Comparison and checks

On the Windows laptop described in [the ledger](../../state.md#b-environment-information), fit stationary, constant velocity and linear controls on CPU. The block QR and SVD fit reported deficient rank, as anticipated with redundant channels. Preserve the minimum-norm solution. Compare both neural architectures at seeds 17, 41 and 73 on the same anchors. All six trials produced a verified best checkpoint. Both networks passed noise-free learning, CPU and CUDA parity, hidden-state independence and the patience boundary.

The two real restart probes each repeated a held-back optimizer step in a fresh process. The checks compared indices, loss and output. The first feedforward run also survived an unplanned termination. Two thermal stops during the GRU trial preserved completed updates. Added minimum delays and increased sampling frequency between batches. This changes elapsed cost, so timings from these attempts do not establish a device speed ranking. The journal retains attempt-specific readings. No OS reboot or power-loss test was performed.

Freeze by validation, then produce all nine prediction arrays on the same past-valid anchors. Mark the split consumed before reading sealed labels. Compute errors only where the exact endpoint exists and independently verify each score with the scalar evaluator. The report contains pooled and per-match distances, median, p90, coordinate errors, support per slice and resource evidence. A first eligible example and the largest selected seed-17 miss expose the difference between typical and extreme errors. The latter is deliberately selected for inspection.

## Interpretation

Overlapping windows are dependent. Death and invalid intervals can exclude the future endpoint. A speed or turn slice does not identify the player's intent. No causal, population, pixel-only or live-control inference follows. The consumed split is historical for future work. Use new untouched groups for another confirmatory experiment. No fitting or selection followed scoring.

The [generated recovery and scoring test](../../tests/ml/verify_scoring.py) runs without source material. The private SQLite journal and digest-pinned excerpt remain local. Preserve the split marker, evidence, intermediate data and checkpoint versions. No model has been promoted or released.
