# Check a recorded forecast at two sampling rates

Open **Evidence → Transfer** in the [command center](command-center.md). An empty page means no complete private comparison is available. The app never substitutes a simulation. The local run requires external power, an idle worker, the locked CPU and parser environments, current analysis and training permissions and a completed [recorded team study](teams.md) for the selected Mirage pilot.

```powershell
$env:OPENBLAS_NUM_THREADS = "1"
.\.venv\Scripts\python.exe -B -m pytest -q tests/transfer
.\.venv-cpu\Scripts\python.exe -I -B tests/transfer/verify_transfer.py
.\.venv-cpu\Scripts\python.exe -I -B scripts/bench/transfer.py
```

The first two commands test small fixtures. The last reads only the reviewed validation replay and verifies its original demo. It uses the existing Phase 13 weights, one OpenBLAS thread, a 41 MB reservation including recovery and a 180-second deadline. Private reports and manifests live under `checkpoints/transfer`. Keep terminal output private. Reload Transfer after a run. If your console predates the route, quit the idle console with `q` and restart the updated build.

1. Under **Sampling rate**, **All situations** shows mean error for the same player windows at both sampling rates. Lower is better. **2v2 only** filters to moments with two players alive per side.
2. **Change at 4 Hz** gives every round equal weight. The dots show change in error. The lines show within-match bootstrap intervals. Weighting can make the chart differ from subtraction of the table columns.
3. Open **Method, coverage and resource use** to check dropped endpoints and CPU costs. Review the [limits](../research/transfer.md) before interpreting the result.

The reader ignores interrupted runs. A changed parent, source code, permission or output invalidates the comparison. Verify consent and restore the matching checkout or create a new authorized comparison. Never alter an old receipt. To check the built console with local Playwright and a private completed study, run `python -B tests/ui/verify_transfer.py`.

## Restart recovery

After updating the console, reload the page to fetch the new client. A tab that still says independent evaluation is blocked uses an older build. On startup the console first checks stored recordings for up to five seconds. The idle worker then continues one copy at a time. The Transfer tabs retry pending verification for roughly 30 seconds. If it takes longer, wait for the checks to finish and choose **Retry**. For persistent failures check the [intake status](demo-intake.md), grant history and matching checkpoint. The simulator has its own evidence.

## Independent recordings

Open **Evidence → Transfer → Independent**. Select a match to compare the three frozen predictors at both rates. The 8 Hz and 4 Hz buttons switch the teammate error shown in the list. Choose **All matches** for the equal-match mean. The offline simulator results below use wins. Choose **Sampling rate** for the original validation pilot or **CPU inference** for timings. Match labels come from optional local `configs/private/holdout-labels.json`, a mapping of reviewed match numbers to short display names. Without it, the console numbers the matches. Use [the independent study](../experiments/independent.md) for the separate five-match evaluation. On the authorized host keep the original match list, reviewed private grant, download inventory, permit, cohort, vault objects, parser environments and frozen model in place. The worker checks these against the catalog. This workflow requires external power and an idle local worker.

From the project root in PowerShell, verify the existing dataset receipts and replay the retired scores.

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
rtk proxy .venv/Scripts/python.exe -I -B scripts/bench/prepare_independent.py
rtk proxy .venv-cpu/Scripts/python.exe -I -B scripts/bench/independent.py --repeat
rtk proxy .venv-cpu/Scripts/python.exe -I -B scripts/bench/qualification.py --status
```

Preparation runs Awpy and demoparser2 sequentially for missing match directories and verifies completed ones under `datasets/independent`. Inspect `scores.json` and `resources.json` under `checkpoints/independent/panel-1` locally. Only the initial invocation without `--repeat` reserves a new panel. It has already run. Never remove its manifest to reopen the cohort. A missing completion receipt requires investigation. The status count excludes every opened panel member. Keep all private material out of Git.
