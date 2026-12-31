# Qualification follow-up for Phases 13 and 14

2027-01-01 · P13-M02-T001 and P14-M02-T001 blocked · [Decision](../decisions/ADR-025-qualification.md) · [Local instructions](../tutorials/teams.md#checking-qualification)

## Recorded movement

The [metadata check](../../src/synapse/evaluation/qualification.py) verifies the current private pilot, split, earlier [matched study](transfer.md) and archived [2v2](crosswind.md) receipt. There are five distinct pilot matches. None is an independent test candidate. Dividing the private matched player count by four and rounding down gives an upper bound on complete clocks. The exact count requires the replay. Projected 2v2 subsets condition on live roster size at the anchor, which is evaluation information.

The [new statistic](../../src/synapse/evaluation/formation.py) uses those same validation anchors only. Group by round and tick and check four distinct actors, two per side. For each side, subtract the two endpoint displacement errors and take the Euclidean length in world units. A common translation cancels. Include only clocks with valid continuous 500 ms targets for all four actors. This selection can exclude engagements with deaths. Report support, each side, the average across all pairs and the average giving each included round equal weight. With zero complete clocks return no estimate.

Use the frozen general shared and teammate regressions, velocity, delayed and dropped teammate controls. The delayed observation is 250 ms old at both rates, two 8 Hz samples or one 4 Hz sample. Dropped inputs use training means. No fitting or model selection. Overlapping moments in a single known match cannot support an independent generalization claim.

## Original simulator

Recomputed the archived shared script's 27/50 and 30/50 from the two separate panels. Both require 28 wins. The earlier single-agent receipts show no retained qualification for levels 1 through 8. No result carries over to [Rally](../../src/synapse/agents/rally.py).

The [new evaluation](../../src/synapse/evaluation/rally.py) starts at level 1. One stateless rule uses public tasks of observation for 3 and 4, clearing for 5 and 7 and capture otherwise. Individual actors use their own observations. Team actors see only their own local view. No messages, opponent state, seed or reward go to the rule. Development cases 312 and 313 probed obstacle navigation and consecutive opponents. They earn no credit.

Use the original two sets of 50 seeds per level starting at 600000 + 1000 × level + 100 × panel, with panel indices 0 and 1. Stop on the first failed level. Repeat the entire earlier evidence exactly before 2v2. For each of 937000–937024 and 937100–937124 run both sides against the independent press and guard scripts. Require identical event and action digests with reversed actor iteration. Count draws in the denominator. Require at least 28 wins per 50, nonzero damage, at most 5% friendly damage and every measured decision within 62.5 ms. Report Wilson bounds as descriptive intervals because mirrored sides share a seed. No automatic promotion.

## Run status

After external power returned, Windows CPU runs completed. The private replay produced identical complete support at both rates across six contributing rounds. The shared and teammate mean errors were close at 8 Hz and both rose at 4 Hz. The ordering depended on aggregation. No clear teammate advantage. Private counts, errors and resource observations remain local. No new replay was downloaded through the unavailable browser connection. No independent holdout was scored. No change to the deployed policy or prior checkpoints.

Rally passed 50/50 in each individual panel at all eight levels (Wilson 95% bounds 92.86–100%) and repeated every result. Level 9 achieved 30/50 and 37/50 (46.18–72.39% and 60.45–84.13%) with 5 and 3 draws, no friendly hits in 281 and 282 hits, maximum measured decisions 20.8 and 20.7 µs. The worker used 20.2899 s and 29,044,736 bytes peak sampled RSS.

## Five versus five

The [squad runner](../../scripts/bench/squad.py) checks the previous inventory and pass conditions, then warms up on 938000 and measures one environment on 938001–938003. Require at most 62.5 ms per measured tick. Each panel uses 25 consecutive seeds on both sides. Starting lanes alternate press and guard for opponents. Count every starting seat. Require 23/50 entries per seat while alive during ticks 1–56 within 3, 2, 1.15, 2 and 3 simulation units of the goal from outer to center to outer. Require 28/50 wins. Reverse scheduling and check exact replay of every game.

The original shared rule measured 111 ticks at 0.734 ms mean, 1.9691 ms maximum. Panels starting 939000 and 939100 won 36/50 and 39/50 (Wilson 95% bounds 58.33–82.53% and 64.76–87.25%). Participation counts were 28, 9, 12, 9, 28 and 22, 12, 8, 6, 30 out of 50. Both failed. The run took 6.7382 s with 29,663,232 bytes peak sampled RSS. Inspecting development seed 314 showed prolonged adjacent lane blockage during the central approach. Preserve this result. Require the fixed team and role gates and three compatible historical generations before unseen layout trials. Keep previously used matches and unaligned footage excluded. Verify new source identities, permissions, match families and unused projections before locking the independent roster. Public match results may be visible during selection, so exclude outcome prediction. Freeze the movement comparison and record a blind replication before claiming transfer.
