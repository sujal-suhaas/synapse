# CPU inference on real Mirage movement

2027-01-01 · Phase 15 · [Decision](../decisions/ADR-024-inference.md) · [Method](../research/inference.md)

## Question and controls

Can a fixed linear predictor run faster after combining normalization with its coefficients, while reproducing the [earlier clock study](transfer.md)? Use one previously inspected HLTV validation recording and the frozen Phase 13 self-only and teammate models. Rebuild both 8 Hz and 4 Hz inputs. Check the same approved parent, NumPy version, replay checksum, ordered anchor digest, support and reference errors. Keep the existing test partition closed.

The [worker](../../scripts/bench/inference.py) compares each coordinate to absolute tolerance 1e-9 world units. Require agreement with the stored mean endpoint errors to the same tolerance. The [timing loop](../../src/synapse/evaluation/inference/benchmark.py) takes identical contiguous float64 windows, alternating which path runs first. NumPy seed 1501 fixes the start indices. Time each call separately with the monotonic nanosecond timer. Each combination uses 40 warmups and 400 measured calls per path at batch size 1 or 256. Timings exclude parsing, window extraction, array conversion, one-time weight preparation, scoring and rendering.

The configuration in `configs/evaluation/inference.json` requires at least 1.10× median speedup and at most a 5% increase in p95 latency for every model, sampling rate and batch size. Speedup is reference time divided by optimized time. The local API checks median and inclusive p95 against the private raw timings. The browser displays the latest complete run. Timing variation between runs is expected. Repeat measurements on the same machine are not independent evidence about other systems.

## Observations and decision

Two private runs on the locked Windows CPU profile with NumPy 2.6.0 and one OpenBLAS thread reproduced the matched forecasts within tolerance. Both met the timing criteria across the eight combinations. Keep the candidate for further evaluation. The active predictor and source checkpoints remain unchanged. Numbers, per-call traces, preparation microseconds, sampled parent RSS and elapsed seconds stay local. Parent RSS excludes parser child memory. End-to-end gains, other hardware and deployment remain untested.

After Phase 14 qualification the replication below tested the cost of feature construction. The original pilot remains a separate regression control. P15-M02-T001 and P15-M02-T002 are separate [release gates](../development/readiness.md).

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

## Five-match replication

**Decision for P15-M01-T001.** Retain the deployed arithmetic. The faster isolated call did not save enough time across the full offline forecasting path. No model, checkpoint or training data was replaced.

The [Phase 14 cohort](independent.md) is disjoint from the validation timing pilot. These five matches were already used for movement scoring. This study replicates timing on different inputs with no new accuracy or hardware claim. Rights cover private evaluation only. Verify all grants, model receipts, original hashes and ordered projections before running. Require the previous forecast digests for both rates and both models. Require absolute coordinate differences no greater than 1e-9 world units for every timed prediction.

[The replication](../../scripts/bench/replication.py) uses the earlier single-thread call protocol with seed 1501. The additional pipeline includes reading saved live rows from a warm filesystem, building both matched feature sets, preparing both predictors and computing four prediction arrays. DEM parsing, target scoring, instrumentation and rendering are outside these timings. Alternate the path that runs first. Discard a warmup pair. Keep six paired measurements per match per process, including setup. The inclusive p95 with six observations is sensitive to a single slow measurement. Apply the same 1.10× median speedup and 1.05 maximum p95 ratio gate independently to every call combination and each full pipeline. Require two complete processes to pass. Never pool away a miss.

On the locked Windows CPU host both processes reproduced all original coordinates within tolerance. Every call combination passed. Every full pipeline missed the median speedup target. The small improvement varied across recordings. Keep the candidate experimental. The private report includes nanosecond traces, drift, runtime and process RSS at boundaries. Short peaks can be missed. The worker requires external power, exclusive access, a 43 MB reservation and a 240 s deadline. The dashboard CPU tab continues to show the original call-only pilot.

From the authorized original workspace use the locked CPU profile. The five matches must already have a verified private [independent panel](../tutorials/transfer.md#independent-recordings). Each invocation writes a fresh directory in `checkpoints/replication`. Missing completion markers are incomplete.

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
rtk proxy .venv-cpu/Scripts/python.exe -I -B scripts/bench/replication.py
rtk proxy .venv-cpu/Scripts/python.exe -I -B scripts/bench/replication.py
```

Follow-up P15-R01 would profile feature extraction and memory movement before proposing a change. P15-R02 would repeat on another reviewed host. Neither is required for this negative finding.
