# 10 · Neural network architecture

[Index](README.md) · P6 · falsifiable forecaster · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Shapes and objective

A batch contains float32 `[B,32,F]` and a separate `[B,2]` displacement in native horizontal world units. Use `F=16` only after the [feature audit](09-feature-engineering.md). The target is `p(t+0.5) − p(t)` in XY. Add the unscaled current XY to an output to recover its endpoint. Retain raw targets for independent evaluation.

Start with coordinate-mean squared displacement loss. Log endpoint error separately. If robust loss or target scaling is investigated, change one factor and preserve an inverse transform. Ignore invalid targets by dataset exclusion before batching. Refuse empty batches and nonfinite tensors.

## Contenders in order

1. Zero displacement.
2. Current verified horizontal velocity multiplied by 0.5 s.
3. Least-squares linear regression on the flattened history with intercept. Detect rank deficiency and report solver and tolerance.
4. Flattened-history feedforward network, 128 hidden units, SiLU, dropout and two linear outputs.
5. Per-slot linear `F→256`, LayerNorm, SiLU, linear `256→128`, one unidirectional GRU with 128 hidden units, final hidden representation, explicit dropout and a linear `128→2` head. Reset state per independent window. Avoid relying on between-layer dropout in a single recurrent layer.

For the GRU profile the parameter count is `256(F+1) + 512 + 257×128 + 3×128×(128+128+2) + 129×2` with two GRU bias vectors. Compare it to actual model metadata. No bidirectional state or later-frame features. Defer LSTM or a small causal Transformer until a memory or long-history hypothesis is stated and measured.

## Implemented trial

The [Phase 6 protocol](../docs/experiments/phase-6.md) fixes the first bounded trial at batch 512 and eight epochs, retaining patience five. The [networks](../src/synapse/models/movement.py) use fresh hidden state per window. The [engine](../src/synapse/imitation/engine.py) uses deterministic FP32 optimization.

## Starting proposal, subject to measurements

AdamW, learning rate 0.0003, weight decay 0.0001, batch 32, dropout 0.1, gradient norm clip 1.0, 50 epoch cap, patience 5 full validation epochs. Use FP32 first, then AMP only after a stability comparison. Select by lowest validation mean endpoint error, earliest epoch wins ties. Record seed, shuffle order, optimizer, precision and actual batch sizes.

Validate shapes with final short batches, analytical stationary/linear examples, finite gradients through every active layer, tiny noise-free overfit, seed repeat, checkpoint reload and held-out score parity. Compare resource peaks and report failures alongside successful trials using the [movement protocol](../docs/experiments/movement-protocol.md).
