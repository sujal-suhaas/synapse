# CPU inference on real Mirage movement

2027-01-01 · Phase 15 preparation · [Decision](../decisions/ADR-024-inference.md) · [Method](../research/inference.md)

## Question and controls

Can a fixed linear predictor run faster after combining normalization with its coefficients, while reproducing the [earlier clock study](transfer.md)? Use one previously inspected HLTV validation recording and the frozen Phase 13 self-only and teammate models. Rebuild both 8 Hz and 4 Hz inputs. Check the same approved parent, NumPy version, replay checksum, ordered anchor digest, support and reference errors. Keep the existing test partition closed.

The [worker](../../scripts/bench/inference.py) compares each coordinate to absolute tolerance 1e-9 world units. Require agreement with the stored mean endpoint errors to the same tolerance. The [timing loop](../../src/synapse/evaluation/inference/benchmark.py) takes identical contiguous float64 windows, alternating which path runs first. NumPy seed 1501 fixes the start indices. Time each call separately with the monotonic nanosecond timer. Each combination uses 40 warmups and 400 measured calls per path at batch size 1 or 256. Timings exclude parsing, window extraction, array conversion, one-time weight preparation, scoring and rendering.

The configuration in `configs/evaluation/inference.json` requires at least 1.10× median speedup and at most a 5% increase in p95 latency for every model, sampling rate and batch size. Speedup is reference time divided by optimized time. The local API checks median and inclusive p95 against the private raw timings. The browser displays the latest complete run. Timing variation between runs is expected. Repeat measurements on the same machine are not independent evidence about other systems.

## Observations and decision

Two private runs on the locked Windows CPU profile with NumPy 2.6.0 and one OpenBLAS thread reproduced the matched forecasts within tolerance. Both met the timing criteria across the eight combinations. Keep the candidate for further evaluation. The active predictor and source checkpoints remain unchanged. Numbers, per-call traces, preparation microseconds, sampled parent RSS and elapsed seconds stay local. Parent RSS excludes parser child memory. End-to-end gains, other hardware and deployment remain untested.

P15-M01-T001 stays blocked by P14-M02-T001. After team qualification and an authorized fresh evaluation, compare total wall time including feature construction before considering adoption. P15-M02-T001 and P15-M02-T002 are separate [release gates](../development/readiness.md).

## Local reproduction

Require the existing [Transfer evidence](../tutorials/transfer.md), approved originals, current private permissions, external power and an idle worker. The worker reserves 41 MB including staging and recovery with a 180-second deadline.

```powershell
$env:OPENBLAS_NUM_THREADS = "1"
.\.venv-cpu\Scripts\python.exe -I -B tests/inference/verify_inference.py
.\.venv-cpu\Scripts\python.exe -I -B scripts/bench/inference.py
.\.venv\Scripts\python.exe -B -m pytest -q tests/inference
python -B tests/ui/verify_transfer.py
```

The benchmark uses recorded inputs. Unit checks use small fixtures. Keep terminal output private. Open **Evidence → Transfer → CPU inference** in the rebuilt [console](../tutorials/command-center.md). Select batch size and median or 95th percentile. Each bar measures microseconds per batch. An incomplete folder is ignored. Restore the reviewed checkout and permissions if evidence is stale. Preserve original reports and run again in a new folder.
