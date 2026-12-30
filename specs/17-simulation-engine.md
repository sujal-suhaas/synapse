# 17 · Simulation engine

[Index](README.md) · P9 · original 2D environment · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Implemented contract · relay-1

[ADR-017](../docs/decisions/ADR-017-relay.md) records the scope. See the [lab](../docs/tutorials/simulation.md), [action trace](../src/synapse/simulation/trace.py) and [tests](../tests/simulation/test_relay.py). The goals below also describe later extensions.

The arena spans 27 × 16 metres. The origin is top left. Positive x goes right, positive y goes down, and clockwise heading starts at east. The layout file is `configs/simulation/layouts.json`. A local Python Random seeded from 0 through 999999 chooses a vertical reflection and shifts one obstacle up to 0.38 m horizontally. An independent mirror switch reverses x. Reject invalid spawns and out-of-range caps at construction.

A decision is four integers in order. Forward, rightward strafe and turn accept −1, 0 or 1. Pulse accepts 0 or 1. Steering changes heading by up to 0.18 radians. Normalize diagonal input. Each of two 1/32 s substeps applies acceleration up to 30 m/s² and drag of 6/s, limits speed to 4.5 m/s and sweeps the 0.4 m disc. Resolve the earliest collision, breaking ties by wall order, x face, y face, corners then sentry. Remove the inward normal component and slide for the remaining interval. After six contacts, discard residual motion. No wall crossing is permitted.

| Observation indices | Meaning |
| --- | --- |
| 0–5 | Position divided by arena size, velocity divided by max speed, cosine and sine of heading |
| 6–10 | Health, ammunition, cooldown, relay occupancy and remaining scenario time as fractions |
| 11–23 | Thirteen wall ranges spanning ±1.22 radians, divided by 10 m |
| 24–26 | Goal visibility bit, local forward and right coordinates divided by 10 m |
| 27–29 | Sentry visibility bit and the same two local coordinates |

Range, field of view and a centre-line wall test determine contact. Unknown slots have zero mask and zero coordinates. Neither the display fan nor past sightings decide visibility. The optional Gymnasium adapter exposes 30 float32 values in [−1, 1] and MultiDiscrete([3,3,3,2]). Subtract one from each of the first three adapter action coordinates. The adapter maps reset seeds modulo one million and keeps events in info.

Both participants start with three health and eight pulses. A sentry stays fixed and turns toward a visible runner. Decide on one pre-step state, then move and check pulses from the new poses. Cooldowns span seven decisions for the runner and twenty for the sentry. A hit requires visibility and angular error at most 0.24 or 0.28 radians respectively. Apply both hits together. Each costs one health. A disabled sentry ceases to block movement.

Twelve consecutive decisions within 1.15 m of the relay win. Leaving it clears progress. Resolve defeat, capture, scenario timeout at step 288, then any shorter rollout cap in that order. The first three terminate. Only the cap truncates. Reward is −1 on defeat, +1 on capture and zero otherwise. Events have an episode-local step and ordinal. Reusing a completed environment requires reset.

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
