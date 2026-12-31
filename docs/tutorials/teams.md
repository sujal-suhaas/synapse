# Watching two teammates in Crosswind

Start the [command center](command-center.md). If a server is still using an earlier branch, wait for idle jobs, quit with `q` and start `.\.venv\Scripts\synapse.exe console` again. Pair and open **Interaction → Teams**. Self-play retains the original duel league.

1. Choose a strategy and starting seed. Cyan players start west and amber players east. The numbered markers show upper and lower starters, the arrows show heading and three bars indicate health. A faded marker has been eliminated.
2. Press **Play** or step through individual frames. A tick is 1/16 second. Trails show recent positions. Short lines indicate a pulse. Hold the center for eight uninterrupted ticks or eliminate the other team. This is a spectator view. Each controller receives only masked contacts.
3. **Swap sides** moves the chosen lineup to the opposite side of the same field. Outcome labels follow that lineup. Change strategies to compare matched starting positions. The bars below show wins, draws and losses over 100 games each. The gate always describes the shared candidate.
4. Look at the two panels separately. Each requires 28 wins and at most 5% friendly impacts. [Full results](../experiments/crosswind.md) explain the first-panel miss, retention and limits on larger trials.

## Reproduction

Use the locked development environment on external power with an idle worker, the existing complete Phase 10 progression receipts and adequate headroom. No GPU, game client or recording is needed. An absent study produces an empty state. Missing progression evidence stops the benchmark. Keep the earlier policy and league checkouts for reproducing their exact source inventories. A new simulation module changes the set of Python files in a full tree scan.

```powershell
.\.venv\Scripts\python.exe -B -m pytest -q tests/team
.\.venv\Scripts\python.exe -B scripts/bench/teams.py
python -B tests/ui/verify_teams.py
```

The browser check requires the built frontend and local Playwright. Each run creates a private folder, reserves 8 MB and stops at the worker limits or a 240-second deadline. A completion receipt follows successful reverse-order replay and final source checks. Incomplete folders are ignored. A changed bound file or mismatched replay fails closed. Preserve the original evidence and recover the matching checkout or run a fresh study after addressing the cause.
