# Set up a local research environment

Start at the root of a [Phase 1 checkout](../../README.md#quick-start-for-this-checkout) on Windows. Read the [safety policy](../../SECURITY.md) and [host inventory guide](../benchmarks/host-inventory.md). Use a trusted local checkout on a fixed drive. Keep the working directory out of synced folders. No game client, credentials or real data are needed.

## Select this checkout and one device

1. Run `powershell -NoProfile -NonInteractive -File scripts/inspect-host.ps1`. Recheck the OS, volumes, active interpreter and adapters. A missing or conflicting measurement needs investigation.
2. Create `configs/local/host.json` only if absent. Use the property names in the example and substitute a reviewed model and minimum capacity from the current report. The project root selects the storage volume. Arbitrary paths and unreviewed roots are refused. This file remains private.

```json
{
  "schema": 1,
  "storage": "project",
  "device": "gpu-0",
  "expected_model": "NVIDIA GeForce RTX 3050 6GB Laptop GPU",
  "minimum_dedicated_bytes": 6442450944
}
```

For an explicit CPU-only profile use `{"schema":1,"storage":"project","device":"cpu"}`. Use `-Adapter cpu` in the next command. An adapter alias is valid only for the snapshot where the model and capacity still agree.

3. With CPython 3.12 x64, check the fit before preparing dependencies.

```powershell
powershell -NoProfile -NonInteractive -File scripts/inspect-host.ps1 -Adapter gpu-0 -RequireComplete |
    python -B -m src.synapse.core.profile
```

This reads both the private selection and the [public limits](../../configs/hardware/laptop.json). Exit 0 indicates the full initial envelope fits. Exit 2 means a missing or stale selection, an invalid report or insufficient room for that envelope. Keep the JSON private. If the check fails, review the inventory and fit before provisioning. Never delete originals, change a driver or suppress a system warning to pass this check.

## How space is protected

The [storage plan](../../specs/27-storage-management.md) uses decimal bytes. It reserves 75 GB for the system and recovery. Requests projected below that level are refused by the default profile. Below 50 GB the separate protective floor applies. Inspection still works. The 225 GB category limits include 15 GB for dependencies. All managed work uses the project volume. Space on another drive cannot satisfy a reservation here.

[Managed roots](../../src/synapse/core/resources.py) separate demos, datasets, recordings, checkpoints, simulation, temporary outputs and environments. They are created only when needed. The estimator counts hard-linked files once per category. It rejects directory links except uv's verified alias to the exact sibling interpreter. It skips that alias and counts the actual directory once. Missing counters and unsupported file types block admission. Logical file bytes and live filesystem availability are separate constraints. Filesystem metadata, sparse files and compression can make them differ.

Before writing, reserve the worst additional bytes for final output, staging and recovery together. The SQLite book in `.runtime/reservations/` serializes writers using rollback journaling and an immediate transaction. The estimate alone grants no reservation. Outstanding work remains charged after a crash. Once a job has stopped, verify its artifacts and measured usage, then release the matching token. Never remove the book to clear a hold. Quotas cover one checkout. Multiple independent checkouts require coordinated limits.

## Retest

```powershell
powershell -NoProfile -NonInteractive -File tests/host/test-inventory.ps1
python -B -W error -m unittest discover -s tests/host -p "test_*.py"
```

The tests use synthetic devices, temporary directories and byte counts. No large test files are created.

## Provision the development tools

Use the system's trusted 64-bit Python (3.12 or later), Windows PowerShell 5.1 and an existing uv executable. The first setup needs network access. After the selection above passes, run from the repository root.

```powershell
python -B -m src.synapse.core.provision dev
.\.venv\Scripts\synapse.exe --help
.\.venv\Scripts\synapse.exe --version
.\.venv\Scripts\synapse.exe doctor
```

The [provisioner](../../src/synapse/core/provision.py) checks capacity, reserves space, verifies the [uv 0.14.0 wheel](../../scripts/uv-bootstrap.txt), and uses the local package manager to install CPython 3.12.16 under `.runtime/install/` without a PATH or registry change. It syncs the [lock](../../uv.lock) with the development group into `.venv/`. A shared project cache lives in `.uv-cache/`. Do not activate a different environment in this shell. Keep installer logs private. If a folder already exists without the managed marker, inspect it and use another checkout. Never delete an unrecognized environment.

The base CLI uses only the standard library. Its CPU check verifies the interpreter, a synthetic arithmetic result and a JSON round trip. Missing PyTorch is expected here. `synapse profile` accepts a fresh inventory on standard input when invoked from the checkout root. The first host inventory describes the system tools. `synapse doctor` describes the selected project interpreter.

### Offline verification and lock maintenance

```powershell
python -B -m src.synapse.core.provision dev --offline
.\.venv\Scripts\python.exe -B tools/check_lock.py
.\.venv\Scripts\ruff.exe check src tests scripts/bench tools/check_lock.py
.\.venv\Scripts\ruff.exe format --check src tests scripts/bench tools/check_lock.py
.\.venv\Scripts\mypy.exe src/synapse
.\.venv\Scripts\python.exe -B -m pytest -q
```

[The lock test](../../tools/check_lock.py) rebuilds a fresh base environment from the cache. It checks help, version and CPU output, changes the manifest in the disposable copy, expects rejection, then restores and rechecks. For an intentional dependency change, review the package and index, edit [pyproject.toml](../../pyproject.toml), set `$env:UV_CACHE_DIR = Join-Path $PWD '.uv-cache'` in a dedicated shell, and run `.\.runtime\install\bootstrap\bin\uv.exe lock --python .\.runtime\install\python\cpython-3.12.16-windows-x86_64-none\python.exe`. Inspect every changed source and digest. Reprovision, repeat the tests and commit the manifest and lock together.

The development group also includes the [local command center service](../api/local-v1.md). The base CLI and tensor profiles remain independent. After a project metadata change, re-run the relevant provision commands with `--offline` if their dependencies are cached. A managed profile with verified current dependencies reserves 128 MiB for the local package refresh, then performs an exact locked sync. If a dependency is missing, the normal full installation budget still applies.

## Optional tensor profiles

Provision the development tools first. With approval for large downloads, provision the CPU profile. Use the CUDA profile only on a reviewed NVIDIA host with the matching driver capability, available headroom and a current local selection. These commands use separate directories and the same reviewed lock. They leave system Python and the installed CUDA toolkit alone.

```powershell
python -B -m src.synapse.core.provision cpu
.\.venv-cpu\Scripts\synapse.exe qualify --device cpu
python -B -m src.synapse.core.provision cuda
.\.venv-cuda\Scripts\synapse.exe qualify --device cuda
.\.venv\Scripts\python.exe -B tests/smoke/verify_profiles.py --cuda
```

Omit the last three commands for CPU-only use and run `.\.venv\Scripts\python.exe -B tests/smoke/verify_profiles.py`. A missing profile or unavailable device exits 2. A failed numerical operation exits 1. Inspect the [qualifying operations and tolerances](../benchmarks/qualification.md). The GPU check requires a fresh selection, adequate free memory, a temperature reading and no device remapping. A failed GPU check leaves the CPU command available. Repeat the provision command with `--offline` to check a cached installation without another download.

The setup reserves a conservative 1.5 GB for each new dev or CPU profile and 11 GB for a new CUDA profile. A current environment can be checked without charging a second install. The 15 GB category cap still applies to their combined measured footprint. After interruption check for a stopped installer and measure usage before releasing an outstanding hold. A checkout without an ownership marker is never overwritten automatically.

## Reproduce the synthetic workload

Run the [qualification check](../benchmarks/qualification.md) first. Read the [timing and stop rules](../benchmarks/environment-protocol.md). Use external power, preserve normal cooling and leave the device accessible. Run one command at a time. Each prints JSON and stores a private event trace under `.runtime/diagnostics/`. No training data, checkpoint or model is written.

```powershell
.\.venv-cpu\Scripts\synapse.exe benchmark --device cpu --mode pressure
.\.venv-cuda\Scripts\synapse.exe benchmark --device cuda --mode pressure
.\.venv-cpu\Scripts\synapse.exe benchmark --device cpu --mode sweep
.\.venv-cpu\Scripts\synapse.exe benchmark --device cpu --mode sweep
.\.venv-cuda\Scripts\synapse.exe benchmark --device cuda --mode sweep
.\.venv-cuda\Scripts\synapse.exe benchmark --device cuda --mode sweep
```

The pressure exercise injects two refusals without filling memory. Its last step uses actual finite tensor operations. Each sweep covers four batch sizes in a fresh process. Read the `status` and `run_id` from each response. Put the two CPU and two CUDA **sweep** IDs into the PowerShell variables used below. Keep each pair in time order. Different IDs are required for each trial.

```powershell
.\.venv\Scripts\python.exe -B scripts/bench/compare.py --cpu $cpuA $cpuB --cuda $cudaA $cudaB
```

The reader checks timing totals, batch coverage, hardware, workload and lock digests and numerical agreement. It refuses duplicate or incomplete reports. The optional `--svg` flag prints a chart of the reviewed rates as UTF-8. Preserve the original reports and review the chart before sharing. The [reference measurements](../benchmarks/phase-1.md) belong to one host and cannot establish a result on another.

### Sustained check

Run the sustained command only after checking the current telemetry, available budget and explicit approval for the workload. The [selection rule](../benchmarks/environment-protocol.md#decision-rule) chose 32 on the reference laptop. Substitute the measured GPU batch if your result differs. After the run, assign its ID to `$stable` for the comparison.

```powershell
.\.venv-cuda\Scripts\synapse.exe benchmark --device cuda --mode sustained --batch 32
.\.venv\Scripts\python.exe -B scripts/bench/compare.py --cpu $cpuA $cpuB --cuda $cudaA $cudaB --sustained $stable
```

The command takes at least ten minutes and exits 2 on a stopped or failed trial. Press Ctrl+C to request interruption. After a stop, review the last recorded stage, reason, elapsed time and completed steps. Never combine partial trials. A clean stop releases the reservation. After a hard kill, first verify the job has ended, inspect the incomplete private trace and reconcile recorded holds. The benchmark never silently lowers a batch, disables a thermal safeguard or changes power settings.

## Removal

Close the project processes and check for unfinished reservations. After verifying ownership, remove only the disposable environments, `.uv-cache/` and `.runtime/install/` from this checkout. Removing the cache requires downloading packages again. Keep the local selection, reservation book, reports and research files separate. No system uninstaller is needed.
