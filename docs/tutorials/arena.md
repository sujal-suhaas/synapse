# Inspect the self-play arena

In the [paired command center](command-center.md), open **Interaction → Self-play** or go directly to `/arena`. On narrow screens, open the top-left menu. Interaction follows Workspace. A fresh checkout has no private studies. If a running console predates Phase 11, end it when idle, restart it and pair again. Use **Refresh** after a study finishes. Only verified reports appear. A selector is available for multiple leagues.

## Watch the result

1. In the [measured study](../experiments/meridian.md), select **G1 vs G2**, seed **700002**. Press **Swap sides** so G2 starts on the left. Press **Play** to see a G2 win. The cyan and amber colors follow starting sides, so read the names after a swap.
2. Try **G1 vs Sprinter** on the same seed with Sprinter on the left. This time Sprinter captures the relay. The dashed intersection is the center, the green circle is the relay and hatched blocks are walls. Trails show recorded motion. Short wedges indicate facing. The full spectator view is unavailable to either policy.
3. Pause, step or use the frame slider. A frame is 1/16 s. The displayed tactic produced the current frame. Step zero precedes all input. HP, ammunition and continuous hold appear above the field. Zero health on both sides means a draw. Matches default to quarter speed because most finish in just over a second.
4. Select a row in **Head to head**. The row uses the first named policy's perspective across both starts. The promotion panel always uses G2's perspective. Expand **Training opponents by generation** for actual draw and decision counts. Read [the rules](../experiments/meridian.md#selection-rule) before interpreting a high rating.

## Local worker

Use the existing [development profile](local-setup.md), an idle worker and external power. Only start a training trial with owner authorization. From the repository root, the following commands create a new league, reconstruct the most recent study from scratch, or resume the most recent study at its saved boundaries. Choose the applicable command. Verification repeats the bounded learning computation. Viewing a replay never invokes it.

```powershell
.\.venv\Scripts\python.exe -I -B scripts/bench/league.py new
.\.venv\Scripts\python.exe -I -B scripts/bench/league.py verify
.\.venv\Scripts\python.exe -I -B scripts/bench/league.py resume
```

Each study has immutable reports and four snapshots per generation. The latest manifest selects the CLI target. A different source inventory or damaged record stops recovery. Preserve any rejected partials and review storage before starting fresh. The driver reserves 40 MB under the simulation budget and refuses a ninth study. Never delete pinned records to force a retry.

## Explicit rollback

Only an authorized owner should change the decision. Locate the most recent manifest under the private `storage/simulation/league` tree. Confirm it is the intended promoted study. Its sibling `report.json` contains the full outer `hash`. Verify the study first. Replace the placeholder with that exact local digest and keep it private.

```powershell
.\.venv\Scripts\python.exe -I -B scripts/bench/league.py rollback --expected <report-digest>
```

Refresh the arena. G1 becomes champion of that study, the promotion remains recorded, and both versions still replay. The command rejects a stale digest, a retained incumbent and a second rollback. A new comparison creates a separate history. No change propagates to PPO, curriculum or game controls.
