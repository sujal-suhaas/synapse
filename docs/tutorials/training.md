# Train and inspect a movement model

Use the [Windows console](command-center.md) and the [local CPU environment](local-setup.md) from the same checkout. Keep the laptop connected to power and wait for imports and diagnostics to finish. Restart an older console after rebuilding the client. Pair locally and open **Learning → Training**.

## Start and control a run

1. Begin with **Generated motion**. Choose a feedforward network or a GRU. Advanced settings cover batch, seed, learning rate, weight decay, dropout and an optional activation summary. The shape is fixed at 32 observations by 16 channels. Both networks return horizontal displacement half a second ahead.
2. Choose **Review settings**. Check the changes, resource allowances and effective batch. Changes invalidate the review. **Start training** commits the draft and reserves 256 MiB of checkpoint space. CPU FP32 uses AdamW and coordinate MSE. Each update clips the global gradient norm to 1. The epoch limit is 1–6 with patience 5. No GPU memory is requested.
3. Follow **Training** for the worker state, saved update, loss and validation error. The jobs drawer tracks diagnostics and imports separately. A dash means the worker has yet to report a measurement. The time includes preparation inside the measured attempt and a short yield between updates. Use measured throughput for this interface only.
4. **Save checkpoint** writes at a safe update and returns to training. **Pause** saves before reporting Paused. Wait for that state before leaving. **Resume** restores optimizer, random state, order and cursor in another process. Closing the tab leaves the worker running. Reopen Training to read the durable state. A confirmed **Stop** is terminal. Completion can win a race with a final command.
5. **Evaluate validation** uses the best saved version or the latest when no best exists. **Duplicate experiment** starts a linked draft with fresh weights. If the code, dataset review or checkpoint changed, verify files and use a new reviewed draft. Never edit a receipt to force resume.

## Compare two versions

Train a second architecture on the same source. In **Experiments**, search by name, seed, model or state. Compare settings and read exact values below the curves. Validation mean distance uses world units and lower is better. Coordinate MSE uses squared units. Each point is one completed epoch at its actual optimizer update. Different dataset bindings disable the overlay.

In **Models**, verify the latest and best checkpoints and recent events. Promote a completed version to select it locally for its dataset. To roll back, select an earlier promoted version and confirm **Roll back**. The previous files remain intact. Archive only inactive versions and restore them before use. Generated runs allow a single local JSON export after preview. It contains review metadata, curves and layer summaries. Keep all files in `checkpoints/console-v1` private. There is no model deletion, public export or automatic deployment.

## Investigate one error

**Inspector** lists the measured forward pass. Tab to a layer and press Enter. Read the dimensions, weight count and optional activation statistics. B denotes windows in a batch. GRU passes the final hidden state to the head. The sample covers at most 4,096 values per leaf in evaluation mode. The reported duration measures an initial instrumented pass including the forward computation. It cannot isolate hook overhead. No continuous sampling runs during updates.

In **Predictions**, select a completed model, a validation case and optionally another compatible version. Move the frame slider to inspect raw past features. The forecast always starts at frame 32. **Commit forecasts** fixes the best version, stationary and velocity endpoints, and the optional comparison. **Reveal endpoint** adds a ring at the actual position and scores straight-line distance. Dashed lines illustrate displacement only. A missing label leaves every error unavailable. Try the last generated case for that path. Changing case or model or reloading clears the displayed answer.

## Scope and recovery

The generated profile uses 2,048 training and 256 validation windows with fixed motion seeds 71 and 121. The optional private pilot uses 1,024 evenly spaced labelled rows per training group and 1,024 validation rows. Its 24 teaching contexts use past support only. Their labels can be absent. Current training clearance is required. The previous [sealed comparison](forecasting.md) stays separate. These validation exercises cannot supply new test evidence.

If resources are refused, check external power, RAM, storage reserve and the CPU installation. The console accepts up to 64 runs. Archiving preserves that count. Interrupted work without a verified save requires a new draft. A missing worker is checked after 90 seconds without a heartbeat. If a hold cannot be attributed safely, leave it in place and investigate. Keep originals and checkpoints intact.

Run `python -B tests/ui/verify_training.py` after building to exercise the real CPU process with disposable generated inputs, including reload, keyboard operation and narrow screens.
