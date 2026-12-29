# 17 · Simulation engine

[Index](README.md) · P9 · original 2D environment · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## State and time

Use original top-down layouts with walls, obstacles, cover, goal regions and spawn points. Coordinates are simulator metres, angles radians and velocities metres/s. They have no assumed conversion to demo units. Choose a provisional 1/32 s fixed physics step, two substeps per default policy decision. Freeze map, coefficients, RNG streams, seed and episode limit in the scenario manifest. Rendering never advances physics.

Represent each active agent as a disc with position, velocity, heading, health, ammunition, team, objective status and cooldowns. Integrate bounded acceleration, drag and speed. Sweep displacements against collision geometry, slide along contact tangents and resolve ties in a documented stable order. Test large displacements and corners. Reject invalid spawns. Compute sight using range, field of view and obstruction. Keep omniscient state private to the simulator, scorer and explicit spectator display.

## Interface

- A seeded reset returns a bounded per-agent observation plus diagnostic info. Include normalized self motion, heading, local obstacle rays, visible goal vector and masked visible entities. Use fixed-size slots with deterministic ordering and an explicit unknown mask.
- A step accepts validated discrete local movement, turn and simulated interaction choices. Begin with destination reaching. Add finite-resource interactions, scripted opponents, health and timed objectives independently. Return observation, reward, terminated, truncated and audit info following [Gymnasium](https://gymnasium.farama.org/api/env/). Do not feed audit info to the policy.
- Resolve simultaneous decisions from one pre-step snapshot. Apply movement, visibility, interactions and objective transitions in a fixed order. Record per-event IDs. A resolved win, defeat or scenario-defined timeout ends the task. A rollout cap truncates it. Reject steps after either until reset.
- Headless, real-time, slow, single-step and replay views read the same state stream. Store ordered actions, seed, version and periodic state digests. Stop replay at the first mismatch and expose the frame and version.

## Verification and scaling

Without neural dependencies test reachability, blocked sight, hidden-state mutation, resource bounds, deterministic traces, terminal rewards and replay from reset. Distinct seeds must affect randomized layouts. Check side symmetry. Benchmark 1, 2, 4, 8 and conditionally 16 independent workers on fixed budgets. Retain the highest sustained stable throughput within laptop limits, favoring fewer workers on ties.

Only later add multiple agents, original simulated interactions, utility, objectives with timed placement/removal, economy, approximate sounds and randomized layouts. None require reproducing a commercial engine. See [Reinforcement learning](12-reinforcement-learning.md) and [Multi-agent learning](19-multi-agent-learning.md).
