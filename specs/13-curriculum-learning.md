# 13 · Curriculum learning

[Index](README.md) · P10–P14 · progression policy · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Evaluation protocol

These are initial advancement rules for the original simulator. Freeze scenario definitions, difficulty mix, tolerances, opponent pool and episode budgets before each trial. Use distinct training, advancement and final evaluation seeds. For advancement run two disjoint panels of at least 50 episodes each, balanced across sides where relevant. Both panels must pass. Show numerators, denominators and uncertainty. More trials may be required for credible research claims.

| Level | Scenario | Provisional pass rule per panel |
| --- | --- | --- |
| 1 | Reach a marked destination | At least 90% reached within the episode limit. |
| 2 | Navigate around walls | At least 85% reached and median successful path at most 1.5× the shortest feasible path. |
| 3 | Observe a stationary target | At least 85% hold within 10° for one continuous simulated second before timeout. |
| 4 | Observe a moving target | Within 15° for at least 70% of visible steps, with at least half the designated opportunity steps visible. Count no exposure as failure. |
| 5 | One versus one | At least 60% wins against fixed scripts, draws consume trials. |
| 6 | Cover and restricted view | At least 65% scenario success and at least 20% less exposed time than a direct-route script on paired seeds. |
| 7 | Multiple opponents, finite resources | At least 60% success and at most 10% ending in avoidable resource exhaustion. |
| 8 | Objective play | At least 65% objective completions with each side at least 55%. |
| 9 | Two versus two | At least 55% wins versus independent scripts, friendly damage at most 5% of all agent-caused damage. |
| 10 | Five versus five | At least 55% wins against locked teams, with no role below 45% objective participation when eligible. |
| 11 | Historical self-play | At least 55% score across three or more frozen generations and no opponent stratum below 40%. |
| 12 | Unseen layouts | At least 60% success and at most 10 percentage points loss versus matched familiar layouts. Retire each evaluated layout panel. |

For level 6 require a nonzero comparator. Define avoidable exhaustion by a scripted resource audit. Define participation using scenario-assigned objective zones and time windows. A missing denominator marks a gate unevaluable. No collision, hidden-state or event-integrity failures are acceptable at any level.

## Phase 10 implementation

The [approach panels](../docs/experiments/relay-policy.md#curriculum-evidence) use a fixed C17 candidate and 64 decisions at 16 Hz. Levels 1 and 2 disable sentry interaction and require first entry. Level 2 uses the tangent segments and corner arcs around a single symmetric rectangular wall, including runner radius and ending at the goal boundary. Levels 3 and 4 use a passive marker, stationary then sinusoidal, with 16 consecutive aligned steps or at least 32 visible opportunities and 70% alignment. Require 35 qualifying trials per moving panel. Level 5 requires eliminating the opponent while alive. Level 6 pairs sentry-visible steps with a straight-line script. Level 7 presents two sentries in sequence with a shared ammunition budget. Its scripted audit flags empty ammunition on a failed trial when the initial stock covers both health pools. This is a capacity proxy and cannot prove a counterfactual win. Level 8 requires a timed capture on both orientations in aggregate.

The [progression evaluator](../scripts/bench/progression.py) saves ordered panels and checks exact replay on restart. Earlier panels must still pass when rechecked and cannot regress by more than ten wins per hundred. Manual override and reset are local library operations with actor and reason recorded in session history. They cannot produce a passing receipt. The console is read-only.

## Phase 13 diagnostic

[Crosswind](../docs/experiments/crosswind.md) records two side-balanced diagnostic panels for the fixed shared actor. Draws consume trials. The friendly fraction counts friendly impacts among all successful pulses by that team. Report each panel separately. Failure of either panel, missing comparable retention evidence or unqualified larger-team resources blocks escalation. This study cannot advance the earlier candidate.

## Operation and retention

Save candidate, panel manifest, pass reasons and level before advancing. Automatic mode stops at unmet prerequisites. Manual mode records actor, reason and override without fabricating a pass. Re-evaluate earlier scenarios on retained controls. A success-rate drop above 10 percentage points from the previous promoted reference pauses advancement for rehearsal or rollback. Preserve previous levels for inspection.

P10 can exercise levels 1–8. Levels 9–10 require [Multi-agent learning](19-multi-agent-learning.md), level 11 requires [Self-play](14-self-play.md) and the team gates, level 12 needs a new holdout. Build a simple duel league independently of the later team curriculum. Show progress, evidence and blocked dependencies in [Command center](20-command-center.md).

## Follow-up qualification

[Rally](../docs/experiments/qualification.md) is an isolated scripted candidate for levels 1–9. Record the mission mapping and immutable source inventory. Stop on failure, repeat earlier evidence before entering 2v2 and require actor-order replay parity. Keep this result separate from the learned policy and its retention record. No automatic promotion.

For [the scripted follow-up](../docs/experiments/qualification.md) keep the 5v5 lane adapter outside the smaller rosters. Apply the same percentage rules to the larger replication and report earlier failed screens. Score three immutable earlier versions only as scripted opponents. Keep each unseen family tied to a matched familiar panel and retire both on opening. A repeat verifies the frozen evidence and earns no new credit.
