# 07 · Demo parsing

[Index](README.md) · P4 · field audit before modelling · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Current coverage

[ADR-010](../docs/decisions/ADR-010-parser-probes.md) documents generated probes. [ADR-013](../docs/decisions/ADR-013-private-pilot.md) covers the private profile. [Bind the exact origin](../src/synapse/parsing/access.py) to both catalog reviews. Validate a constant game-time offset at 64 Hz. Live ranges include freeze end and exclude round end. Reject ranges without exactly one end before the next freeze boundary. The [compiler](../scripts/datasets/compile_rows.py) separates actors, rounds, side changes, reconnects, gaps and position discontinuities.

## Adapter contract

The earlier [P3 header reader](../src/synapse/acquisition/header.py) checks file structure and exposes only safe map, protocol and build values. It cannot validate packet coverage or establish parsing eligibility. A P4 adapter still needs independent permission and field tests.

Input is one eligible content ID and a parser profile with version, requested columns, event set and limits. Validate the candidate Source 2 signature `PBDEMS2` plus a zero byte and parse header and packet evidence. An extension or matching signature alone cannot prove integrity. Preserve original bytes. Compare demoparser2 with Awpy on a permitted file before selecting the production adapter. Pin the chosen version and record exceptions by game build.

Emit ordered replay tables keyed by content, match, map, round, player when applicable, source tick and event ordinal. Preserve raw ticks and the derived local monotonic time in integer microseconds with its calibration method and error. Check timebase changes, pauses, restarts and duplicate timestamps. Never assume a universal native tick rate or original physical inputs.

## Audit matrix

Each candidate starts **unverified**. For each build store source name, units, dtype, nullability, mask, frequency, first available time, valid range, discrepancies and support across players and rounds.

| Family | Candidate evidence | Independent checks |
| --- | --- | --- |
| Match | Map, duration, build, tick timestamps, round number, phase, start/end, scores, winner | Count completed rounds, distinguish warm-up, freeze, overtime and resets, reconcile scores and event ordering. |
| Player | Pseudonymous ID, team/side, alive, XYZ, velocity, yaw/pitch, movement flags, crouch, scoped, flash duration | Follow identity through side swaps and reconnects. Compare finite differences on smooth intervals. Check wraps, discontinuities and death boundaries. |
| Inventory | Health, armour, helmet, weapon, ammunition, inventory and money | Check ranges and sampled change points against purchases, drops, damage and fire. |
| Event | Fire, damage, death, grenade, smoke, flash, plant, defuse, explosion, buy, drop and round transition | Audit actor, target, event order and apparent missing episodes against an authorized manual reference. |
| Derived | Speed, direction, acceleration, angle change, objective/team distance, region, time remaining, recent actions and engagements | Document formula and knowledge time. Keep retrospective context in the replay view. |

## Evidence states and recovery

Mark values as recorded, derived, inferred, missing or unreliable. Keep a separate reason and quality mask. A reported state or button flag cannot certify exact keystrokes, mouse paths or pixels. Missing flags are unknown. An untrusted core clock, identity or position quarantines the affected interval. Optional fields may be absent without losing unrelated rows.

Publish a coverage report, failed intervals and versioned immutable tables. Run synthetic wrong-format, truncated, reordered-event, reconnect and wrap tests. Cross-check one real round manually and compare parser outputs with sample counts, mismatch rows, peak RAM, elapsed time and bytes written. A repeat with the same profile must yield the same normalized key set and explain any value divergence. See [Feature engineering](09-feature-engineering.md).
