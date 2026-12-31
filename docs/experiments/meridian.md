# Meridian · frozen opponent study

2026-12-31 · [Self-play rules](../../specs/14-self-play.md) · [Driver](../../scripts/bench/league.py)

## Frozen design

Test whether another 128 episodes improve a small tabular policy against its parent. Use only original relay physics on the CPU. Both competitors see their own masked 30-feature observations and choose among six tactics each decision. The fixed controllers translate tactics into local movement, turning and pulse actions. Reject both translations on disc contact. Resolve pulses simultaneously. A surviving runner wins by elimination or holding the central relay for eight decisions. Simultaneous eliminations, simultaneous captures and 64-step timeouts draw. Each decision lasts 1/16 s. The two side spawns vary independently.

Each generation inherits its parent's table. G0 starts empty. Use a ten-bit state derived from visible contact, aim, range, objective, hold, health, ammo and cooldown. The greedy fallback for an unseen state in a frozen policy is escort. Training resolves ties in move order. Q-learning uses a fixed 0.25 update rate, 0.98 discount, terminal +1, 0 or −1 and exploration 0.35 − 0.25 × cursor/128. No auxiliary points. The runner updates online. Opponents remain immutable.

Use 40/30/20/10 weights for recent, older, escort script and seeded random tactics. Renormalize over present buckets. Train G0 with scripts and noise, G1 with G0 in older history, G2 with G0 and G1 (recent). Seed the sampler and layout with 10000 × (generation + 1) + zero-based episode index. Exploration and random opponents use offsets 100000 and 200000. Checkpoint every 32 completed episodes including choices, cursor and parent bindings. No optimizer state outside the table.

## Selection rule

The incumbent is G1 for this independent drill. Freeze G2 before evaluation. Three independent scripts (Sprinter, Anchor, Flanker) each play both policies and each other. Use seeds 700000–700049 with both starts for every pair. One thousand matches total. Elo starts at 1500 with K=16. Use canonical order, one point for a win and half for a draw. Compute 95% percentile intervals from 2,000 resamples of the 50 whole seed pairs with seed 11. Use the complement of the incumbent interval for G2. Require its lower bound above 50%, at most ten percentage points of regression against each script, and complete, replayable receipts.

Phase 10 earned no levels. Retest destination entry on fresh paired panels 800000–800049 and 800100–800149. Require G2 to achieve at least 45/50 on both and drop at most ten wins across 100 trials relative to G1. No curriculum advancement is awarded here. Ratings alone never move the champion. Other maps, neural weight transfer and team performance are outside this trial.
