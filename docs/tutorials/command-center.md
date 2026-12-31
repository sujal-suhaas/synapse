# Operate the local command center

The console runs a CPU motion check on generated paths and [imports approved local demos](demo-intake.md). Both share one worker. A diagnostic needs neither a GPU nor a recording. Private pilot review requires a selected dataset. [Interactive CPU training](training.md) shares the worker gate. The [sealed comparison](forecasting.md) uses a separate terminal workflow. Game control is unavailable. Keep the terminal open while using the console.

## Build on Windows

Use a trusted checkout of [feat/phase-15](https://github.com/sujal-suhaas/synapse/tree/feat/phase-15). Follow [local setup](local-setup.md) to review the host, choose a volume and provision the development environment. Use 64-bit Node.js 26.13.1 with npm 11.20.0. From the project root, run the following in PowerShell.

```powershell
python -B -m src.synapse.core.provision dev
.\.venv\Scripts\python.exe -B scripts/prepare_console.py --install
npm.cmd --prefix frontend --cache .runtime/install/npm run build
.\.venv\Scripts\synapse.exe console
```

The [installer](../../scripts/prepare_console.py) checks the private [manifest](../../frontend/package.json), exact versions and [registry lock](../../frontend/package-lock.json). It reserves 600 MB against the shared 15 GB dependency budget. It places downloaded packages under `.runtime/install/npm` and dependencies in `frontend/node_modules`. Lifecycle scripts are disabled. It refuses an unrecognized installation, local npm configuration or a mismatched toolchain. Preserve unrecognized files and use a separate checkout. After the first successful install, add `--offline` to both Python setup commands to reuse the local caches.

Build only in this project's disposable `frontend/dist` directory. Keep personal files out of that directory. Vite replaces its contents on rebuild. The [service](../api/local-v1.md) serves this build and the API together on loopback. No development server or remote assets are needed. The optional port argument accepts 1024–65535. Run the launcher directly in an interactive terminal with both input and output attached.

## Pair a browser

1. Open the exact local address printed by the launcher, normally `http://127.0.0.1:8765`. Enter the twelve characters from the terminal in **Pairing code**. The code is single use and lasts five minutes. Press Enter in the terminal to replace it.
2. **Overview** shows the latest job and recent activity. **Guide** explains the check. Use Tab to move between controls. Escape closes an open dialog and returns focus. On a narrow screen, choose **Open navigation** to switch workspaces.
3. In **Jobs**, choose **New motion check** and review the preset. Quick checks 3,072 paths in 24 blocks. It waits 12 seconds across those blocks, plus startup and storage time. Each admitted job reserves 2 MiB of temporary space. One job runs at a time.
4. Choose **Start check**. Look for the confirmed state and count of saved blocks. Queue another check to see its position. A request can be accepted before its effect is complete. Pause waits for a saved boundary. Resume verifies the prefix before continuing. Stop ends the selected job after confirmation. A retry creates a new linked job from the start.
5. Close the tab and reopen the same address. The local worker continues independently. Expand **Job details** for the last heartbeat, attempt, saved boundary, output status and digest. [Interpret the motion error](job-recovery.md) only as a repeatability check on artificial paths.
6. In **Settings**, review changed values before saving. If a second tab updates the same revision, compare its values with your draft. Keep your edits to reapply only those fields, then review again. Discard reloads current preferences. Navigating away ends the unsaved draft.
7. Sign out to revoke this browser's session. The session also expires after one hour. Use `q` and Enter in the terminal to shut down the service. An interrupted job can require explicit resumption after restart. See [recovery](job-recovery.md) before changing anything in the private runtime directory.

The shell leaves controls disabled while disconnected. It fetches an authoritative snapshot before restoring actions. If the launcher was restarted, pair again. Never share codes, cookies, terminal output or private workspace paths. This is a trusted, single-owner machine interface. Do not expose it through a proxy or tunnel.

## Inspect demo intake

Choose **Datasets**. **Sources** lists registered selections and current permissions. **Intake queue** tracks individual files. **Registry** groups verified copies by content. [Follow the intake walkthrough](demo-intake.md) before registering a file. **Pilot** shows the [verified selection](private-pilot.md). The console has no built-in downloader.

The top bar counts open diagnostic jobs and active import items. Open **Job monitor** for a breakdown. The number of registered demos on **Overview** includes restricted entries. It describes neither independent matches nor available training samples.

## Inspect the same moment across counters

1. Open **Hardware**. Wait for two readings. Choose **1 min**, **3 min** or **5 min**. The solid line with a round marker shows CPU use. The dashed line with a square marker shows GPU use when the selected adapter is available. Both include work outside SYNAPSE. The timeline contains at most 300 readings from this service session.
2. Focus **Inspect sample** and use the arrow keys. Home selects the oldest visible reading. End, Escape or **Latest** returns to live display. Clicking or dragging selects the nearest timestamp. A fixed point stays selected until it leaves the visible window. **Table** exposes the values as text.
3. Check memory, power, disk rates and temperature for the selected time in the side panel. Resize it with **Detail width**, or open **Details** on a smaller screen. A missing sensor has a reason and, where known, the most recent valid time. This provider has no verified CPU temperature reading. Gaps are left open.
4. Under **Settings**, choose a 1, 2 or 5 second interval and review the GPU temperature and disk space alerts. A stale view keeps its last known time. Wait for fresh data before interpreting it. Follow [the hold instructions](job-recovery.md#when-dispatch-is-on-hold) if the scheduler pauses a job.

## Check capacity and project status

- **Storage** shows current free space, outstanding holds and the amount left after protecting 75 GB for recovery. Choose **Exact bytes** for precise counts. At narrow widths, tab to the labelled category table and use the arrow keys to scroll across it. Managed category totals count logical bytes. Other files and applications also use the volume.
- **Next motion check** estimates the effect of a 2 MiB temporary hold. Wait for the first inventory to finish. A stale scan, inaccessible category or missing reservation count can prevent an estimate. For demo space estimates, open the import preview in **Datasets**. The worker rechecks admission. No automatic cleanup runs.
- **Maps** offers [generated playback and occupancy](calibration.md) without an import. Choose **Review training round** for a selected private preview. The [Mirage drawing](forecasting.md#optional-licensed-drawing) is optional. Open **Datasets → Pilot → Review results** for scored examples.
- **Experiments → Speed study** opens the [private comparison](../experiments/behavior.md#private-review). Verify the view with `python -B tests/ui/verify_behavior.py` using generated evidence.
- **Simulation** opens the [original relay lab](simulation.md). Choose a course and controller, inspect visibility and verify a saved trace.
- **Simulation → Policy study** reads the [latest local comparison](../experiments/relay-policy.md) and its progression evidence. Refresh after a run completes.
- **Interaction** sits below **Workspace**. Choose **Self-play** under **Simulation** to open the [arena](arena.md) for verified local studies, replay and comparison. On a phone, use **Open navigation** in the top left. A tab left open during a frontend rebuild needs a refresh.
- **Datasets → Vision** opens [Beacon Lane](vision.md) for voluntary local review and the generated comparison.
- **Interaction → Teams** opens the [recorded team study](teams.md). The simulation archive preserves the two earlier advancement panels.
- **Evidence → Transfer** compares frozen forecasts on the same real match. Switch between all windows and 2v2 moments in the [walkthrough](transfer.md).
- **Evidence → Transfer → CPU inference** opens the [private CPU comparison](../experiments/inference.md). Choose a batch size and timing statistic.
- **Project** displays the three Phase 15 tasks, the next open task and the full plan. Check the source revision and whether the plan and ledger match it. If the local documents have changed, review the files directly. The tracker reads only approved fields. Public GitHub references open separately when selected. Planned workspaces explain their prerequisites.

## Verify a build

```powershell
.\.venv\Scripts\python.exe -B scripts/prepare_console.py
.\.venv\Scripts\python.exe -B -m pytest -q tests/ui tests/api tests/integration tests/storage tests/acquisition
npm.cmd --prefix frontend --cache .runtime/install/npm run lint
npm.cmd --prefix frontend --cache .runtime/install/npm run typecheck
npm.cmd --prefix frontend --cache .runtime/install/npm test
npm.cmd --prefix frontend --cache .runtime/install/npm run build
python -B tests/ui/verify_console.py
python -B tests/ui/verify_intake.py
python -B tests/ui/verify_maps.py
python -B tests/ui/verify_pilot.py
```

The final four commands use an existing Python Playwright and matching Chromium installation. Each starts a real service on an ephemeral loopback port with a disposable catalog and a private browser context. The [console test](../../tests/ui/verify_console.py) covers navigation, narrow layouts, sensor selection, storage, project status, settings conflicts, reconnection and the diagnostic lifecycle. The [intake test](../../tests/ui/verify_intake.py) covers an empty inbox and generated files, permission review, a lost receipt, queue cancellation and retry, duplicates, stale data and withdrawal from another tab. The [map check](../../tests/ui/verify_maps.py) exercises filters, playback and navigation. The [pilot check](../../tests/ui/verify_pilot.py) covers selection and replay using generated responses. None reads your working catalog or inbox. Use `--preview` only for private layout checks in `.runtime/qa`. Keep those files out of reports and Git.

Use the separate [responsiveness protocol](../benchmarks/console-protocol.md) for a dense timeline and a full 50-job window. It requires stable external power, cooling and available memory. An ordinary browser check produces no benchmark result.

The [first measured run](../benchmarks/phase-2.md) separates local feedback, snapshot reads and committed event delivery. If the page will not connect or a job waits, see [troubleshooting](../troubleshooting/README.md#a-local-check-stalls).

The [frontend workflow](../../.github/workflows/frontend.yml) runs the locked client build, lint, type and unit checks on Linux. [Environment checks](../../.github/workflows/environment.yml) cover the Python lock, frontend lock review and loopback tests. The Windows browser check remains separate.
