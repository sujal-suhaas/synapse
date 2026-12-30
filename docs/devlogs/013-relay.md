# 013 · Where did the runner lose sight?

2026-12-31 · [Lab guide](../tutorials/simulation.md) · [World contract](../../specs/17-simulation-engine.md) · [Benchmark](../benchmarks/relay.md)

A forecast can be scored against a recording. It cannot change the next observation. In the relay lab each movement changes what the runner sees next. Two original layouts let us test that feedback without connecting to a game or sharing private material.

On Switchyard with seed 17, the courier follows the route and loses its three health points. The reactive escort uses the same waypoints but can turn toward a visible sentry and spend pulses. It captures the relay. The straight-line controller runs into cover and times out. A shorter rollout limit produces a different outcome, truncation. These scripts illustrate the mechanics and have access to a fixed route card. They do not measure learned navigation.

## What the operator can inspect

Pause and switch from Runner view to Spectator. The server reconstructs the stream from the saved actions and compares the reset and every transition before returning frames. An unseen sentry appears only in Spectator. A separate observation test moves a hidden sentry and changes its health and ammunition without changing the runner vector. The test also checks a visible point and an obstructed point.

The browser exercise delays a completed response, compares recorded actions and digests between views, and downloads and reopens a trace. Changing the fourth frame digest stops replay there. The previous episode stays intact. The same check covers playback controls, a short cap, a mirrored course, a stale server and five viewport widths.

## Engineering notes

The repository-wide Python environment exclusion initially hid the simulator's `env` package from Git and formatting. A path-specific exception includes that source package. All runtime environments, timings and previews remain ignored. Gymnasium's upstream checker ran against both original courses in an isolated local adapter. The base simulator still uses the standard library.
