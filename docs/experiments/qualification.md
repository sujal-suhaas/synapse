# Qualification follow-up for Phases 13 and 14

2027-01-01 · P13-M02-T001 completed for scripted controls · P14-M02-T001 blocked · [Decision](../decisions/ADR-025-qualification.md) · [Local instructions](../tutorials/teams.md#checking-qualification)

## Recorded movement

The [metadata check](../../src/synapse/evaluation/qualification.py) verifies the current private pilot, split, earlier [matched study](transfer.md) and archived [2v2](crosswind.md) receipt. There are five distinct pilot matches. None is an independent test candidate. Dividing the private matched player count by four and rounding down gives an upper bound on complete clocks. The exact count requires the replay. Projected 2v2 subsets condition on live roster size at the anchor, which is evaluation information.

The [new statistic](../../src/synapse/evaluation/formation.py) uses those same validation anchors only. Group by round and tick and check four distinct actors, two per side. For each side, subtract the two endpoint displacement errors and take the Euclidean length in world units. A common translation cancels. Include only clocks with valid continuous 500 ms targets for all four actors. This selection can exclude engagements with deaths. Report support, each side, the average across all pairs and the average giving each included round equal weight. With zero complete clocks return no estimate.

Use the frozen general shared and teammate regressions, velocity, delayed and dropped teammate controls. The delayed observation is 250 ms old at both rates, two 8 Hz samples or one 4 Hz sample. Dropped inputs use training means. No fitting or model selection. Overlapping moments in a single known match cannot support an independent generalization claim.

## Original simulator

Recomputed the archived shared script's 27/50 and 30/50 from the two separate panels. Both require 28 wins. The earlier single-agent receipts show no retained qualification for levels 1 through 8. No result carries over to [Rally](../../src/synapse/agents/rally.py).

The [new evaluation](../../src/synapse/evaluation/rally.py) starts at level 1. One stateless rule uses public tasks of observation for 3 and 4, clearing for 5 and 7 and capture otherwise. Individual actors use their own observations. Team actors see only their own local view. No messages, opponent state, seed or reward go to the rule. Development cases 312 and 313 probed obstacle navigation and consecutive opponents. They earn no credit.

Use the original two sets of 50 seeds per level starting at 600000 + 1000 × level + 100 × panel, with panel indices 0 and 1. Stop on the first failed level. Repeat the entire earlier evidence exactly before 2v2. For each of 937000–937024 and 937100–937124 run both sides against the independent press and guard scripts. Require identical event and action digests with reversed actor iteration. Count draws in the denominator. Require at least 28 wins per 50, nonzero damage, at most 5% friendly damage and every measured decision within 62.5 ms. Report Wilson bounds as descriptive intervals because mirrored sides share a seed. No automatic promotion.

## Run status

After external power returned, Windows CPU runs completed. Two runs agreed by manifest, support and all non-resource values. The private replay produced identical complete support at both rates across six contributing rounds. The shared and teammate mean errors were close at 8 Hz and both rose at 4 Hz. The ordering depended on aggregation. No clear teammate advantage. Private counts, errors and resource observations remain local. No new replay was downloaded through the unavailable browser connection. No independent holdout was scored. No change to the deployed policy or prior checkpoints.

Rally passed 50/50 in each individual panel at all eight levels (Wilson 95% bounds 92.86–100%) and repeated every result. Level 9 achieved 30/50 and 37/50 (46.18–72.39% and 60.45–84.13%) with 5 and 3 draws, no friendly hits in 281 and 282 hits, maximum measured decisions 20.8 and 20.7 µs. The worker used 20.2899 s and 29,044,736 bytes peak sampled RSS.

## Five versus five

The [squad runner](../../scripts/bench/squad.py) checks the previous inventory and pass conditions, then warms up on 938000 and measures one environment on 938001–938003. Require at most 62.5 ms per measured tick. Each short panel uses 25 consecutive seeds on both sides. Starting lanes alternate press and guard for opponents. Count every starting seat. Require 23/50 entries per seat while alive during ticks 1–56 within 3, 2, 1.15, 2 and 3 simulation units of the goal from outer to center to outer. Require 28/50 wins. Reverse scheduling and check exact replay of every game.

The original shared rule measured 111 ticks at 0.734 ms mean, 1.9691 ms maximum. Panels starting 939000 and 939100 won 36/50 and 39/50 (Wilson 95% bounds 58.33–82.53% and 64.76–87.25%). Participation counts were 28, 9, 12, 9, 28 and 22, 12, 8, 6, 30 out of 50. Both failed. The run took 6.7382 s with 29,663,232 bytes peak sampled RSS. Inspecting development seed 314 showed prolonged adjacent lane blockage during the central approach. Preserve this result. Require the fixed team and role gates and three compatible historical generations before unseen layout trials. Keep previously used matches and unaligned footage excluded. Verify new source identities, permissions, match families and unused projections before locking the independent roster. Public match results may be visible during selection, so exclude outcome prediction. Freeze the movement comparison and record a blind replication before claiming transfer.

## Lane spacing and replication

The shared rule often brought several actors to the same point. Development probes on seeds 315–394 tested alignment, start timing and targeting. No advancement credit. The [lane adapter](../../src/synapse/agents/lanes.py) keeps Rally's individual and 2v2 functions unchanged. Only on the five-player roster does it integrate local turns and adjust the first 22 movement decisions to hold an assigned offset. A one-tick pause lets players starting farther back catch up. For the final revision use a projected goal distance below 6.25, 6 or 5.8 units for center, adjacent or outer lanes. The script receives a relative lane at reset. It sees no team identities, other histories or seed.

| Version and panel start | Wins | Participation by starting seat | Decision |
| --- | --- | --- | --- |
| Inner stagger 940000 | 36/50 | 37, 35, 16, 33, 37 | Fail |
| Inner stagger 940100 | 44/50 | 28, 37, 33, 33, 29 | Pass |
| Distance 943000 | 42/50 | 39, 22, 32, 32, 36 | Fail |
| Distance 943100 | 42/50 | 41, 33, 25, 28, 38 | Pass |
| Distance replication 944000 | 166/200 | 165, 115, 107, 113, 148 | Pass |
| Distance replication 944100 | 167/200 | 158, 105, 125, 105, 152 | Pass |

After one distance seat fell a single entry short, we froze one larger replication with 100 pairs per panel. This was a follow-up decision made after inspection. Preserve the short-screen failure. Count 110 wins and 90 entries per seat as the minima. The replication had 82 and 84 wins by side in the first panel and 82 and 85 in the second. Descriptive Wilson 95% win intervals were 77.18–87.57% and 77.73–88.00%. Five and three draws, 84 and 85 captures, zero and two friendly hits in 2,989 and 3,022 hits. Maximum tick costs were 2.4356 and 2.2989 ms. The admission probe measured 85 ticks at 0.5071 ms mean and 1.0941 ms maximum.

## Earlier scripted opponents

Against the frozen shared approach, straight approach and tracked lanes at 1.2-unit spacing, use 25 side pairs per opponent. Start at 941000 and 942000 with offsets 0, 100 and 200. Count a draw as half. Require 55% across each whole panel and at least 40% in every stratum.

| Start | Shared | Straight | Tracked | Total score | Paired 95% interval |
| --- | --- | --- | --- | --- | --- |
| 941000 | 36/50 | 39/50 | 31/50 | 106/150 | 63–78% |
| 942000 | 31/50 | 35/50 | 29.5/50 | 95.5/150 | 56–71% |

Both passed. Resample complete pairs within each opponent 2,000 times using the base as seed, sorted ranks 50 and 1,950. These are earlier scripted revisions of the same controller. They provide no evidence about learned opponents or league promotion. Sampled peak RSS and elapsed time were 29,696,000 bytes and 4.3489 s for inner stagger, 29,786,112 bytes and 4.4669 s for the distance screen and 30,863,360 bytes and 29.9224 s for the replication including both historical panels. No parallel environments.

## Unseen layouts

The [sealed probe](../../scripts/bench/layouts.py) paired the final controller on the original goal and cover with two fresh families. Each uses 25 seeds on both sides. Seed each layout generator with the episode seed plus 19001. Shift the goal 0.35–0.95 units down or up and vary asymmetric cover depth and location. Identical starts, controls, physics and timeout. Require at least 30 wins and no more than five lost wins per panel. Bootstrap complete pairs as above. Change is fresh minus familiar.

| Panel | Familiar wins | Fresh wins | Change in points | Paired 95% interval in points | Result |
| --- | --- | --- | --- | --- | --- |
| 945000 | 44/50 | 46/50 | +4 | −8 to +20 | Pass |
| 946000 | 45/50 | 39/50 | −12 | −24 to 0 | Fail |

Nine wins became losses and three losses became wins in the second panel. Side zero dropped from 24 to 18 wins while side one stayed at 21. Side zero lost six capture wins. The paired interval includes zero, but the prespecified point estimate fails. A future study should test lateral symmetry on development layouts before freezing a revised candidate. Both families are retired. No pooling or retuning on these observations.

Windows CPU elapsed time was 7.0028 s with 30,605,312 bytes sampled peak RSS. Maximum ticks were 1.5841 and 1.7727 ms. Reverse scheduling matched every trace. A separate manifest replay matched outcomes, timing-independent metrics and digests. This repeat verifies reproducibility only. The subsequent [independent recorded study](independent.md) covered five new matches. The layout result stands.

## Objective priority

The original scripted comparison remains a failure. All six evaluated panels are retired. These trials used the same opposing team, 25 seeds per panel with both seats, matching familiar controls, a 30/50 minimum and a maximum loss of five wins. Each panel had to pass. Reverse scheduling verified traces. Each attempt was replayed by manifest. Results describe the original offline simulator only.

| Controller | Base | Familiar | Unseen | Change in points | Paired 95% interval | Gate |
| --- | --- | --- | --- | --- | --- | --- |
| Approach | 947000 | 42/50 | 34/50 | −16 | −32 to 0 | Failed |
| Approach | 948000 | 41/50 | 40/50 | −2 | −14 to +10 | Passed |
| Objective | 949000 | 46/50 | 42/50 | −8 | −16 to 0 | Passed |
| Objective | 950000 | 42/50 | 38/50 | −8 | −22 to +6 | Passed |

The approach revision at `c12c34d` spreads a lateral correction over 40% of remaining forward distance if initial displacement exceeds 0.22 units. The panels add independent barrier depths and a longitudinal objective offset. The first panel lost ten games to captures. This motivated a local target selection change. Given a visible goal and two visible contacts, choose the contact closest to the goal using relative ranges and bearings. Leave the three historical strategies unchanged.

For development only, substitute a Lane subclass that selects this contact from a specified tick using the approach revision and the same paired evaluator on seeds 2200–2219. Use both seats and the layout families −1, +1 and familiar, in that order. The unchanged approach won 29, 34 and 33 of 40. Starting at tick 14 won 33, 32 and 33. Starting at tick 22 won 31, 34 and 34. Starting immediately won 34, 34 and 34. Freeze the immediate rule. The final layouts also shift the opposite barrier independently by up to half a unit. Reusing a benchmark design and selecting after failures limits generalization. The intervals use 2,000 paired seed resamples. They cross the loss limit. The point estimates determine the prespecified gate.

### Retention and cost

On Windows CPU the approach revision won 166 and 167 of 200 with minimum role participation 107 and 105 of 200. Historical scores were 70.67% and 63.67%, minimum stratum 59%. The squad run took 45.4631 s with 30,961,664 bytes sampled peak RSS. Layouts took 12.0887 s with 30,724,096 bytes peak and maximum ticks 3.1220 and 2.8224 ms.

The final revision revalidated levels 1–9 from the unchanged parent. It won 165 and 176 of 200 on 944000 and 944100 with minimum participation 105/200 on both. Historical scores on 941000 and 942000 were 66.33% and 64.33%. In shared, straight and tracked order the strata were 75%, 65%, 59% and 65%, 63%, 65%. The 91-tick capacity check averaged 0.8664 ms with a maximum of 1.7987 ms. Squad time was 56.8869 s with 30,896,128 bytes sampled peak RSS. Layout time was 16.2495 s with 30,687,232 bytes peak and maximum ticks 12.4923 and 22.2570 ms under the 62.5 ms ceiling. See [replay instructions](../tutorials/teams.md#checking-qualification). Preserve the original squad receipts. A new squad run changes the parent for the manifest.
