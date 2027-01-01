# Review team movement

Start the [command center](command-center.md). If a server is still using an earlier branch, wait for idle jobs, quit with `q` and start `.\.venv\Scripts\synapse.exe console` again. Pair and open **Interaction → Teams**. Self-play retains the original duel league.

## HLTV demos

Teams opens on a [private study](../experiments/recorded-teams.md). Press **Play** to watch four recorded players in a training match. **Full map** shows the wider area. The circle marks where each player actually moved over half a second. The cross marks the exploratory 2v2 model’s forecast. The map uses locally available credited artwork or a coordinate view. Scrub to compare trajectories. This clip always uses the specialist fit.

The **Validation match** selector changes the metrics independently. Compare the general fit on 2v2 windows, the 2v2-only fit on those same windows, all team situations or one side. Lower errors are better. A positive round difference means the teammate model did worse. **Training and limits** explains the split. The recording contains game states, with no need for broadcast footage.

### Run the recorded study

Use the authorized private pilot, original demos, locked CPU and parser environments, external power and an idle worker. The study reserves 42 MB including staging and recovery. No test replay or simulator is needed. Preserve old checkpoints. After a changed input or grant, verify the original review before starting any new run.

```powershell
$env:OPENBLAS_NUM_THREADS = "1"
.\.venv-cpu\Scripts\python.exe -I -B tests/team/check_recorded.py
.\.venv-cpu\Scripts\python.exe -I -B scripts/bench/recorded_teams.py
```

## Simulation archive

Select **Simulation archive** for the earlier Crosswind experiment.

1. Choose a strategy and starting seed. Cyan players start west and amber players east. The numbered markers show upper and lower starters, the arrows show heading and three bars indicate health. A faded marker has been eliminated.
2. Press **Play** or step through individual frames. A tick is 1/16 second. Trails show recent positions. Short lines indicate a pulse. Hold the center for eight uninterrupted ticks or eliminate the other team. This is a spectator view. Each controller receives only masked contacts.
3. **Swap sides** moves the chosen lineup to the opposite side of the same field. Outcome labels follow that lineup. Change strategies to compare matched starting positions. The bars below show wins, draws and losses over 100 games each. The gate always describes the shared candidate.
4. Look at the two panels separately. Each requires 28 wins and at most 5% friendly impacts. [Full results](../experiments/crosswind.md) explain the first-panel miss, retention and limits on larger trials.

### Run the archive

Use the locked development environment on external power with an idle worker, the existing complete Phase 10 progression receipts and adequate headroom. No GPU, game client or recording is needed. An absent study produces an empty state. Missing progression evidence stops the benchmark. Keep the earlier policy and league checkouts for reproducing their exact source inventories. A new simulation module changes the set of Python files in a full tree scan.

```powershell
.\.venv\Scripts\python.exe -B -m pytest -q tests/team
.\.venv\Scripts\python.exe -B scripts/bench/teams.py
python -B tests/ui/verify_teams.py
```

The browser check requires both completed studies, the built frontend and local Playwright. Each simulation run creates a private folder, reserves 8 MB and stops at the worker limits or a 240-second deadline. A completion receipt follows successful reverse-order replay and final source checks. Incomplete folders are ignored. A changed bound file or mismatched replay fails closed. Preserve the original evidence and recover the matching checkout or run a fresh study after addressing the cause.

## Checking qualification

Use the repository root and the prepared CPU and development environments. Keep all output private.

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
.venv-cpu/Scripts/python.exe -I -B scripts/bench/qualification.py --status
```

Read validation and simulation separately. A new file hash means review is pending. Verify match identity, archives, reuse and scope before eligibility. The earlier pilot and its test remain spent. The command needs earlier completed studies but reads no replay rows.

On external power run each worker separately. The first uses the known validation match. The second runs only the original simulator.

```powershell
.venv-cpu/Scripts/python.exe -I -B scripts/bench/qualification.py
.venv/Scripts/python.exe -I -B scripts/bench/rally.py
```

Review the [protocol](../experiments/qualification.md) and the newest completed directory under `checkpoints/qualification` or `storage/simulation/rally`. An interrupted run lacks `complete.json`. Preserve it and start a fresh attempt after fixing the interruption. The deadlines are 180 and 240 seconds respectively, checked at work boundaries. A completed run may still report a failed gate. Inspect both panels, including reasons and resource measurements. Neither command updates the dashboard or unlocks larger teams.

After successful level 9 run `.venv/Scripts/python.exe -I -B scripts/bench/squad.py` on external power. Review `storage/simulation/squad` for capacity, each role and the two independent panels. Missing, changed or incomplete parent evidence prevents admission.

The current squad worker reproduces the larger replication and opens the fixed historical comparison only after both panels pass. Use revision `24fa251` for the original shared-rule screen. To check the existing retired layouts on the original host run `.venv/Scripts/python.exe -I -B scripts/bench/layouts.py --repeat`. It verifies the matching parent and saved manifest. The initial invocation without `--repeat` exclusively creates the manifest before opening either panel. Never remove the reserved manifest to rerun a holdout or treat a replay as fresh.

The current `--repeat` command checks the third probe, including both passing level 12 panels. Use the matching saved parent on the original host. Preserve prior attempts at `3334e11` and `c12c34d`. Do not run the squad worker again before verifying a saved layout manifest. See [results and limits](../experiments/qualification.md#objective-priority).
