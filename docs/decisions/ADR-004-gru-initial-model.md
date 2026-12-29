# ADR-004 · A small GRU after three controls

[Decision index](README.md) · Recorded 2026-12-29 · **Status** Proposed

## Context

The initial pilot forecasts a horizontal endpoint from 32 observations. Straight runs favor simple velocity extrapolation.

## Problem

Does a short memory add predictive value after accounting for motion already visible at the forecast time?

## Options considered

Staying still and continuing at current velocity establish interpretable controls. Linear regression and a feedforward model test history without recurrent state. GRU, LSTM and attention are sequence alternatives.

## Decision

Evaluate the three mathematical controls and a feedforward network before the 128-unit unidirectional GRU. Predict displacement, select on validation and report all frozen methods.

## Reasoning

The 16-channel proposal yields 137,090 parameters. The experiment can test a concrete hypothesis about turns and stops within a short history. Larger contexts need a specific motivating error.

## Advantages

Small input, readable layer shapes and a direct comparison between a flat and sequential representation.

## Disadvantages

Sequential processing adds latency. Squared-error training can place the mean between two plausible routes. Absolute position may encode map shortcuts.

## Consequences

Reset state at every independent window, match anchor support and separate selection from final scoring. Report a negative finding when the controls win.

## Reconsideration criteria

Retain a simpler predictor if a benefit fails to replicate. Consider an LSTM, attention or a distributional head only after a measured limitation and a new evaluation plan.

[Pilot protocol](../experiments/movement-protocol.md) · [Learning evidence](../research/learning-from-trajectories.md)
