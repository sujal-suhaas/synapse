# Check a recorded forecast at two sampling rates

Open **Evidence → Transfer** in the [command center](command-center.md). An empty page means no complete private comparison is available. The app never substitutes a simulation. The local run requires external power, an idle worker, the locked CPU and parser environments, current analysis and training permissions and a completed [recorded team study](teams.md) for the selected Mirage pilot.

```powershell
$env:OPENBLAS_NUM_THREADS = "1"
.\.venv\Scripts\python.exe -B -m pytest -q tests/transfer
.\.venv-cpu\Scripts\python.exe -I -B tests/transfer/verify_transfer.py
.\.venv-cpu\Scripts\python.exe -I -B scripts/bench/transfer.py
```

The first two commands test small fixtures. The last reads only the reviewed validation replay and verifies its original demo. It uses the existing Phase 13 weights, one OpenBLAS thread, a 41 MB reservation including recovery and a 180-second deadline. Private reports and manifests live under `checkpoints/transfer`. Keep terminal output private. Reload Transfer after a run. If your console predates the route, quit the idle console with `q` and restart the updated build.

1. **All situations** shows mean error for the same player windows at both sampling rates. Lower is better. **2v2 only** filters to moments with two players alive per side.
2. **Change at 4 Hz** gives every round equal weight. The dots show change in error. The lines show within-match bootstrap intervals. Weighting can make the chart differ from subtraction of the table columns.
3. Open **Method, coverage and resource use** to check dropped endpoints and CPU costs. Review the [limits](../research/transfer.md) before interpreting the result.

The reader ignores interrupted runs. A changed parent, source code, permission or output invalidates the comparison. Verify consent and restore the matching checkout or create a new authorized comparison. Never alter an old receipt. To check the built console with local Playwright and a private completed study, run `python -B tests/ui/verify_transfer.py`.
