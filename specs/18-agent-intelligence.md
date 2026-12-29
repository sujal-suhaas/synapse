# 18 · Agent intelligence

[Index](README.md) · P8–P14 · conditional hierarchy · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Build from a flat controller

Train and evaluate a single-level simulator policy before adding options. Keep the P6 displacement predictor a separate benchmark. Each module below must first work with a scripted substitute at the adjacent level so failures can be localized. Use a monotonic simulation clock. Clocks pause with the world.

| Module | Observable inputs | Versioned output | Initial cadence |
| --- | --- | --- | --- |
| Tactical | Known objective stage, team signals, resources and time | Goal ID, permitted route family, role request, validity interval | 1–2 Hz |
| Spatial | Current goal, visible geometry, self pose, known teammate signals | Reachable waypoint and optional cover choice, expiry and confidence | 4–8 Hz |
| Mechanical | Local waypoint, current motion, visible obstacles, allowed simulated actions | Bounded movement, orientation and interaction choice in the simulator | 16–32 Hz |
| Temporal | Ordered local observations, own decisions and permitted messages | Per-agent hidden state and aged memory entries with provenance | Each observed step |

Coordinate divisors against the fixed step, hold the most recent valid command and record issue time, source observation, deadline and consumer. Reject out-of-order, stale or incompatible commands. On a missing route request a replan. On an expired local target use a tested safe idle action for a bounded period and flag the event. No module can query private world state to resolve uncertainty.

## Memory and adaptation

Reset memory at actor, episode, life or version boundaries. Decay sightings with time since last authorized observation. Keep last observed positions distinct from unknown current positions. Treat teammate reports as dated messages. Measure how long history matters with truncated-history and no-memory comparisons. Keep adaptation across episodes explicit in the experiment manifest.

## Evidence before integration

Use synthetic clock tests to measure missed deadlines, stale commands, impossible goals, waypoint oscillation and invalid actions. Compare flat, two-level and full variants on the same unseen seeds, interactions, inference budget and observation access. Report objective success, travel inefficiency, response delay, memory use and per-level p95 latency. Disable a layer if gains disappear under a fair comparison. See [Simulation engine](17-simulation-engine.md), [Multi-agent learning](19-multi-agent-learning.md) and [simulation research](../docs/research/simulation-and-transfer.md).
