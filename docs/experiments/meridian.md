# Meridian · frozen opponent study

2026-12-31 · [Self-play rules](../../specs/14-self-play.md) · [Driver](../../scripts/bench/league.py)

## Frozen design

Test whether another 128 episodes improve a small tabular policy against its parent. Use only original relay physics on the CPU. Both competitors see their own masked 30-feature observations and choose among six tactics each decision. The fixed controllers translate tactics into local movement, turning and pulse actions. Reject both translations on disc contact. Resolve pulses simultaneously. A surviving runner wins by elimination or holding the central relay for eight decisions. Simultaneous eliminations, simultaneous captures and 64-step timeouts draw. Each decision lasts 1/16 s. The two side spawns vary independently.

Each generation inherits its parent's table. G0 starts empty. Use a ten-bit state derived from visible contact, aim, range, objective, hold, health, ammo and cooldown. The greedy fallback for an unseen state in a frozen policy is escort. Training resolves ties in move order. Q-learning uses a fixed 0.25 update rate, 0.98 discount, terminal +1, 0 or −1 and exploration 0.35 − 0.25 × cursor/128. No auxiliary points. The runner updates online. Opponents remain immutable.

Use 40/30/20/10 weights for recent, older, escort script and seeded random tactics. Renormalize over present buckets. Train G0 with scripts and noise, G1 with G0 in older history, G2 with G0 and G1 (recent). Seed the sampler and layout with 10000 × (generation + 1) + zero-based episode index. Exploration and random opponents use offsets 100000 and 200000. Checkpoint every 32 completed episodes including choices, cursor and parent bindings. No optimizer state outside the table.

## Selection rule

The incumbent is G1 for this independent drill. Freeze G2 before evaluation. Three independent scripts (Sprinter, Anchor, Flanker) each play both policies and each other. Use seeds 700000–700049 with both starts for every pair. One thousand matches total. Elo starts at 1500 with K=16. Use canonical order, one point for a win and half for a draw. Compute 95% percentile intervals from 2,000 resamples of the 50 whole seed pairs with seed 11. Use the complement of the incumbent interval for G2. Require its lower bound above 50%, at most ten percentage points of regression against each script, and complete, replayable receipts.

Phase 10 earned no levels. Retest destination entry on fresh paired panels 800000–800049 and 800100–800149. Require G2 to achieve at least 45/50 on both and drop at most ten wins across 100 trials relative to G1. No curriculum advancement is awarded here. Ratings alone never move the champion. Other maps, neural weight transfer and team performance are outside this trial.

## Measured results

2026-12-31 08:33:52 UTC · revision `5e0753d` · Windows x64, Ryzen 5 7235HS, 24 GiB installed RAM, CPython 3.12.16. Single CPU worker on external power. No tensor library, GPU workload, recordings or network. First execution took 22.773 s with peak sampled process RSS 35,667,968 bytes. Full reconstruction took 22.361 s and checkpoint resume took 18.483 s. The 40 MB reservation covered 25 MB final, 5 MB staging and 10 MB recovery. The study occupied 396,165 logical bytes. No outstanding simulation reservation. CPU temperature unavailable.

### Training contributions

Each cell gives sampled episodes / decisions. Recent and older history are unavailable until frozen. Each updated table was frozen before the next generation. One deterministic lineage, 384 episodes and 8,203 decisions. The largest G2 opponent share was 53/128 (41.4%).

| Learner | Recent | Older | Script | Random |
| --- | ---: | ---: | ---: | ---: |
| G0 | — | — | 97 / 2037 | 31 / 662 |
| G1 | — | 59 / 1346 | 52 / 1092 | 17 / 361 |
| G2 | 53 / 1117 | 33 / 706 | 31 / 651 | 11 / 231 |

### Paired scores

Every row covers 50 independent layout seeds with two side assignments per seed. Scores and intervals use the first player. Layout seeds recur between rows. The 1,000 valid matches took 21,046 decisions. No failed match was removed. Duplicate receipts count once. A conflicting or missing receipt blocks the report.

| Pair | W / D / L | Left | Right | Score | 95% interval |
| --- | --- | ---: | ---: | ---: | ---: |
| G1 vs G2 | 1 / 88 / 11 | 45% | 45% | 45% | 42–48% |
| G1 vs Sprinter | 98 / 1 / 1 | 100% | 97% | 98.5% | 96–100% |
| G1 vs Anchor | 0 / 93 / 7 | 47% | 46% | 46.5% | 44–48.5% |
| G1 vs Flanker | 0 / 87 / 13 | 43% | 44% | 43.5% | 40–46.5% |
| G2 vs Sprinter | 100 / 0 / 0 | 100% | 100% | 100% | 100–100% |
| G2 vs Anchor | 0 / 83 / 17 | 44% | 39% | 41.5% | 37–45.5% |
| G2 vs Flanker | 0 / 97 / 3 | 48% | 49% | 48.5% | 46.5–50% |
| Sprinter vs Anchor | 0 / 0 / 100 | 0% | 0% | 0% | 0–0% |
| Sprinter vs Flanker | 2 / 0 / 98 | 2% | 2% | 2% | 0–6% |
| Anchor vs Flanker | 0 / 100 / 0 | 50% | 50% | 50% | 50–50% |

### Interpretation

G2 earned 55% against G1 (52–58% paired interval) with 11 wins, 88 draws and one loss. Its largest script regression was five percentage points against Anchor. Both G1 and G2 scored 50/50 on each fresh destination panel. G2 therefore replaced G1 as this study's champion. No Phase 10 curriculum level or other model changed.

Ratings ended at Anchor 1666.84, Flanker 1665.93, G2 1585.49, G1 1544.28 and Sprinter 1037.46. No strict three-way cycle was found. G2 visited four two-metre horizontal strips versus G1's two. Tactical entropy fell from 2.278 to 2.059 bits. These summaries cannot establish broad strategic diversity.

A total of 996 matches ended by elimination, including 548 simultaneous eliminations. Sprinter scored all three outright relay wins. One further match ended in simultaneous capture. G2 did not beat Anchor or Flanker outright. Perfect resampled bounds reflect no variation within that panel. A single lineage on one short course cannot establish general skill. See the [arena walkthrough](../tutorials/arena.md) for reproduction, recovery and rollback.
