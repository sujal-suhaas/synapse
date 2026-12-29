# Operate the local command center

The console runs a small CPU motion check on generated paths. It needs neither a GPU nor a recording. It cannot import replay files, train a network or control a game. Keep the terminal open while using it.

## Build on Windows

Use a trusted checkout of [feat/phase-2](https://github.com/sujal-suhaas/synapse/tree/feat/phase-2). Follow [local setup](local-setup.md) to review the host, choose a volume and provision the development environment. Use 64-bit Node.js 26.13.1 with npm 11.20.0. From the project root, run the following in PowerShell.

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

## Verify a build

```powershell
.\.venv\Scripts\python.exe -B scripts/prepare_console.py
.\.venv\Scripts\python.exe -B -m pytest -q tests/ui tests/api
npm.cmd --prefix frontend --cache .runtime/install/npm run lint
npm.cmd --prefix frontend --cache .runtime/install/npm run typecheck
npm.cmd --prefix frontend --cache .runtime/install/npm test
npm.cmd --prefix frontend --cache .runtime/install/npm run build
python -B tests/ui/verify_console.py
```

The final command is an optional local integration test using an existing Python Playwright and matching Chromium installation. The [driver](../../tests/ui/verify_console.py) starts a real service on an ephemeral loopback port, a disposable catalog and a private browser context. It checks keyboard navigation, narrow layouts, two-tab conflicts, queueing, pause, resume, stop, retry, tab closure and completion. It never resets the working catalog. The test launches no game or training workload. Use `--preview` only for private layout checks in `.runtime/qa`. Keep those files out of reports and Git.

The [frontend workflow](../../.github/workflows/frontend.yml) runs the locked client build, lint, type and unit checks on Linux. [Environment checks](../../.github/workflows/environment.yml) cover the Python lock, frontend lock review and loopback tests. The Windows browser check remains separate.
