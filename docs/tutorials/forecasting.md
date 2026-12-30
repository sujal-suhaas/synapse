# Run a private movement comparison

This operator workflow requires a verified [Mirage pilot](private-pilot.md), a current training grant on every exact input and the [locked environments](local-setup.md). A separate CPU profile fits controls. The CUDA profile trains the two networks. Nothing contacts a game, takes input from a client or downloads data during execution.

## Review the current result

Use **Datasets → Pilot → Review results** after the report has been selected. Compare mean, median and p90 over the same examples. Select one predictor and switch between the first eligible window and the largest error for seed 17 of the validation winner. The dashed line measures the distance between forecast and recorded endpoint. The markers cover one instant. Never infer a continuous route from them.

Choose **Maps → Review training round** for recorded playback. Press **Play tracks**. Toggle **Map** to compare with world coordinates. Zoom, pan, step, filter height and jump to deaths. If an older launcher is running, follow [restart and pairing](../troubleshooting/README.md).

## Optional licensed drawing

Minimaps by [setpos.gg](https://setpos.gg). The [community drawing and calibration](https://github.com/setposgg/cs2-minimaps/tree/6176dd632803196da4ea1036b31217f655fb4631) use the [CC BY 4.0 license](https://creativecommons.org/licenses/by/4.0/). The drawing stays in ignored storage. To enable it on a new machine, save [this specific PNG](https://raw.githubusercontent.com/setposgg/cs2-minimaps/6176dd632803196da4ea1036b31217f655fb4631/maps/mirage/mirage-1024.png) at `maps/setpos/mirage-1024.png`. Run `npm.cmd --prefix frontend --cache .runtime/install/npm run build`. The [build](../../frontend/vite.config.mjs) embeds only the known digest and size. A missing or changed drawing leaves the grid available. The app makes no network request for artwork. No image is part of a model input.

## Start a new authorized comparison

Review the [frozen protocol](../experiments/phase-6.md) first. The original test cohort is spent once opened. Use a new untouched test cohort for another confirmatory comparison. Connect external power and provide cooling. Leave at least 2 GB in the checkpoint allowance in addition to the system reserve. Keep the worker free. Run from the repository root. Keep the printed run ID private.

```powershell
.\.venv-cpu\Scripts\python.exe -I -B scripts/forecast.py controls
```

Set `$run` to that private identifier. Run these commands in order, checking each exit status. The first pause deliberately closes the process after five updates. The next process verifies the next indices, loss and predictions against a separate one-step continuation.

```powershell
foreach ($model in @('feedforward','gru')) {
    foreach ($trial in @('17 --pause-after 5','17 --resume','41','73')) {
        $options = $trial.Split(' ')
        .\.venv-cuda\Scripts\python.exe -I -B scripts/forecast.py train $run $model @options --device cuda
        if ($LASTEXITCODE -ne 0) { throw 'Inspect the private journal before resuming.' }
    }
}
```

A periodic snapshot follows every 500 updates and each epoch. Use `--save-at N` for a manual boundary or `--pause-after N` before a nonfinal batch. Keep every manual and automatic version. No automatic pruning. Use `--resume` for the current checkpoint. For an explicitly reviewed earlier snapshot use `--resume --prior ID` in the same trial. A rollback preserves older files and events. Replayed epochs update canonical epoch pointers. Never supply external checkpoint files.

A process failure can strand a reservation. Check the active worker, catalog, files and free space before reconciling only the abandoned hold. After a power, memory or thermal interruption, wait for a safe reading and restore explicitly. Do not override guard limits. For an OS reboot exercise, pause when idle, record the step and checkpoint digest, restart the machine yourself, recheck the host and resume. Process restart alone does not certify survival of a hardware outage.

## Lock and score

After all six runs and both restart proofs, freeze choices and predictions. Verify the completed stage before the next command.

```powershell
.\.venv-cuda\Scripts\python.exe -I -B scripts/forecast.py freeze $run
.\.venv-cpu\Scripts\python.exe -I -B scripts/forecast.py score $run
.\.venv-cpu\Scripts\python.exe -I -B scripts/forecast.py review $run
```

Only `score` opens sealed labels. It first writes an exclusive split marker. An interruption after that marker requires review. Never remove it for a retry. The final command pins a short report for paired review. Full individual predictions, source bindings, metrics, event logs and model versions remain in the private checkpoint directory. No public reports may include private match details or measurements.
