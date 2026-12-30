# Read the generated map

Start the [local console](command-center.md) from this branch. If an older console is open, finish any jobs and exit with `q` before restarting. Choose **Maps**. The grid uses two original paths and needs no demo, imagery, GPU or native reader.

1. Choose **Both tracks** and **All heights**. At the last sample the two tracks span 12 seconds each. Occupancy totals **23.9 player-seconds**. Track B starts a new life at 8.7 s, so the interval from 8.6 to 8.7 s is excluded. Track A contributes 12.0 s.
2. Step forward from the first sample or use the timeline arrow keys. Each step advances 100 ms. Home and End reach the limits. Play at 0.25×, 0.5×, 1× or 2×. The moving markers show the selected instant. The paths and occupancy summarize the selected tracks from the start through the selected instant. Return to End before comparing full-run totals.
3. At 6.0 s the tracks switch height bands. Lower means Z below 64 and upper includes 64. Choose **Unknown Z** to isolate 0.9 s on B from 6.6 s up to 7.5 s. Selecting only A now leaves no valid intervals.
4. Toggle paths and occupancy independently. Zoom in, drag to pan or focus the pan control and press an arrow key. Reset the view. X increases to the right and Y increases upward. The grid spans −800 to 800 and −450 to 450 in generated units. A cell is 50 units square. The maximum edges belong to the last cells.

Each valid interval contributes its duration to the starting cell. The final sample adds no time. Filtered time is valid time outside the selection. Invalid boundaries break paths and contribute no dwell. Cell percentages use total valid player-seconds in the selection. Shading scales to the busiest cell in the selection, so compare percentages when changing filters. Empty cells have no measurement.

## Verify

From the project root with the development profile and [built client](command-center.md#verify-a-build), run these checks.

```powershell
.\.venv\Scripts\python.exe -B -m pytest -q tests/spatial tests/parsing tests/acquisition/test_analysis.py
python -B tests/ui/verify_maps.py
```

[Grid tests](../../tests/spatial/test_grid.py) cover orientation, distance, inverse error below half a screen pixel, anchored zoom and time accounting. [Browser checks](../../tests/ui/verify_maps.py) use a disposable catalog. Real landmarks, map versions and replay clocks still need independent verification. See the [reader audit](../research/parser-audit.md).
