# Recover a local diagnostic

The Phase 2 coordinator handles one CPU worker per checkout. Synthetic motion checks use generated input only. No user files are needed. Keep the whole `.runtime` directory private.

## Work and ownership

Each block generates 128 one-dimensional paths with a fixed seed of 17 plus the block index. The diagnostic extrapolates the current velocity for eight ticks at 16 Hz. It compares the forecast with eight generated displacements, each changing velocity by a random integer between −4 and 4 mm per tick. The result is the mean absolute error in millimetres on these artificial paths. It is a repeatable software check, with no claim about player skill or model quality.

Quick, standard and extended jobs contain 24, 60 and 120 blocks. A worker waits half a second between blocks so controls can be exercised without a heavy laptop load. Wall time also includes startup, calculation and local commits. The results are independent of pacing.

- **Pause** requests a durable boundary. Wait for `PAUSED`. Resume verifies the persisted total against the same generated prefix before doing new work.
- **Stop** is terminal. An accepted stop wins a race with publication. A retry creates a new job linked to the stopped or failed one.
- **Disconnect** leaves the worker running. Closing the local service can leave a job `INTERRUPTED`. Reopen, review the last confirmed block, then explicitly resume or stop it. A missed heartbeat is a warning. A live worker still owns its slot.

## Catalog and file recovery

[Schema 1](../../src/synapse/storage/schema.py) extends the original SQLite reservation book. A new install has no prior state. An existing version-zero book must have no outstanding holds and gets a consistent snapshot before the upgrade. The migration checks schema identity, integrity and foreign keys in a rollback-journal transaction. Newer unknown versions are refused. Preserve both the source and the snapshot if the upgrade fails.

Claims bind the job, an attempt ID, its generation, the CPU slot, an output intent and a 2 MiB peak reservation. A child never opens the database. The coordinator validates progress and alone can publish. On Windows the coordinator and worker each hold a separate operating-system byte lock. Reopening requires exclusive ownership and proof the prior worker released its lock. If either lock is busy, wait for that instance to exit. Do not remove lock files or release holds by hand.

The child writes a new staged file. The coordinator verifies its size and exact content, finalizes at a unique location and verifies again. Only the committed reference makes it available. After a crash, an unfinished stage or unreferenced final stays excluded for review. Missing or changed outputs become unavailable. No originals are removed. If an output is damaged, preserve it and compare a verified backup. The catalog never treats a duplicate command receipt as a fresh launch.

## Back up and test a restore

Stop the service after active work reaches a safe boundary. Check free space first. Use the [development environment](local-setup.md#provision-the-development-tools) from the project root.

```powershell
$copy = .\.venv\Scripts\synapse.exe catalog backup | ConvertFrom-Json
if ($LASTEXITCODE -ne 0 -or $copy.status -ne 'verified') { throw 'Backup refused' }
.\.venv\Scripts\synapse.exe catalog restore-check $copy.id
```

The first command saves a consistent database snapshot, counts, digests and all verified job outputs under `.runtime/console/backups/`. The second checks them in a new directory under `.runtime/console/restores/`. An independent epoch and new control revisions invalidate stale clients. Keep the returned IDs private. The live checkout stays untouched by the rehearsal. A backup on the same volume cannot cover loss of that drive.

If the check refuses a copy, preserve the incomplete directory. Confirm that jobs and other reservations are quiescent, the selected checkout is correct, all referenced outputs exist and free space exceeds the protected reserve. Never replace a working catalog in place. Promotion of a restored copy and deletion of old backups require separate review.

[Transaction and file tests](../../tests/storage/test_catalog.py) · [Process tests](../../tests/storage/test_supervisor.py) · [Restore tests](../../tests/storage/test_recovery.py) · [SQLite backup API](https://www.sqlite.org/backup.html)
