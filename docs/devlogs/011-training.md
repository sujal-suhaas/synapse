# 011 · What does a pause receipt mean?

2026-12-31 · [Training guide](../tutorials/training.md) · [Decision](../decisions/ADR-015-training.md)

A command can arrive between the optimizer step and the checkpoint write. The coordinator records Pausing first. A worker must save the optimizer state before it can report Paused. The [browser exercise](../../tests/ui/verify_training.py) reloads the page at this point and resumes in another process. It also checks an explicit save, validation, archive and restore, a duplicate with a graceful stop, and the final unlabelled case.

The first browser pass could open Training by URL but could not find Inspector in the sidebar. The navigation group list omitted Learning. Adding that group exposed all five screens. The rerun used Chromium on Windows with generated motion, CPU FP32, seed 17, batch 32, four epochs, a 65,922-parameter feedforward network and activation sampling enabled. It verified keyboard selection and widths of 320, 390, 1,024 and 1,366 pixels.

The [API tests](../../tests/training/test_console.py) also exercise stale settings, a lost worker while pausing, low storage, digest failures, rollback, repeat submission and forecast response fields. Operators can inspect local validation outcomes privately. No private score, recording, model or test example is published.
