# SYNAPSE · Project ledger

**Read this first, then [AGENTS.md](AGENTS.md). S034 published and verified [source-only v1.0.0](https://github.com/sujal-suhaas/synapse/releases/tag/v1.0.0) from feat/phase-15-qualification at `8d8d701`. Phase 15 is complete. S033 verified live restart recovery after S032 completed Phase 14 on feat/qualification-13-14. Two revised level 12 panels passed and replayed. All five independent recordings appear in Transfer. S029 on feat/phase-15 measured CPU inference on the approved HLTV validation windows. Authorizations are version-specific. Phase 11 implemented on feat/phase-11. G2 is the Meridian league champion. Curriculum unchanged. The Phase 6 test split is spent. Phase 12 authorized on feat/phase-12. Separate source consent required. Read the source limits in E.** Check Git, files and test evidence whenever resuming. [Next session](#j-next-session-instructions) · [Plan](IMPLEMENTATION_PLAN.md) · [Specs](specs/README.md) · [Roadmap](ROADMAP.md)

## A. Project identity

S034 · Source milestone v1.0.0 on `feat/phase-15-qualification`. Original package locks preserved.

S033 · Local console recovery for the completed Phase 14 study.

S032 · P14-M02-T001 completed locally. The original simulator study and the real movement study have distinct endpoints and decisions.

S031 · Private [independent movement evaluation](docs/experiments/independent.md) on the same local branch. No publication authorized.

S030 · Local evaluation follow-up on the unreleased Phase 15 base. [Scope and evidence](docs/experiments/qualification.md).

SYNAPSE studies tactical FPS behavior through authorized offline demonstrations, supervised learning and later original simulations. The first question is whether 32 observations at 16 Hz can predict horizontal movement 0.5 seconds ahead on an unseen Mirage match better than simple controls. Make the comparison inspectable and reproducible on a laptop.

**2027-01-01 · v1.0.0 source release · [Phase 15](https://github.com/sujal-suhaas/synapse/tree/feat/phase-15) follows [Phase 14](https://github.com/sujal-suhaas/synapse/tree/feat/phase-14) follows [Phase 13](https://github.com/sujal-suhaas/synapse/tree/feat/phase-13) follows [Phase 12](https://github.com/sujal-suhaas/synapse/tree/feat/phase-12) follows [Phase 11](https://github.com/sujal-suhaas/synapse/tree/feat/phase-11) follows [Phase 10](https://github.com/sujal-suhaas/synapse/tree/feat/phase-10) follows [Phase 9](https://github.com/sujal-suhaas/synapse/tree/feat/phase-9) follows [Phase 8](https://github.com/sujal-suhaas/synapse/tree/feat/phase-8) follows [Phase 7](https://github.com/sujal-suhaas/synapse/tree/feat/phase-7) follows [Phase 6](https://github.com/sujal-suhaas/synapse/tree/feat/phase-6) follows [Phase 5](https://github.com/sujal-suhaas/synapse/tree/feat/phase-5), [Phase 4](https://github.com/sujal-suhaas/synapse/tree/feat/phase-4), [Phase 3](https://github.com/sujal-suhaas/synapse/tree/feat/phase-3) and [Phase 2](https://github.com/sujal-suhaas/synapse/tree/feat/phase-2).** [GitHub](https://github.com/sujal-suhaas/synapse) is public with licensing undecided. The foundation remains on `main`. The [Phase 1 branch](https://github.com/sujal-suhaas/synapse/tree/feat/phase-1) is preserved.

## B. Environment information

S034 · Windows AMD64, CPython 3.12.16, uv 0.14.0, Node 26.13.1, npm 11.20.0, Chromium 158, CPU-only qualification. [Rehearsal](docs/development/readiness.md).

S033 · Verified on Windows with the paired local console and Chromium 158.0.8127.18. No new dependencies.

S032 · Windows CPU, existing isolated environments, Node 26.13.1 and Chromium 158.0.8127.18. The updated client is built. An existing interactive service requires a restart to load new API routes.

S031 · Windows CPU with isolated Awpy and demoparser2 environments, two parser threads and one BLAS thread. External power required. Local private report includes wall times and process-tree samples.

| Source | Current knowledge |
| --- | --- |
| Qualification | Windows CPU workers require external power. Metadata check works without loading replay tracks. |
| Inference check | Windows CPU profile, NumPy 2.6.0, one OpenBLAS thread, float64 arrays. Private worker with a 41 MB reservation. No new dependencies. |
| Transfer check | Same locked Windows CPU and parser environments as Phase 13. Single OpenBLAS thread. No GPU, video or new installs. |
| Recorded team study | Windows CPU profile, NumPy 2.6.0, one OpenBLAS thread, private 8 Hz replay extraction in the parser environment. No video acquisition or new dependencies. |
| Owner report | Windows 11, AMD Ryzen 5 7000 series, RTX 3050 Laptop with 6 GB dedicated VRAM, 24 GB RAM, roughly 300 GB free with a possible extra 60–150 GB. Steam and CS2 reported installed. |
| Verified for documentation | Windows PowerShell session, Git 2.55.0.windows.5, Python 3.12.10 and Node.js 26.13.1 used for the foundation checks. |
| [P1 inventory](docs/benchmarks/host-inventory.md) | Windows 11 x64 26300.10253, Ryzen 5 7235HS (4 cores, 8 logical), 24 GiB installed RAM, RTX 3050 Laptop 6 GiB, 356.740 GB free on project volume. NVIDIA 617.42 reports CUDA 13.4, nvcc 13.4.92. Existing PyTorch metadata 2.15.0+cpu, no framework execution during inventory. |
| Project runtime | [Locked development profile](docs/tutorials/local-setup.md) uses CPython 3.12.16 x64, SQLite 3.55.0, uv 0.14.0, Ruff 0.17.8, mypy 2.5.0 and pytest 9.2.0. The locked frontend uses Node.js 26.13.1, npm 11.20.0, React 19.3.1, TypeScript 7.1.2 and Vite 8.4.6. Chromium 158.0.8127.18 was exercised with local Playwright 1.65.1. |
| Team study | One CPU simulation under the existing development lock. [Costs and measurements](docs/experiments/crosswind.md). No GPU training or dependency changes. |
| Visual study | Existing CPU and CUDA profiles. Local FFmpeg 9.0.2 and FFprobe exercised on generated video. No new package required by the console. |
| [Qualified profiles](docs/benchmarks/qualification.md) | Separate CPU and CUDA 13.4 PyTorch 2.16.0 wheels, compute capability 8.6, 6,441,926,656 bytes visible to CUDA. Combined managed dependencies 4,116,731,095 bytes at qualification. |
| [Measured workload](docs/benchmarks/phase-1.md) | Seed 17, 32 steps, 16 channels, batch 32, FP32. One GPU trial averaged 7,993.6 sequences/s over 600.025 timed seconds. Peak GPU temperature 72 °C. CPU temperature unavailable. |
| [Console measurements](docs/benchmarks/phase-2.md) | 50 verified quick jobs, 900 keyboard changes and 300 snapshot reads. Slowest keyboard p95 of 38.7 ms on the two headless viewports. Across 737 samples, peak GPU temperature was 64 °C with no vendor warning. |
| [Local intake](docs/devlogs/005-demo-intake.md) | The same development and browser profiles exercised a schema 3 catalog, one shared CPU worker and five layout widths. No new dependency, tensor execution or change to power controls. Real measurements stay private. |
| [Generated reader trial](docs/research/parser-audit.md) | Separate Awpy 3.7.0 and demoparser2 0.42.2 environments. Managed dependencies 4,940,462,828 bytes after installation. No change to system Python or drivers. |
| [Phase 5 engineering](docs/devlogs/007-match-partitions.md) | Same CPU development profile. No new dependency, real transfer, GPU workload or published dataset. |
| [Local package trial](docs/devlogs/008-local-replays.md) | Existing Windows x64 UnRAR 7.23, signature verified. No installation, network retrieval or live game writes. |
| [Private pilot](docs/experiments/mirage-pilot.md) | Same Windows development and parser profiles, CPU only. Seed 17. Measurements and resource samples stay private. |

Phase 7 used the existing locked Windows development and CPU profiles, Chromium and the local Node toolchain. No installation, driver or power setting changes.

Phase 8 used the same Windows CPU, development, browser and locked Parquet reader profiles. Two CPU threads and FP32. No new dependencies, external acquisition or GPU workload.

Phase 9 used the Windows development and CPU profiles on external power. Installed Gymnasium 1.4.0, cloudpickle 3.1.2 and Farama Notifications 0.0.4 into a separate ignored checker directory after a 50 MB dependency reservation. The core environment uses only the standard library. No GPU work or new recordings from outside the project.

Phase 10 used one CPU thread in the existing deterministic FP32 environment. No new packages or GPU work. The [study](docs/experiments/relay-policy.md) used separate 50 MB and 7 MB reservations.

Phase 11 used the development environment, CPU only, on external power. No new dependencies. [Measurements](docs/experiments/meridian.md#measured-results) include timing and memory. Simulation holds released.

## C. Current development status

S034 final · The authorized [release](https://github.com/sujal-suhaas/synapse/releases/tag/v1.0.0) targets [8d8d701](https://github.com/sujal-suhaas/synapse/commit/8d8d701c706f7ea856adea3cbfc65f6bbc9ae7d9). Both published source archives match every file. This subsequent record closes the publication task without changing the release tree or main. No pending release gate for this version.

S034 · P15-M01-T001 and P15-M02-T001 passed their acceptance checks. P15-M02-T002 is authorized for the verified source only. Confirm remote branch, automation, tag and both downloaded source archives before closing.

S034 checkpoint · `feat: replicate Mirage inference costs and verify real CPU recovery`. Both independent CPU processes passed all call comparisons and missed the pipeline target for every match. Two new private CPU processes using only the original training partition matched the full optimizer and model state exactly after restart. Lock drift refusal and recovery passed, as did training and Transfer browser tests. Clean checkout rehearsal follows.

S034 owner decision · After verification, push only `feat/phase-15-qualification` to public `sujal-suhaas/synapse` and publish a source-only `v1.0.0` GitHub release from that branch. No license, default branch change, data, binary attachment or model publication. The source version is distinct from the development package versions whose lockfiles are pinned in historical evidence.

S034 protocol · Use the five previously scored matches as an independent replication of the timing pilot only. No new holdout accuracy claim. Retain both old linear models, both rates, both batch sizes and original call thresholds in every match. Measure six alternating paired full runs per match from saved rows through features, coefficient setup and four forecast arrays. Two separate processes must each achieve 1.10× median speedup and p95 ratio at most 1.05 per match, plus all original call gates and 1e-9 coordinate parity. Keep the original predictors if any gate fails. Verify old pilot evidence and keep the retired test closed.

S034 · 2027-01-01 · Codex solo on `feat/phase-15-qualification` from clean `89a51ab`. Owner requests real-data Phase 15 completion. Scope covers P15-M01-T001 and P15-M02-T001, CPU inference evaluation, release rehearsal, tests, docs and ledger. P15-M02-T002 requires explicit distribution approval. First checkpoint verifies the two independent lineages and host. Freeze protocol before timing. No training on the evaluation cohort. Keep main and earlier branches unchanged.

S033 · Complete. The idle worker finished the pending checks after a real restart. The connected console displayed the independent matches, both simulator results, sampling comparison and CPU timings.

S033 · 2027-01-01 · Codex solo · P14-M02-T001 recovery follow-up on `feat/qualification-13-14` from `2c1b6c4`. Owner reported Transfer verification failure and outdated level 12 text. The live build includes the current routes. Startup left seven authorized copies pending, so both recorded reports fail the origin check. Scope covers acquisition audit, supervisor, recovery tests and documentation. Restore verified access through the ordinary digest and rights checks, then verify restart and browser refresh.

S032 final · Both fresh scripted layout panels passed and repeated. The Transfer page verifies five local recordings, original pilot, CPU timings and a separate simulator comparison. No new training, download, promotion, publication or change to main.

S032 second freeze · On development seeds 2200–2219, prioritizing the visible contact nearest the objective from tick zero won 34/40 in each of two shifted groups and the familiar group. Delay until tick 14 or 22 was weaker. Use this correction for the 5v5 candidate only. Repeat unchanged retention then test 949000 and 950000 once with additional independent longitudinal displacement of the second barrier. Keep all gates and sizes. Do not use earlier families to qualify.

S032 first attempt · `fix: distribute squad lateral corrections across the approach`. On Windows CPU, `.venv/Scripts/python.exe -B -m pytest tests/team tests/transfer/test_layout_probe.py -q --tb=short` passed 30 tests. `.venv/Scripts/python.exe -I -B scripts/bench/squad.py` passed levels 10 and 11. `.venv/Scripts/python.exe -I -B scripts/bench/layouts.py` failed the first panel (42 to 34 wins), passed the second (41 to 40). `--repeat` agreed. Retire both. Ten capture losses on the first panel prompted a goal-priority development comparison.

S032 freeze · Original probe repeated with 46/50 and 39/50. Retain archived revision `3334e11`. For the revised distance rule, use a lookahead of 40% of forward distance on initial lateral errors over 0.22. Repeat level 10 and 11 schedules unchanged. If eligible, run once on 947000 and 948000 (25 mirrored pairs each), with independent wall depths and longitudinal goal displacement in addition to the previous shifts. Same opponents, 30 wins required and at most five lost wins per panel. No pooling.

S032 · 2027-01-01 · Codex solo · P14-M02-T001 on `feat/qualification-13-14` from `3334e11`. Owner requests simulator correction and dashboard coverage for all five recorded matches. Scope covers scripted controller, squad and layout evaluators, local workers, API, Transfer view, tests and documentation. On the second retired panel seat side 0 fell from 24 to 18 wins while side 1 held at 21. Next inspect local movement on development seeds, verify retention and reserve fresh layouts. Preserve all prior attempts. No push.

S031 final checkpoint · The real-data portion of P14-M02-T001 is complete. All five matches contributed. Repeat scoring agreed twice. The qualification audit reports no fresh hashes. No change to level 12.

S031 · 2027-01-01 · Codex solo on `feat/qualification-13-14` from `1145695`. P14-M02-T001 and intake follow-up. Five permitted archives downloaded and verified. The owner requested a higher intake limit and all five new matches for evaluation. Raise the single DEM limit to 1.5 GiB. Keep all other bounds. Work covers acquisition, evaluation, bench and dataset workers, tests and docs. First checkpoint verifies archive hashes and selects only the five Mirage members. Freeze all five as evaluation only before projection. No training or push.

S030 final checkpoint · `24fa251` preserves the first attempt. The follow-up passes P13-M02-T001 for scripted evaluation and records a failed second transfer panel. Next work requires the cleared downloads and an independent recorded protocol. Preserve all retired cases.

S030 · 2027-01-01 · Codex, sole owner of `feat/qualification-13-14` from `4cd56bd`. Owner requested real-data work on P13-M02-T001 and P14-M02-T001. Scope includes private cohort checks, evaluation, tests and related documentation. First checkpoint verifies the retained candidate and independence of available recordings. Preserve previous receipts and keep the test projection closed. No publication requested for this follow-up.

S030 scope update · Owner authorized separate simulator trials. Include an isolated scripted candidate under agents, guarded qualification worker and prior retention checks. No larger trial before passing both smaller panels and capacity checks. The existing grants cover the five prior matches. Additional source review remains required.

S030 checkpoint · Owner confirmed browser download, private extraction, parsing and evaluation for five specified new matches without expiry. Private scope and URL list remain outside Git. Worker implementation and tests cover agents, evaluation, scripts/bench, tests/team and tests/acquisition. The guarded runs resumed after restoring power.

S030 transfer · Both larger replications and historical panels passed for the scripted adapter. Preserve the short-screen failures. Freeze a paired offline level 12 comparison using 945000 and 946000 with 25 seed pairs each against the same locked opponents, original arena versus shifted objective and asymmetric cover. Retire both on first opening. Require 30 wins and no more than five lost wins per panel. Verify by reverse order rerun. Scope adds scripts/bench, evaluation and tests/transfer. Fresh recorded panel pending.

S030 replication · Distance revision had 22/50 for one seat on 943000, failing the short screen. This stays a failure. With high variability and paired observations, freeze the identical controller for one larger independent replication at 944000 and 944100, 100 pairs per panel. No pooling, no further seed changes and no change to the 55% and 45% criteria. Keep historical schedule and limits. Report all attempts.

S030 second revision · The staggered central lanes passed only one fixed panel. Preserve the 940000 and 940100 outcomes. Freeze a distance-based one-tick adjustment for all three roles at 6.25, 6 and 5.8 forward units from center to flank. Recheck on 943000 and 943100 with the same criteria. Historical schedules remain unopened.

S030 retry · From `24fa251` freeze the 5v5-only lane adapter and three historical scripted iterations. Keep the same retained individual and pair functions, role zones, eligibility and admission rules. Use 940000 and 940100 for fixed panels. If both pass, compare to the prior shared, straight and tracked-lane scripts on two fresh side-swapped panels with 25 seeds per opponent starting at 941000 and 942000, opponent offsets 0, 100 and 200. Score wins plus half draws. Require at least 55% overall and 40% against each. This is a scripted benchmark only. No league promotion.

S030 advancement · External power returned. Validation and Rally through level 9 completed with replay parity. Expand the same owner and branch to an isolated simulation module, capacity and level 10 evaluator, tests and docs. Freeze the controls before scoring. All starts count. Assign center to capture within 1.15 units, adjacent lanes to approach within 2 and flanks to screen within 3 during ticks 1–56. Report each seat separately. Opposing lanes alternate press and guard from press. Capacity warm-up 938000 and timed 938001–938003 require one environment within 62.5 ms per tick under the worker guards. Then two side-swapped panels starting 939000 and 939100. No credit for different historical action contracts.

S029 checkpoint · `feat: benchmark equivalent CPU predictions on verified HLTV windows`. The CPU pilot and public source review passed. Independent replication, complete release rehearsal and release remain blocked in E.

S029 · 2027-01-01 · Codex, sole owner and integrator on `feat/phase-15` from clean `212fe49`. Owner requested Phase 15 on real data and publication of this branch alone. P15-M01-T001 and P15-M02-T001 preparatory work covers evaluation, configs, bench, API, console, public tree checks, tests and docs. First checkpoint compares equivalent CPU inference paths against the verified Phase 14 sample. Keep P14-M02-T001 and dependent qualification gates blocked. No release or tag.

S028 checkpoint · `feat: compare frozen Mirage forecasts across recorded sampling rates`. Real validation replay verified twice. P14-M01-T001 completed. P14-M02-T001 blocked. No test or new layout access.

S028 · 2027-01-01 · Codex, sole owner and integrator of `feat/phase-14` from clean `d3a539e`. Owner authorized real data and this branch only. P14-M01-T001 in progress. Scope covers evaluation/transfer, configs/evaluation, bench, API, console, tests and documentation. Verify offline mappings, then run frozen rate sensitivity on an approved validation match. P14-M02-T001 is blocked by P13-M02-T001. Keep the prior test closed.

S027 checkpoint · `feat: fit and replay private HLTV team movement on Mirage`. The recorded fit and local replay passed. Keep these movement regressions separate from policy promotion. Source and output evidence is private.

S027 · 2027-01-01 · Codex, sole owner on `feat/phase-13` from `a3772fe`. Owner requested P13-M01-T001/T002 redone with actual HLTV demos. Inspect the authorized pilot projections, freeze an offline teammate comparison, fit on training matches and verify on validation. Scope covers agents/team, scripts/bench, API, Teams view, tests, docs and contracts. Next checkpoint is a private real-data fit with verified inputs. Preserve the prior simulation separately. P13-M02-T001 remains blocked.

S026 verification follow-up · 2027-01-01 · Codex on `feat/phase-13` from `7d9a694`. All three GitHub workflows passed on the implementation commit. The local console recovery check passed after the host recovered. Only P13-M02-T001 remains blocked in this phase.

S026 checkpoint · `5707e47` and `feat: replay paired 2v2 teams and explain blocked progression`. P13-M01-T001/T002 implemented for fixed controllers. P13-M02-T001 BLOCKED. First 2v2 panel below threshold and no comparable retention. Work remained local until reviewed for the authorized Phase 13 branch. The unpushed Phase 12 closeout at `4e589e1` is its parent history.

S026 · 2026-12-31 · Codex, sole owner and integrator on `feat/phase-13` from `4e589e1`. Owner requested Phase 13 and publication of this branch alone. One clean worktree, no interrupted runs, 37 prerequisite tests passed. P13-M01-T001 starts with a simultaneous original 2v2 relay in `src/synapse/simulation/team/`, decentralized controls in `src/synapse/agents/team/` and `tests/team/`. P13-M01-T002 compares fixed controllers on paired CPU trials. P13-M02-T001 reports the scaling gate in the local API, arena, tests and docs. Next checkpoint is a frozen protocol and isolation tests before measuring panels. No outside footage, game control, new fitting, subagents or merge.

S025 · 2026-12-31 · Codex, sole owner of P12-M02-T001/T002 on `feat/phase-12` from `1221c56`. Owner requested local fitting on the manual recording. Private run ledger opened before preparation. Scope includes the existing replay worker, plan, ledger, walkthrough and status documents. Private run verified. Original preserved and local files excluded from Git. No other pending edits, branch changes or subagents.

S024 checkpoint · `18873d3` and `feat: add private practice controls and report the corrected vision study`. Two P12 consent and alignment tasks verified for the scoped source. Both perception tasks in TESTING while manual replay compatibility is unresolved. No gameplay frames processed.

S024 follow-up · The owner approved one isolated practice session, completed and cleared locally, then requested rendered training gameplay. Additional P12-M02-T001 work in `scripts/bench/replay_clip.py` and `tests/vision/` covers a separate private offline training smoke test. Game control stays excluded. Await an owner-recorded permitted training clip. Check the registered training partition, scope, constrained decoding and synthetic run before any private fit.

S024 · 2026-12-31 · Codex, sole owner and integrator of `feat/phase-12` from `27f7b39`. Single clean worktree, zero holds, no interrupted changes, 23 resource and operations tests plus 15 subtests passed. Owner authorized Phase 12 and publishing only this branch. P12-M01-T001 starts with consent, private source preview, stop and exclusion tests before a session. P12-M01-T002 covers alignment. P12-M02-T001/T002 cover bounded generated perception and fusion experiments. Scope includes vision, fusion, datasets UI, local API, configs, tests and docs. No subagents, desktop capture, private demo rendering or personal mixture.

S023 · Codex, sole owner on `feat/phase-11` from `51974af` · P11-M02-T001 navigation follow-up. The owner reported missing Self-play. Clean worktree and live server with Phase 11 assets. Update `frontend/src/Shell.tsx`, the console browser check and walkthrough. Verify the link is inside the visible menu before clicking at short desktop and phone heights.

S022 · Codex · `feat/phase-11` · Three [self-play tasks](IMPLEMENTATION_PLAN.md#p11--self-play) implemented. Trial `5e0753d` and console checkpoint `feat: replay verified self-play duels and explain league decisions`. No other branch or release authorized.

S022 · 2026-12-31 · Codex, sole owner and integrator on `feat/phase-11` from `aa5706a`. Owner authorized Phase 11 and publication on this branch only. Single clean worktree and 20 prerequisite tests passed. No interrupted local edits. P11-M01-T001 begins with frozen populations, deterministic original duels and restart tests. P11-M01-T002 covers paired league evaluation. P11-M02-T001 covers retention, atomic decisions, replay, API, frontend, tests and docs. Next checkpoint is the verified private simulator generation. No subagents, private demo reuse, release or merge.

S021 · Codex · `feat/phase-10` · Four tasks implemented. Study revision `b587e70` and console checkpoint `feat: evaluate eight progression gates and inspect local policy results`. Advancement blocked at the first gate. No model promotion.

S021 · 2026-12-31 · Codex, sole owner and integrator of `feat/phase-10` from `df21325`. Clean single worktree, 19 simulator and API prerequisites passed. Owner requested Phase 10 and publication on this branch only. P10-M01-T001 starts with configs, reward ledger and abuse tests. Checkpoint before any policy run. P10-M01-T002 and P10-M02-T001/T002 cover bounded simulator-only CPU experiments, recovery, comparison, curriculum, console, tests and docs. No subagents, private demo reuse, game, merge or release.

S020 · Codex, `feat/phase-9` · All [Phase 9 tasks](IMPLEMENTATION_PLAN.md#p9--original-simulation) implemented. Physics checkpoint `fb13bf9` and console checkpoint `feat: inspect relay episodes and verify saved traces in the console`. Eight headless workers sustained the [measured workload](docs/benchmarks/relay.md). No outstanding hold. The next milestone requires Phase 10 authorization.

S020 · P9-M01-T001/T002 · `feat: build deterministic relay courses and checked partial observations`. Both courses passed Gymnasium's checker with the optional local wheels and 15 simulation tests passed. The short 1/2/4/8 worker sweep selected eight on this host. P9-M02-T001 continues with a fresh sweep, 600-second selected-count stability check, paired API and frontend verification. Keep raw traces and preview images local.

S020 · 2026-12-31 · Codex, sole owner and integrator on `feat/phase-9` from `1760f9e`. Owner authorized Phase 9 and publication on this branch alone. One clean worktree, no active jobs, imports or holds, 26 prerequisite checks passed. P9-M01-T001 starts with original fixed-step geometry and trace replay in simulation, configs and tests. P9-M01-T002 adds masked observations and a checked environment. P9-M02-T001 covers measured worker counts, API, console lab, tracker and docs. Preserve all earlier branches, checkpoints and private data. No training, game integration or Phase 10.

S019 · Codex · `feat/phase-8` · [All three tasks](IMPLEMENTATION_PLAN.md#p8--advanced-imitation) implemented. Protocol commit `ac22e73` and review checkpoint `feat: review paired speed and movement errors in Experiments`. The private weights, measurements and decision remain local. Next gate is owner authorization for Phase 9.

S019 · P8-M01-T001 passed the [native audit](docs/research/speed-labels.md). Four development groups checked, no expansion. Five generated tests in `tests/ml/verify_behavior.py` passed. Checkpoint `feat: audit speed labels and freeze the matched behavior study` freezes the [experiment](docs/experiments/behavior.md) for P8-M01-T002 and P8-M02-T001. Next run the locked CPU comparison, verify costs and paired outcomes, then expose the local review.

S019 · 2026-12-31 · Codex, sole owner and integrator on `feat/phase-8` from `8ab3461`. Owner approved Phase 8 and publishing this branch only. Clean single worktree, no active training or holds, 11 prerequisite tests passed. P8-M01-T001 first audits a motion outcome, permissions, splits and capacity in datasets, configs, scripts and research. If accepted, P8-M01-T002 compares independent and shared heads and P8-M02-T001 tests one challenger in models, imitation, tests and experiment docs. Update plan, ledger, specs, dashboard and guides together. No new acquisition or use of spent test labels.

S018 tracker follow-up · Codex, sole owner on `feat/phase-7` · P7-M01-T002. The final ledger introduced K07 after the earlier suite. Reproduced the incomplete tracker flag on `71ec678`. Update the approved IDs, API, dashboard and generated schema together. Recheck with the final ledger in place.

S018 follow-up · Codex on `feat/phase-7` · P7-M01-T001 · `2857867` passed local Windows checks. Linux type checks rejected the platform-specific launch flag. Scope is the API launcher and ledger. Both target checks and the command tests now pass locally. See K.

S018 closed · Four [Phase 7 tasks](IMPLEMENTATION_PLAN.md#p7--training-command-center) verified locally. Checkpoint `feat: operate private CPU training and reveal versioned forecasts`. Training and selection are local only. See K for evidence and J for the authorization boundary.

S018 · 2026-12-31 · Codex, sole owner and integrator · `feat/phase-7` from clean `8fc3e8c`. One worktree, no holds or active imports or jobs, six prerequisite cases passed. Owner approved Phase 7 and pushing this branch only. P7-M01-T001 starts with an isolated CPU trainer and durable commands, then P7-M01-T002 and P7-M02-T001/T002 cover version management, network metadata and blind review. Scope includes API, training, client, tests, docs and tracker. Keep Phase 6 weights immutable and its spent test split out of every new experiment.

S017 resumed · 2026-12-31 · Codex · `feat/phase-6` from clean `5a5ca8d`. All six trials finished and released the worker. The hosted environment workflow failed before dispatch because the pip option ended in a colon on a plain YAML line. Use a block scalar for that command. Both hosted CPU jobs passed at `ad2d99e`. The comparison is finished. Preserve the test marker and private checkpoints. No approval for Phase 7.

S017 · Codex, sole owner and integrator · `feat/phase-6` from clean `f81edf5`. One worktree, no active jobs, imports or holds. Owner approved private fitting, checkpoints and evaluation for the existing five groups without expiry. Publish only reviewed code, tests and documentation on this branch. P6-M01-T001 first freezes the protocol and compares three controls. Then P6-M01-T002/T003 and P6-M02-T001/T002 cover the models, recovery and conditional sealed evaluation. Scope includes `src/synapse/` evaluation, imitation, models and storage, scripts, configs, tests, UI and documentation. Preserve main, earlier branches and private history.

S016 · Codex, sole owner · `feat/phase-5` from clean `b3d3fef`. P5-M02-T001 follow-up for the pilot and Maps missing-route report. Confirmed a launcher older than the new API. Updated client, browser check and [recovery instructions](docs/troubleshooting/README.md). Checkpoint `fix: explain missing pilot routes after a console update`. The operator must restart the interactive launcher and pair again.

S015 · Codex, sole owner and integrator · `feat/phase-5` from `033469e`. Started clean with one worktree, no active jobs, imports or reservations. Verified local RAR intake, P4 reader and replay prerequisites and P5 dataset preparation. Changes cover scripts, parsing via isolated workers, dataset and feature code, API, client, tests and guides. Checkpoint `feat: verify the private Mirage pilot and expose training round review`. Next gate is owner approval for P6. Preserve main and prior branches.

S014 · Codex, sole owner · `feat/phase-5` from `ccedbb1`. P3-M01-T003 continues with an offline adaptation of the supplied replay copy workflow. Clean start, one worktree. Scope is a private local package CLI, isolated reader, tests and documentation. Checkpoint `feat: prepare local replay packages without replacing existing demos`. Local checks passed. Next verify a permitted real archive. No provider scraping, real archive processing or interaction with a running game.

S013 · Codex, sole owner and integrator · `feat/phase-5` from `a5958ac`. Owner approved Phase 5 and publication only on this branch. Clean start, one worktree, no active jobs, imports or holds. P5-M01-T001 delivered deterministic assignment in `src/synapse/datasets/splits/`, tests and console tracker updates. Checkpoint `feat: freeze reviewed match groups and gate direct demo transfers`.

S013 scope update · The owner requested real HLTV demos instead of generated gameplay. P3-M01-T003 adds the opt-in `scripts/download_hltv.py` and `src/synapse/acquisition/adapters/` with offline tests. The standard provider path is blocked. Next checkpoint is a permitted delivery channel and per-purpose review. No console network integration, training, merge or release.

### Phase 4 handoff

S012 · Codex, sole owner and integrator · `feat/phase-4` from `ab0e29f`. Owner authorized Phase 4 and publication to this branch only. Owner selected generated data and approved local reader installs. P4-M02-T001 and P4-M01-T001 touched `src/synapse/spatial/`, `frontend/src/maps/`, `src/synapse/parsing/`, API, tests and guides. Checkpoint `feat: calibrate generated tracks and qualify isolated parser probes`. Grid complete, reader selection pending independent evidence. No other worktree, unstaged edits, active diagnostics, imports, reservations or approved analysis grants at start. Preserve earlier branches and all private evidence.

### Prior handoff

S011 · Codex, sole owner and integrator · `feat/phase-3` from `8550b56`. The owner authorized Phase 3, online acquisition for private intake and publication to this branch only. Preserve `main` at `e8e8713` and both prior feature branches. P3-M02-T001 closes at `feat: review and track private demo imports in the console`. Find that subject with `git log -1 --fixed-strings --grep="review and track private demo imports"`. No prior edits, interrupted jobs, reservations or other worktrees at start. No active import or outstanding hold after the private restart check. Next decision is owner review before Phase 4.

The shared Phase 0 checkpoint is the root commit titled **docs: establish the SYNAPSE Phase 0 research foundation**. Resolve its exact ID with `git rev-list --max-parents=0 HEAD`. The brief has SHA-256 `b2d8d2bf0beb64a8ced2bcdd51a2a7a57e734685a57ccb521ddce9b9997fabb8`.

## D. Completed work

S033 · Added [startup recovery](docs/tutorials/transfer.md#restart-recovery) and automatic retry for pending Transfer evidence.

S031 · Intake now accepts individual DEMs up to 1.5 GiB and can select one reviewed RAR member. Verified all five packages and imported only Mirage. Two readers agreed on retained intervals and first-round samples. See [the evaluation record](docs/experiments/independent.md).

S030 · Verified existing match membership and recomputed the archived panel decisions. Added a complete-clock formation scorer and the Rally evaluator. After power returned both completed. The scripted candidate reached level 9. Initial 5v5 results failed participation. The later replication passed with a lane adapter. Both historical panels passed. Both transfer families were retired with one failure.

All eight Phase 0 tasks closed together on 2026-12-29 in S003 under the root commit above. Session IDs identify the contributors to each deliverable. Results apply only to Phase 0 artifacts.

| Task | Sessions | Files and verification | Remaining limit |
| --- | --- | --- | --- |
| P0-M01-T001 | S001, S003 | [Brief](MASTER_PROMPT.md), ledger and [procedure](AGENTS.md). Attachment digest matched and A–K validated. | Verify against history when resuming. |
| P0-M01-T002 | S001, S002 | [Research](docs/research/README.md). Reviewed primary sources, package metadata, permissions and budget arithmetic. | No binary installation or real-data validation. |
| P0-M02-T001 | S001, S002 | [36 specifications](specs/README.md) and [25 component contracts](docs/architecture/boundaries.md) checked against scope. | Proposed behavior. |
| P0-M02-T002 | S001, S002 | [Plan](IMPLEMENTATION_PLAN.md), [roadmap](ROADMAP.md), [diagrams](docs/diagrams/README.md). Verified 16 phases, 34 milestones, 63 tasks, 96 edges and 17 rendered diagrams across the repository. | Estimates are provisional. |
| P0-M02-T003 | S001, S002 | [15 workspaces](docs/architecture/command-center.md), [API](docs/api/contracts.md), [catalog](docs/architecture/data-model.md). Matched route dependencies and ten job states. Parsed seven synthetic JSON examples. | No server, UI or database executed. |
| P0-M02-T004 | S002 | [Eight decisions](docs/decisions/README.md), [risks](specs/33-risk-assessment.md), [pilot](docs/experiments/movement-protocol.md) and [report form](docs/experiments/TEMPLATE.md) reviewed. | No experiment run. |
| P0-M03-T001 | S002, S003 | [README](README.md), public policies, [journal](docs/devlogs/README.md), [.github workflow](.github/workflows/documentation.yml), forms and Git exclusions. YAML, actionlint and ignore checks passed locally. | No hosted execution or publication. |
| P0-M03-T002 | S002, S003 | [Checker](tools/check_docs.py), [synthetic tests](tools/test_check_docs.py), plan and ledger. Documentation audit and 18 tests passed. Verified staging, root commit and clean checkout. | Recheck external links, rendering and private resource requirements separately. |

### Phase 1

| Task | Evidence | Remaining limit |
| --- | --- | --- |
| P1-M01-T001 | [Inventory](docs/benchmarks/host-inventory.md) and 34 passing assertions. See [S005](docs/development/session-history/phase-0-and-1.md) for the commit. | Snapshot only. No framework qualification. |
| P1-M01-T002 | [Resource setup](docs/tutorials/local-setup.md) and [measured fit](docs/devlogs/001-inventory.md). Ten resource tests passed ten times. | One checkout, project volume only. Interrupted holds need explicit reconciliation. |
| P1-M02-T001 | [Development environment](docs/tutorials/local-setup.md#offline-verification-and-lock-maintenance) and [CLI](src/synapse/core/cli.py). Fresh offline install and deliberate drift recovery passed. | System Python and global packages untouched. Accelerator untested at this step. |
| P1-M02-T002 | [Numerical check](docs/benchmarks/qualification.md) passed with exact analytical and cross-wheel agreement. The absent, CPU-only and hidden GPU cases were refused. | Tiny FP32 control on one GPU. No model claim. |
| P1-M03-T001 | [Two sweeps per device and ten sustained GPU intervals](docs/benchmarks/phase-1.md). Both pressure simulations and trace checks passed. The final minute was 1.80% slower than the first. | Resident synthetic inputs on one laptop. No real OOM or training pipeline. |

### Phase 2

| Task | Evidence | Remaining limit |
| --- | --- | --- |
| P2-M01-T001 | [Windows process, transaction and recovery tests](docs/tutorials/job-recovery.md) passed. | One CPU slot and generated input. Restore rehearsal is isolated. |
| P2-M01-T002 | [Local operations API](docs/api/local-v1.md) and [generated protocol](docs/api/v1.json). Seven socket tests passed. | One trusted local owner. Research operations remain unavailable. |
| P2-M02-T001 | [Locked console](docs/tutorials/command-center.md), 9 frontend tests, keyboard, responsive navigation and browser worker checks. | The live resource and project feeds belong to P2-M02-T002. |
| P2-M02-T002 | [Live readings, storage and project](docs/api/local-v1.md#read-operating-data), [browser recovery](docs/devlogs/004-command-center.md) and [a full timing run](docs/benchmarks/phase-2.md). All six local feedback p95 values were below 100 ms. | One Windows laptop. CPU temperature unavailable. Headless Chromium and reduced viewport reflow. Storage inventory is read only. |

### Phase 3

| Task | Verified outcome | Boundary |
| --- | --- | --- |
| P3-M01-T001 | [Source decisions](docs/tutorials/source-review.md), upgrade from prior catalogs, mixed authorization, revocation and restore tests. | A local reviewer verifies the private grant. No permission follows from a digest. |
| P3-M01-T002 | [Inbox, ZIP and durable imports](docs/tutorials/demo-intake.md) with [real HTTP tests](tests/integration/test_intake.py). | Header candidates only. Interrupted members restart from byte zero. |
| P3-M02-T001 | [Browser flow](tests/ui/verify_intake.py), [private repeat and restart](docs/devlogs/005-demo-intake.md). Two receipts, one verified Mirage entry. | Intake only. No evidence of timing reliability, professional status or analysis permission. |
| P3-M01-T003 | [Local RAR5](docs/tutorials/local-replays.md) verified on approved input. | Direct transfer tested offline only. |

### Phase 4

| Task | Verified outcome | Boundary |
| --- | --- | --- |
| P4-M02-T001 | [Coordinate checks](tests/spatial/test_grid.py) and [Maps](docs/tutorials/calibration.md) with two generated paths, playback, filters and occupancy. | No real map calibration. |
| P4-M01-T001 | [Reader comparison](docs/experiments/mirage-pilot.md) | Two builds, one inspected round each. |
| P4-M01-T002 | [Live segments and quality counts](scripts/datasets/compile_rows.py) | Mirage profile only. |
| P4-M02-T002 | [Training replay](docs/tutorials/private-pilot.md) | Two continuous tracks, no floor inference. |

### Phase 5

| Task | Verified outcome | Boundary |
| --- | --- | --- |
| P5-M01-T001 | [Allocation, assignment and retirement](tests/datasets/test_splits.py) | Frozen before windowing. |
| P5-M01-T002 | [Self-motion](tests/features/test_motion.py) and [anchors](src/synapse/datasets/windows/index.py) | Exact 500 ms horizons only. |
| P5-M01-T003 | [Group publication and recovery](tests/datasets/test_pilot.py) | Local Windows profile. |
| P5-M02-T001 | [Pilot](docs/experiments/mirage-pilot.md) verified twice | Private 3/1/1, no model evaluation. |

### Phase 6

| Task | Verified outcome | Boundary |
| --- | --- | --- |
| P6-M01-T001 | [Controls](src/synapse/evaluation/controls.py) on identical validation keys | Separate training grant, no disclosure. |
| P6-M01-T002 | [Feedforward network](src/synapse/models/movement.py) | Three seeds and private paired metrics. |
| P6-M01-T003 | [GRU](src/synapse/imitation/trainer.py) | Three seeds with fresh window state. |
| P6-M02-T001 | [Checkpoint recovery](docs/tutorials/forecasting.md) | CPU and GPU plus fresh processes. No machine reboot. |
| P6-M02-T002 | [Frozen comparison](docs/experiments/movement-review.md) | One consumed test group. Results restricted to private review. |

### Phase 7

| Task | Verified outcome | Boundary |
| --- | --- | --- |
| P7-M01-T001 | [CPU controls](docs/tutorials/training.md) with fresh-process resume, validation and stop | Windows, external power, two architectures. |
| P7-M01-T002 | [Version checks](tests/training/test_console.py) and run comparisons | Reversible pointer, generated summary export only. |
| P7-M02-T001 | Hook counts and shapes, keyboard inspection and optional samples | No persistent hooks or per-layer gradients. |
| P7-M02-T002 | [Blind validation review](frontend/src/predictions/Explorer.tsx) and score after reveal | Same histories only, no new test evaluation. |

### Phase 8

| Task | Verified outcome | Boundary |
| --- | --- | --- |
| P8-M01-T001 | [Audit](docs/research/speed-labels.md) of both builds, sides, coverage and capacity | No new groups or tactical role labels. |
| P8-M01-T002 | Separate and shared movement and speed estimators | Masked supervision on fixed development windows. |
| P8-M02-T001 | [Matched specialist study](docs/experiments/behavior.md) with multiple seeds and private review | No promotion or test access. |

### Phase 9

| Task | Evidence | Limits |
| --- | --- | --- |
| P9-M01-T001 | [Disc sweep and replay tests](tests/simulation/test_relay.py) | Original 2D courses, same-platform deterministic replay. |
| P9-M01-T002 | [Environment adapter](src/synapse/simulation/env/gym_adapter.py) and Gymnasium check on both courses | One mobile runner, one fixed sentry. |
| P9-M02-T001 | [Operator lab](docs/tutorials/simulation.md) and [worker measurements](docs/benchmarks/relay.md) | CPU headless decisions, no learned model inference. |

### Phase 10

| Task | Evidence | Limits |
| --- | --- | --- |
| P10-M01-T001 | [Reward checks](tests/rewards/test_ledger.py) | No live teammates in a single-runner trial. |
| P10-M01-T002 | [Exact recovery](tests/rl/verify_ppo.py) | One CPU thread, four completed PPO updates. |
| P10-M02-T001 | [Treatment table](docs/experiments/relay-policy.md) | Short pilot, shared evaluation panel. |
| P10-M02-T002 | [Gates](tests/rl/test_progress.py) and [replay](scripts/bench/progression.py) | No level earned. |

### Phase 11

| Task | Evidence | Limits |
| --- | --- | --- |
| P11-M01-T001 | [Population and recovery checks](tests/selfplay/test_league.py) | Three generations, tabular CPU learning. |
| P11-M01-T002 | [Paired results](docs/experiments/meridian.md) | One original field, independent evaluation scripts. |
| P11-M02-T001 | [Replay](docs/tutorials/arena.md) and [decision checks](tests/integration/test_arena.py) | Explicit worker rollback. No changes to other studies. |

### Phase 12

| Task | Evidence | Limit |
| --- | --- | --- |
| P12-M01-T001 | [Controls](docs/tutorials/vision.md), [privacy](tests/privacy/test_practice.py) and [browser check](tests/ui/verify_vision.py) | Only the generated lane. Approved private review completed and withdrawn. |
| P12-M01-T002 | [Clock checks](tests/vision/test_clock.py) and [anchor results](docs/experiments/beacon.md) | Generated sessions only. |
| P12-M02-T001 | [Encoder results](docs/experiments/beacon.md) and [private reconstruction procedure](docs/tutorials/vision.md) | Separate training-only replay check passed. |
| P12-M02-T002 | [Matched probes](docs/experiments/beacon.md) and [input checks](tests/vision/verify_inputs.py) | Generated domain only. No common gameplay label or personal mixture. |

### Phase 13

| Task | Evidence | Limit |
| --- | --- | --- |
| P13-M01-T001 | [Actor isolation](tests/team/test_team.py) and [world](src/synapse/simulation/team/__init__.py) | One original relay. Only masked views and dated signals. |
| P13-M01-T002 | [Recorded study](docs/experiments/recorded-teams.md), [archived comparisons](docs/experiments/crosswind.md) and [replay](docs/tutorials/teams.md) | Private movement models and nine fixed lineups. No learned team policy. |
| P13-M02-T001 | [Local scripted qualification](docs/experiments/qualification.md) | Retained controls, 2v2, single-environment timing, 5v5 and three historical scripted iterations. |
| P14-M01-T001 | [Compatibility table](docs/research/transfer.md), [paired check](docs/experiments/transfer.md) and [console](docs/tutorials/transfer.md) | Previously used validation only. |
| P15-M02-T002 | [Source release](https://github.com/sujal-suhaas/synapse/releases/tag/v1.0.0) | Remote tag and contents verified. Rollback reference `89a51ab`. |
| P15-M02-T001 | [Integrated rehearsal](docs/development/readiness.md#integrated-windows-rehearsal) | Clean offline clone, browser flows, catalog recovery, real optimizer restart and source inventory. |
| P15-M01-T001 | [Five-match replication](docs/experiments/inference.md#five-match-replication) | Verified numerical retention and rejected adoption on total cost. |
| P14-M02-T001 | [Independent matches](docs/experiments/independent.md) and [unseen layouts](docs/experiments/qualification.md#objective-priority) | Separate real and scripted evaluations. All five recordings and both final simulator panels replayed. |
| P15 preparation | [CPU comparison](docs/experiments/inference.md) and [source review](docs/development/readiness.md) | Partial evidence only. See E for formal task gates. |

## E. Pending work

S034 · The owner approved the v1.0.0 source distribution only. Preserve main and no license. Older handoffs below describe earlier decisions.

S033 · Phase 15 scope unchanged. Older tabs require a reload after a client update.

S032 · Remaining items belong to Phase 15. Preserve the evaluation-only grants and all retired evidence.

S030 · Browser host and desktop pipe unavailable. The private list is permission-scoped, with no training or redistribution grant for new matches. No new archives. Review each source and duplicate family before opening evaluation rows. No spent test reuse.

S027 · No new source permissions assumed. The owner-approved five-match training scope covers this local run. Any new recording requires a separate review. P13-M02-T001 stays blocked.

The [Phase 3 plan](IMPLEMENTATION_PLAN.md#p3--demo-intake) covered private intake. Five developer examples were retrieved with notices and verified locally. One was registered. Keep all originals, packages, private reviews, measurements and source locations out of Git. The [fixture review](docs/research/demos-and-rights.md#developer-fixtures-for-intake) covers no gameplay analysis, training or disclosure. No game interaction, remote intake service, redistribution or merge is authorized.

All planned tasks through P15-M02-T002 have a completed record. Optional P15-R01 and P15-R02 are [future research](docs/experiments/inference.md#five-match-replication) outside this release.

## F. Important architectural decisions

S034 · [ADR-024](docs/decisions/ADR-024-inference.md) preserves the original predictor and uses a separate Git source identity.

S033 · [ADR-009](docs/decisions/ADR-009-local-intake.md#startup-verification) records bounded deferred checks.

S032 · [ADR-025](docs/decisions/ADR-025-qualification.md) records the visible objective rule. The two [read-only endpoints](docs/api/local-v1.md#independent-transfer-evidence) verify separate manifests.

S031 · [ADR-026](docs/decisions/ADR-026-independent.md) bounds the larger intake and retires the entire recorded cohort when the scoring manifest is created.

S030 · [ADR-025](docs/decisions/ADR-025-qualification.md) keeps formation error separate from controlled policy trials. No inherited retention.

Recorded 2026-12-29 and 2026-12-30. The [decision index](docs/decisions/README.md) links status, alternatives, consequences and reversal conditions.

| Decision | Reason and consequence |
| --- | --- |
| [ADR-001](docs/decisions/ADR-001-local-first-architecture.md) · Local coordinator | One spawned worker survives tab closure. A service-side guard holds dispatch and pauses at a saved boundary under pressure. |
| [ADR-002](docs/decisions/ADR-002-pytorch-framework.md) · FP32 diagnostics | Explicit CPU and GPU profiles passed the 15-value operation test. Use batch 32 only for this measured workload. |
| [ADR-003](docs/decisions/ADR-003-parquet-dataset-storage.md) · Parquet candidate | Store rows once instead of duplicating windows. Validate bounded scans across chunk edges. |
| [ADR-004](docs/decisions/ADR-004-gru-initial-model.md) · Small GRU candidate | Compare recurrence with formula, linear and feedforward controls before a larger model. |
| [ADR-005](docs/decisions/ADR-005-react-command-center.md) · Local browser client | A single loopback origin serves the locked client and API. Job events and ephemeral hardware sequences have separate cursors. Recheck the [latency budget](docs/benchmarks/console-protocol.md) when workloads change. |
| [ADR-006](docs/decisions/ADR-006-sqlite-metadata-storage.md) · SQLite catalog | One rollback transaction commits the slot and reservation. Verify small staged outputs separately. |
| [ADR-007](docs/decisions/ADR-007-permissions-and-observations.md) · Purpose and evidence separation | Bind exact review IDs to one selection and purpose. A restored copy needs re-review. Delay truth until forecasts are committed. |
| [ADR-008](docs/decisions/ADR-008-original-simulation.md) · Original world | A controlled simulator enables repeatable actions beyond fixed recordings. Measure domain gaps. No commercial game control. |
| [ADR-009](docs/decisions/ADR-009-local-intake.md) · Private inbox | Bind a short-lived handle and a single-use preview. Expose a verified object through a committed source link. Recheck each batch and origin against its exact review. |
| [ADR-010](docs/decisions/ADR-010-parser-probes.md) · Generated inputs | Keep spatial validation independent of native field and permission checks. |
| [ADR-011](docs/decisions/ADR-011-match-partitions.md) · Group first | Keep recordings together and preserve prior assignments. |
| [ADR-012](docs/decisions/ADR-012-local-replay-copy.md) · Offline replay copies | Publish verified bytes under content-derived names. |
| [ADR-013](docs/decisions/ADR-013-private-pilot.md) · Private pilot | Pin separate replay, observations, anchors, labels and a training preview. |

See [ADR-014](docs/decisions/ADR-014-movement.md) for validation selection and one-time scoring.

[ADR-015](docs/decisions/ADR-015-training.md) separates interactive validation, the immutable phase comparison and the diagnostic job queue.

[ADR-016](docs/decisions/ADR-016-behavior.md) separates measurable speed from inferred actions. The exploratory decision never changes the active model pointer.

[ADR-017](docs/decisions/ADR-017-relay.md) uses one physics stream and explicit observation masks. Replay files contain actions, bindings and digests. Only explicit spectator responses include the full sentry state.

[ADR-018](docs/decisions/ADR-018-approach.md) keeps forecast weights outside the simulator study and preselects C17 for evaluation.

[ADR-019](docs/decisions/ADR-019-meridian.md) uses a separate local league with immutable evidence and transactional champion history.

[ADR-020](docs/decisions/ADR-020-beacon.md) separates ephemeral practice, generated training and private replay reconstruction.

[ADR-024](docs/decisions/ADR-024-inference.md) freezes the paired CPU benchmark and keeps coefficient changes in memory only.

[ADR-023](docs/decisions/ADR-023-transfer.md) limits the current transfer diagnostic to matched windows and frozen predictors.

[ADR-022](docs/decisions/ADR-022-recorded-teams.md) distinguishes observer movement fitting from interaction and gates.

[ADR-021](docs/decisions/ADR-021-crosswind.md) keeps simultaneous execution, matched comparisons and earlier evidence separate.

## G. Machine learning state

S034 · The two-process CPU drill used the original authorized training partition only. The five later matches remain evaluation-only. No deployment or new held-out accuracy claim.

S033 · Verified existing evidence only. No fitting, checkpoint changes or new holdouts.

S032 · The scripted squad passed level 12. No change to learned weights or to the evidence for movement prediction. The five recordings are still spent.

S031 · Evaluation only. No training, promotion or additional test access. The paired advantage over velocity was inconclusive at 8 Hz. Team errors rose at 4 Hz on each recording.

S030 · Frozen models unchanged. No new training, independent recorded evaluation or promotion. The private complete-clock estimate covers only the existing validation replay. The scripted lane controller passed historical opponents. No trained team weights were created.

P15 · Verified numerical agreement on both clock projections and both general regressions. Two runs met the private timing criteria. No model update, new training or test replay. Keep the current predictor pending independent evaluation.

P14 · Evaluated the Phase 13 shared and teammate fits plus constant velocity at 8 Hz and 4 Hz. No tuning, fitting, promotion, visual pairing or independent transfer score. Exact support, estimates and resource observations are private.

P13 · [Recorded team study](docs/experiments/recorded-teams.md) completed privately. Separate side, shared and teammate ridge models fitted on training demos, plus exploratory 2v2 fits. Validation only. No test replay access, simulator inputs or video training in this study.

P13 archive · [Crosswind](docs/experiments/crosswind.md) ran 900 CPU trials and 900 reversed reconstructions. Shared earned 57 wins. Cover assignments reduced wins by 27 percentage points. No communication gain, new model fitting or promotion.

P12 · [Beacon](docs/experiments/beacon.md) selected the tiny 160 × 90 CNN. Four generated test sessions scored 128/128 versus 64/128 for time and yaw. Side changes coincide with retained frames. The separate private reconstruction fit used training data only. No retained model, deployment, personal mixture or cross-domain score.

P11 · G2 won 11, drew 88 and lost once versus G1. The 55% paired score cleared the gates. New destination-entry panels passed for both. No advancement on the Phase 10 curriculum. No neural weight transfer. Keep all generated checkpoints and match traces private.

P10 trained 11 simulator-only treatments on generated episodes. Each cloned or warm-started candidate captured 20/32, each scratch run 0/32. No additional gain from short PPO fine-tuning. C17 reached 36/50 on each first-level panel. All eight replayed exactly. Keep checkpoints and trial files local.

Phase 9 uses scripted navigation with route cards. No fitting, inference from private weights, source acquisition or test scoring. The existing networks predict motion in a different coordinate system and have no simulator action interface.

P8 completed 36 bounded CPU fits. The original validation match remained separate. Three supplementary folds each held out a training match and used only the other two. No new test evidence. Read the [comparison guide](docs/experiments/behavior.md#private-review) for the private decision.

Interactive feedforward and GRU runs used the reviewed train and validation groups, seed 17 and batch 32. Both final builds completed two epochs and verified their checkpoints. All 24 review cases matched histories, controls and label availability across versions. No test loader was called. An earlier three-epoch development run remains readable with its original binding. Keep those bytes intact.

One private [pilot](docs/experiments/mirage-pilot.md) is selected. The [registered comparison](docs/experiments/phase-6.md) uses the frozen transform, model states and local metrics in the private checkpoint journal. Earlier hardware and console diagnostics used generated inputs.

## H. Known issues and technical debt

S034 · Short p95 estimates are descriptive. Performance on other hardware, GPU recovery and a physical outage were not established. The private benchmark and recovery files are excluded from distribution.

S033 · Queued work and resource holds can outlast the client retry window. Use Retry after the worker is idle.

S032 · The paired intervals include losses exceeding the gate. Several revisions were tried. The final point estimates meet the preregistered thresholds for the script only. Older console processes lack both new endpoints.

S031 · Five matches provide limited precision. Formation measurements condition on survival. The Transfer console shows the pilot. Review the independent scores privately using [these instructions](docs/tutorials/transfer.md#independent-recordings).

S030 · Complete-clock selection conditions on survival. Public results may be visible during match discovery. Limit the future recorded study to movement. Capacity evidence covers one CPU environment. The historical scripts cannot establish learned self-play.

S029 · Warm predictions exclude I/O, preprocessing and setup cost. Parent RSS excludes parser child memory. A Git tree inspection cannot certify publication rights, scan prior history or establish generalization.

S028 · Full rounds in one reused match cannot quantify uncertainty across matches. No timestamp anchors validate the training clip against the replay. Original simulation outcomes lack a corresponding demo action target.

S027 · Reused validation, correlated windows, survival conditioning and observer visibility limit the team forecast. A recorded match cannot verify alternate team actions.

Crosswind's two-seat panels cannot estimate 5v5 cost. The separate squad runner measures scripted 5v5 and historical teams. Reproduce older full-tree manifests from the corresponding pinned checkout because the simulation package now includes a new module. The console's job lifecycle browser check needs a cool host with RAM headroom. The resource warning cleared before the successful S026 retry.

Manual playback succeeded with a compatible version. Keep the original, prepared clip and run receipt private. Estimating gameplay generalization requires an independently authorized held-out match and a new evaluation protocol.

Meridian used a single lineage and many simultaneous eliminations. Neither learned policy won by capture. Recheck on fresh seeds before wider claims. Reproduction requires the recorded interpreter and workload. No screen recording or new source rights granted.

The approach result is exploratory after a placement correction. Reusing this panel for tuning would invalidate a fresh comparison. No general course navigation or team readiness demonstrated. See the [level 7 capacity limit](specs/13-curriculum-learning.md#phase-10-implementation).

Relay replay requires matching simulator versions, courses and numerical platform. The sampled sight fan is an approximation. Worker rates exclude rendering, model inference and training. The single-episode lab stays bounded regardless of benchmark throughput.

The speed label can only be verified where a native predecessor and continuous endpoint exist. Coverage depends on survival and segment breaks. Related folds share training data. No fresh independent test cohort has been authorized.

| ID · severity · status | Reproduce or detect | Workaround and resolution |
| --- | --- | --- |
| K07 · bounded · local training | The first development run predates the final code binding. Replay is available but new validation requires matching code. The run list is capped at 64. | Use the current pair or duplicate the draft. Preserve prior artifacts. Archive never reclaims storage. |
| K01 · high · scope limited | Owner confirmed private training, checkpoints and evaluation without expiry for this cohort. Developer fixtures remain intake-only. | Recheck exact grants. No authority for disclosure or automated provider access. |
| K05 · high · limited to measured workloads | Ten minutes of fixed FP32 work passed with 4,663,914,496 or more GPU bytes free. The CPU console trial met its feedback budget after cooling. P3 established private single-file correctness. CPU temperature remains unavailable. | Private reader costs measured for this pilot only. Check scaled workloads, optimizer state and recovery separately. |
| K14 · medium · initial hosting resolved | The owner confirmed public visibility and no license for now. The private reporting API returned enabled. | Keep future licensing, release, funding and LFS decisions separate. |

## I. Failed approaches

S034 · Folding failed the pipeline acceptance criterion on every match in both runs. An initial catalog rehearsal assumed the wrong SQLite directory and stopped before copying. Using the catalog path and a consistent temporary snapshot passed.

S033 · The previous five-second startup scan left earlier model inputs unchecked. A later successful raw-file check restored access. A refresh alone would not have resolved the missing verification.

- S032 · [Two earlier layout attempts](docs/experiments/qualification.md#objective-priority) missed one panel each. Retain both. The first dashboard reader missed two pinned dependency entries and correctly rejected the run. The corrected reader checks the full inventory. Type checking required fixed-size score tuples. A transient Windows socket reset during a successful browser check did not recur on the final build.

- S031 · The former single-file and native tick limits excluded a long match. Restarted rounds and nullable team metadata blocked later attempts. [Recovery and scope](docs/experiments/independent.md#intake-and-recovery) preserve the original live row limit and require reference agreement.

- S030 · One warm-up terminated on a mistyped parameter after renaming a local variable. Kept the incomplete manifest and reran after fixing it. Three short 5v5 screens missed at least one role threshold. See [the full record](docs/experiments/qualification.md) for the separate replication. Both transfer runs showed side zero lost six wins on the second layout family. No changes to the frozen controls or holdout.

- S030 · Development seeds 312 and 313 exposed navigation and repeated contact failures. Check local rays and pause near the objective. A test module name collided with smoke tests during collection. Renamed it and repeated the suite. Both formal commands in J stopped with `external_power_required` before scoring. Browser download retries failed before navigation. Retry with working browser access or approved manual archives.

- S029 · The initial inventory rule rejected the tracked checkpoint package. Allow only its exact source file while rejecting artifacts and sibling names. The documentation checker excludes evaluation configs from link targets. Use literal config paths in the study and decision.

- S028 · A shared schema alias renamed an existing count component during protocol generation. Give the new aliases unique names and confirm an additive schema diff. The transfer retry effect initially failed the dependency lint rule. Use the retry count for the longer second timeout and check recovery in the browser.

- S027 · The broader training fit did not establish a robust 2v2 benefit. An exploratory specialist cannot replace independent replication. A numerical death test initially omitted four pre-horizon candidates. Count live observation support separately from surviving endpoints and verify both.

- S026 · Initial audit encoding included a decision object that JSON cannot encode. Hash ordered physical actions and events, count transmissions separately. The first console check tabbed into the real Hardware notice. Focus tracing confirmed the link. Follow visible warning links in tab order and still require focus on the job action. The subsequent workflow waited for a job that was held during thermal throttling and low memory. Keep the dispatch guard. The link checker omits reinforcement configs, so reference the checked-in study driver and show the config name as text.

- S025 · A recording can include an audio stream even with audio inputs disabled. Preserve the original, isolate a reviewed uninterrupted first-person segment, remove the audio stream and verify the derived file before training.

- S024 · Odd-frame reuse incorrectly passed time to the visual probe. The stronger tensor check compares whole rows. Both runs repeated with unchanged scores. The browser harness initially passed milliseconds to a seconds-based clock API, detaching the controls. A UTC datetime fixed the test. A keyboard regression test intermittently pressed Tab before the action was enabled. Wait for availability before Tab and retain the focus assertion. The intake test expected the old active count wording. It now checks the visible jobs count. All three browser suites passed on rerun.

- S023 · The original arena check clicked a link that Chromium scrolled into view. On a 390 × 640 screen the link began at y=675. The new navigation check requires the whole link to be visible before activating a route.

- S022 · A direct league reader check passed a relative folder to SQLite URI conversion. Resolving the folder to an absolute path before opening the read-only journal fixed the check. Initial narrow-view review also revealed a singular result rendered with a plural label. Corrected count labels and checked the production replay again.

- S021 · `scripts/bench/policy.py` at `74e9c9f` stopped in C17 after two completed controls. Extreme goal offsets could violate the 1.95 m spawn exclusion at x=12.9. Move the active guard to 13.1 for every arm and verify the entire bounded seed space. Keep the first attempt separate. The two initial control scores were visible, so treat the corrected comparison as exploratory.

- The hosted Windows setup action had no Python 3.12.16 distribution. Bootstrap the pinned uv wheel under runner Python 3.12 and provision the exact project interpreter with uv as on the laptop.

- An early timing tolerance changed the actual interval between endpoints. A straight-line forecast could incur error despite correct velocity. The primary pilot now requires exact endpoints. Revisit only through a separate measured coverage analysis.
- The initial forecast picker lacked a past-only selection route. A spectator lookup could disclose the future. Added a separate observation index and missing-label behavior. Verify with future mutation in P7.
- Several horizontal graphs parsed but rendered too small at a 960 px reading width. Vertical views split by destination phase fixed the issue. Keep visual review separate from syntax checks.
- A temporary diagram dependency install resolved to a parent npm project. The install log identified all additions. They were isolated and the original three package records checked against the unchanged lockfile. Use an explicit temporary prefix for future external review tools.
- Windows PowerShell 5.1 rejected an inline conditional inside a hash literal. Subexpressions resolved it. The validator also rejected the first four links into code because its traversal stopped at the P0 directories. Extended only public trees and added a regression test that private configuration stays outside the walk.
- uv creates a Windows junction for the managed interpreter's minor version. The first reconciliation refused the link. Skip only the verified alias to the exact pinned sibling, count its actual files once and refuse any redirected target. The initial workflow command contained an unquoted colon in a YAML scalar. A block scalar passed local parsing.
- The [first Linux lock check](https://github.com/sujal-suhaas/synapse/actions/runs/52457383087) did not observe the expected stale-lock error from a version-only mutation. The local Windows check had passed. Change an actual base dependency, check failure and restoration separately, and retain the original lock bytes. Verify on both hosts.
- [Retry](https://github.com/sujal-suhaas/synapse/actions/runs/52457654168) rejected the stale manifest with exit 1. An empty uv cache reproduced exits 0, 1, 0 for the valid, changed and restored manifest. A runner can have wheels without the registry metadata needed for a new resolution. Accept only explicit lock update or missing offline resolver metadata failures between two successful checks. See `fix: verify offline lock rejection with a cold index cache`.
- An older drift test waiting on shared cache entries exited with an unrelated error during the accelerator install. Isolation of the test index avoids that contention. The revised [hosted environment check](https://github.com/sujal-suhaas/synapse/actions/runs/52458002043) passed and the fresh offline run also passed with the optional profiles in the lock.
- In S009, `.\.venv\Scripts\python.exe -B -m pytest tests/smoke/test_comparison.py -q` first accepted three deliberately inconsistent reports. Matching timing totals alone missed changes in completion stage, total step count and loader workers. The [reader](src/synapse/monitoring/review.py) now checks those fields, sequential block numbers and the recorded timing policy. Keep these cases when adding a schema.

- S010 · A manifest change left only the editable package out of sync in both tensor environments. Charging a full 11 GB CUDA install in addition to the existing 4.16 GB would exceed the budget. An offline dependency-only check now allows a 128 MiB refresh reservation before an exact sync. Missing dependencies retain the original full estimate. The first in-process test client warned about a deprecated adapter. Removed that dependency and tested the production transport on loopback instead.

- S010 · The first SPA fallback made `POST /api/v1/training` return 405. Restricting it to one segment preserved the 404 contract. In `python -B tests/ui/verify_console.py`, a blocking test pipe stalled a spawned worker in PREPARING on Windows. A nonblocking Python 3.12 pipe check fixed dispatch. An interactive terminal check separately reached RUNNING in 1.83 s and exited normally with `q`. The browser test scopes “Paused” to the job because the filter can also contain that label. A CSS import in Vitest supplied no token values. The palette test now reads the actual source directly.

- S010 · The first narrow hardware chart could overlap time labels when the initial reading arrived before a chart existed. Bind the width observer when the graph becomes available and test label bounds at six widths. A test wait that relied on dynamic evaluation was refused by the browser policy. Keep that policy and wait on observable chart state. On 2026-12-29 at 18:23 UTC the selected GPU reported 89 °C and thermal slowdown before the full benchmark. Preflight refused to launch and left zero holds. After the warning cleared, repeat inventory, rehearsal and full trial passed with no vendor changes. Keep the preflight before every repeat.

- **S011 · Source terms.** Several apparent fixture leads either point back to professional collections or grant rights to metadata alone. Check provenance and actual permitted operations before downloading. Limit the reviewed regression package to private format testing. Reconsider broader use only with independent clearance.

- **S011 · Windows file identities.** A generated ZIP preview returned `source_changed` before reading. Path and descriptor timestamps differed only in legacy `st_ctime_ns`. Use the matching Windows birth time with device, file ID, length and modification time. The original selection and hash-race checks now pass. A schema 1 projection also queried a future slot table. Version-gated reads and the version 1 and 2 migration drills cover this regression.

- **S011 · Browser checks.** The first `python -B tests/ui/verify_intake.py --preview` runs exposed a fixture path issue, ambiguous navigation queries and horizontal clipping of the review ID at 320 px. Generate the test folder as a normal inbox child, scope queries to labelled navigation and check control widths at five sizes. An abrupt connection closure during a failed refresh produced Windows socket reset 10054. Use an HTTP 503 for that test and retain the separate dropped-receipt case. Recheck if a reset prevents a clean recovery.

- **S011 · Deep restore paths.** In an offline export the two legacy upgrade tests failed while creating a second backup inside the restore directory. With synthetic roots of 70, 100 and 110 characters the rehearsal passed. At 120 characters, the redundant SQLite journal would have reached 261 and failed to open. Longer cases also failed during folder creation. The [fix](docs/decisions/ADR-006-sqlite-metadata-storage.md#phase-3-restore-evidence) reuses the original verified backup for an isolated restore. All six root lengths through 145 passed. Live upgrades still take a snapshot. No change to Windows settings. Recheck longer project roots separately.

- The live console held the owner lock. `scripts/check_parsers.py --offline` correctly refused with `owner_busy`. Ran the [isolated repeat](docs/devlogs/006-calibration.md) instead. Use the regular launcher only when idle. Both XYZ requests failed on absent class data by design. Reconsider coverage only with independent packet evidence.
- Repository-wide Ruff reported uninitialized fence state in the documentation checker. Initialized the two locals and reran validator tests. Replaced a new adjacent-pair zip with pairwise.

- The [HLTV policy](https://www.hltv.org/robots.txt) excludes the filtered results and standard demo paths. The CLI policy check stopped before requesting a package. Continue only with a permitted route. A live transfer and real throughput remain unverified.

- The supplied fixed game path was absent and there were no new local demo packages. The offline command accepts the existing replay directory explicitly. Default to the inbox. A first typing check found a generic iterator did not promise close. Explicitly close only the child generator.

- A recording began after tick zero. Validating against zero fell outside the clock anchors. Use the first observed tick and check the constant game-time offset. A read-only NumPy array required a copy before normalization. The selection digest pair used 129 bytes, exceeding an initial 128-byte limit. Corrected the bound and checked withdrawal and retry.

- S016 · Updating client files while the old server remained open produced a connected view with missing pilot routes. Retry alone could not reload Python. TestClient needed an uninstalled optional transport, so a paired in-process ASGI check verified the current routes without a second worker or dependency changes.

- S017 · A stopped terminal stranded a checkpoint reservation. Verified no remaining trainer, acquired the worker lock, reconciled only the matched hold and resumed. A GRU vendor thermal warning stopped work at an update boundary. One-second sampling and occasional breaks still allowed a validation spike. Added minimum batch delays, more frequent readings and conservative cooldowns. Keep existing thermal controls and do not retry under warning.

- S018 · Opening Training directly worked, but navigating to Inspector timed out. The sidebar had an explicit group allowlist. Added Learning and verified all five routes with [browser coverage](tests/ui/verify_training.py). The generated pause recovery test simulates loss of the worker. No forced power cut or system reboot was performed.

- S019 · The first generated review test used a label query that included option text. Switched to the accessible combobox name. The 320-pixel layout then exposed table overflow from inherited no-wrap styling. Scoped wrapping to this table and checked five widths. The docs checker excludes non-hardware config directories, so the protocol names those files inline.

- S020 · `git status -uall` initially omitted the simulation environment source. `git check-ignore -v` showed the generic Python env exclusion. Added an exception for this package only and repeated format and type checks. The first checker pass also exposed an optional dependency typing error, resolved at the adapter boundary.

## J. Next session instructions

S034 · Verify public source references and rollback to `89a51ab` in a separate checkout if needed. Check [readiness](docs/development/readiness.md), `python -B tools/check_public_tree.py` and `python -B tools/check_docs.py`. Do not move a published tag. Future versions, package distribution, new studies and additional data require separate scope. Earlier handoffs below are historical.

S033 · For recurrence check the running bundle, demo availability counts, dispatch holds and [recovery instructions](docs/tutorials/transfer.md#restart-recovery). Run `python -B tests/ui/verify_transfer.py` and `.venv/Scripts/python.exe -B -m pytest -q tests/acquisition/test_queue.py`. Phase 15 remains subject to the prior handoff.

S032 · P14-M02-T001 is closed. Check `python -B tests/ui/verify_transfer.py` after any change to the console. For an older interactive server, restart when idle and pair again. Verify the current saved probe with `.venv/Scripts/python.exe -I -B scripts/bench/layouts.py --repeat` before any new squad work. All six panels are retired. For P15-M01-T001 first review [readiness](docs/development/readiness.md) and [inference](docs/experiments/inference.md). New independent data or broader use requires review. No release or push authorized. Older handoffs below are historical.

S031 · Resume only the simulator portion of P14-M02-T001. Review [the prior results](docs/experiments/qualification.md), `scripts/bench/layouts.py` and `tests/team`. Inspect side-specific losses before proposing changes. Use `.venv/Scripts/python.exe -I -B scripts/bench/layouts.py --repeat` for verification only. Test any revision against prerequisite retention checks, then freeze fresh layouts under the original gates. Retire 945000 and 946000 permanently. All five new recordings are spent and cleared only for private evaluation and preparation. Preserve main. No push authorized for this follow-up. Earlier acquisition instructions below are historical.

S030 · Resume P14-M02-T001 from [the qualification instructions](docs/tutorials/teams.md#checking-qualification). Use the repeat command for the retired layout pair only. Inspect the side-specific loss before any new design. Preserve all four 5v5 studies. Review the private URL list and grant, acquire via ordinary browser download, check origin and independence. For P14-M02-T001 keep fresh evaluation closed until all prerequisites and the frozen roster are verified. Preserve previous checkpoints, main and published branches. No push authorized for this follow-up.

1. Read [AGENTS.md](AGENTS.md), the [Phase 3 handoff](IMPLEMENTATION_PLAN.md#p3--demo-intake), the [completed milestone](IMPLEMENTATION_PLAN.md#p9--original-simulation) and [specification index](specs/README.md). Verify that `a5958ac` and the commit in C are present. Preserve private files, the current worktree and the public default branch.
2. Check for active work and repeat the documentation evidence from the project root. Apply the local RTK prefix where configured.

```powershell
git status --short --branch
git diff
git diff --cached
git log -10 --oneline --decorate
git worktree list
git rev-list --max-parents=0 HEAD
python -B -W error tools/check_docs.py
python -B -W error -m unittest discover -s tools -p "test_*.py"
```

3. Run `powershell -NoProfile -NonInteractive -File tests/host/test-inventory.ps1` and `powershell -NoProfile -NonInteractive -File scripts/inspect-host.ps1 -RequireComplete` locally. Recheck aliases, capacity and free bytes.
4. Follow the [local fit, lock and development tests](docs/tutorials/local-setup.md). Run `.\.venv\Scripts\python.exe -B -m pytest -q` and the [client and browser checks](docs/tutorials/command-center.md#verify-a-build) when verifying functionality. Review both benchmark reports before starting another workload. Keep host selection, pairing material, catalog, previews and traces private.
5. To verify P3, use `python -B tests/ui/verify_intake.py` on the built client. Review the [intake guide](docs/tutorials/demo-intake.md), [contract](docs/api/local-v1.md#review-and-import), [source review](docs/research/demos-and-rights.md) and [recovery policy](docs/decisions/ADR-009-local-intake.md). Use generated inputs for regressions. Preserve original files, notices, the private catalog and any review evidence.
6. Read [the pilot review](docs/experiments/movement-review.md) and [operator guide](docs/tutorials/forecasting.md). Verify selection with Datasets, Pilot, Review results. Do not run score again. Use generated regression checks with the locked CPU interpreter and tests/ml/verify_scoring.py. Check [local training](docs/tutorials/training.md) via `python -B tests/ui/verify_training.py` in a disposable console. Verify the [speed comparison](docs/experiments/behavior.md) using generated `tests/ml/verify_behavior.py` and `tests/ui/verify_behavior.py`. Keep private weights and the spent test marker intact.
7. Follow [the simulation walkthrough](docs/tutorials/simulation.md) to verify the lab, headless equality and replay. Run `.\.venv\Scripts\python.exe -B -m pytest -q tests/simulation tests/api/test_simulation.py` and `python -B tests/ui/verify_simulation.py`.
8. Recheck [recorded evidence](docs/tutorials/teams.md) with `.venv-cpu/Scripts/python.exe -I -B tests/team/check_recorded.py`. Keep private checkpoints. Review [team evidence](docs/experiments/crosswind.md), `python -B -m pytest -q tests/team` and `python -B tests/ui/verify_teams.py` on a prepared host. Use `python -B tests/ui/verify_console.py` with adequate memory and no thermal slowdown for the full console regression. See S030 for verified scripted passes. Use [the transfer walkthrough](docs/tutorials/transfer.md) for numerical checks and `python -B tests/ui/verify_transfer.py` with existing evidence. The independent transfer test still needs fresh matches. Review [the team study](docs/experiments/crosswind.md) and [curriculum](specs/13-curriculum-learning.md) before any separately authorized qualification work. Only after retained passes and fresh cohort clearance may P14-M02-T001 freeze a new panel in `configs/evaluation/` and test isolation under `tests/transfer/`. No authority for new workload scaling, training, publication, merge or release carries forward.
9. Review [inference evidence](docs/experiments/inference.md), `tests/inference/verify_inference.py` and [readiness checks](docs/development/readiness.md). Next unresolved work remains P14-M02-T001. Keep P15 follow-ups in E blocked until their prerequisites pass. No tag or release approval.

## K. Session history

[S001–S009 · Foundation, publication and environment checks](docs/development/session-history/phase-0-and-1.md) cover 2026-12-28 through 2026-12-29. [S010 · Command center](docs/development/session-history/phase-2.md) covers the Phase 2 branch through `8550b56`. The entries below continue through Phases 3–5.

- **S011 · 2026-12-30 · Codex · P3-M01-T001 · feat/phase-3.** `feat: bind source permissions to reviewed scopes and purposes`. Began at clean `8550b56` after 130 Python tests and 15 subtests, 34 host assertions, 19 validator tests and lock checks. At 20:39 UTC the project volume had 352,034,324,480 bytes available. Added catalog v2, [review policy](docs/tutorials/source-review.md) and [recovery checks](tests/acquisition/test_upgrade.py). First mypy run found two untyped SQLite results. Explicit row annotations resolved both. Ruff checked 70 files, strict mypy 43 sources, `.\.venv\Scripts\python.exe -B -m pytest -q --tb=short` passed 139 tests and 15 subtests. No public test reads actual demos. Next is P3-M01-T002.
- **S011 continued · 2026-12-30 · Codex · P3-M01-T002 · feat/phase-3.** At `6ca5fd8` [environment](https://github.com/sujal-suhaas/synapse/actions/runs/52611949965), [documentation](https://github.com/sujal-suhaas/synapse/actions/runs/52611949852) and [frontend](https://github.com/sujal-suhaas/synapse/actions/runs/52611949912) passed. `feat: preview and import reviewed local demo candidates` adds the local [API](docs/api/local-v1.md#review-and-import), [worker](src/synapse/acquisition/worker.py) and [storage checks](tests/acquisition/test_queue.py). Reviewed developer regression fixtures separately and verified an actual Mirage header outside the public suite. No provider downloader or training. Ruff checked 87 files, strict mypy 56 sources, `.\.venv\Scripts\python.exe -B -m pytest -q --tb=short` passed 179 tests and 15 subtests, and 34 host assertions passed. Rebuilt the contract with `.\.venv\Scripts\python.exe -B scripts/check_protocol.py --write`. Next is P3-M02-T001.
- **S011 continued · 2026-12-30 · Codex · P3-M02-T001 · feat/phase-3.** At `a1e552d` [environment](https://github.com/sujal-suhaas/synapse/actions/runs/52616867808), [documentation](https://github.com/sujal-suhaas/synapse/actions/runs/52616867707) and [frontend](https://github.com/sujal-suhaas/synapse/actions/runs/52616867709) passed. `feat: review and track private demo imports in the console` adds the [Datasets workspace](frontend/src/datasets/Datasets.tsx), snapshot counts, exact batch review and [generated browser checks](tests/ui/verify_intake.py). Preserved S010 under [session history](docs/development/session-history/phase-2.md).
  - During clean-export verification, `d21a060` (`fix: avoid nested backups during legacy catalog restore`) corrected the isolated upgrade path. `.\.venv\Scripts\python.exe -B -m pytest -q --tb=short tests/acquisition/test_upgrade.py tests/storage/test_recovery.py tests/integration/test_operations.py` passed 17 tests. The new [failure and retry case](tests/acquisition/test_upgrade.py) checks the source snapshot and live database after both attempts.
  - Exported the reviewed index using `git archive --format=zip` and used a fresh local CPU selection, pinned Python and `uv sync --locked --group dev --offline`. Verified the import location, `scripts/check_protocol.py`, `scripts/prepare_console.py --install --offline`, production build, acquisition and intake integration tests, frontend tests and both browser checks. All four built files matched byte for byte. The isolated checkout measured 524,741,230 dependency bytes within a 1,500,000,000-byte reservation. Removed only that temporary export and released the reservation.
  - Ran `.\.venv\Scripts\ruff.exe check src tests scripts/bench scripts/check_protocol.py scripts/prepare_console.py tools/check_lock.py` and `format --check` on the same 88 files, `.\.venv\Scripts\mypy.exe src/synapse` on 56 sources and `.\.venv\Scripts\python.exe -B -m pytest -q --tb=short` with 180 tests and 15 subtests passing. `powershell -NoProfile -NonInteractive -File tests/host/test-inventory.ps1` passed 34 assertions. With the same Python profile, `-B scripts/check_protocol.py`, `-B scripts/prepare_console.py` and `-B tools/check_lock.py` passed.
  - Ran the [client checks](docs/tutorials/command-center.md#verify-a-build) with `npm.cmd --prefix frontend --cache .runtime/install/npm` for lint, typecheck, 22 tests and build. Vite retained the two Lucide directive warnings. `python -B tests/ui/verify_console.py --preview` and `python -B tests/ui/verify_intake.py --preview` passed with disposable catalogs and private synthetic views. `python -B -W error tools/check_docs.py` and `python -B -W error -m unittest discover -s tools -p "test_*.py"` passed with 19 validator tests.
  - The [private check](docs/devlogs/005-demo-intake.md) used the same built client on loopback. Verified the original and vault checksums after each confirmation, one stored object and origin, a duplicate receipt, restart, integrity checks and zero holds. Recorded actual measurements privately. Optional source adapters remain deferred. Next is owner review before P4-M01-T001.

- **S012 · 2026-12-30 · Codex · P4-M02-T001 and P4-M01-T001 · feat/phase-4.** `feat: calibrate generated tracks and qualify isolated parser probes`. Started from `ab0e29f` with passing [documentation](https://github.com/sujal-suhaas/synapse/actions/runs/52712261565), [environment](https://github.com/sujal-suhaas/synapse/actions/runs/52712261519) and [frontend](https://github.com/sujal-suhaas/synapse/actions/runs/52712261534). Used generated data only. Added [Maps](frontend/src/maps/Maps.tsx), [calibration](src/synapse/spatial/calibration.py), [clock and trace checks](src/synapse/parsing/audit.py) and [reader trials](docs/research/parser-audit.md).
  - Ran `.\.venv\Scripts\ruff.exe check .`, `.\.venv\Scripts\ruff.exe format --check src tests scripts/bench scripts/check_protocol.py scripts/check_parsers.py scripts/prepare_console.py tools/check_lock.py` (101 files), `.\.venv\Scripts\mypy.exe src/synapse` (64 sources) and `.\.venv\Scripts\python.exe -B -m pytest -q --tb=short` (189 passed, 15 subtests). Same interpreter with `-B scripts/check_protocol.py --write` then `-B scripts/check_protocol.py` and `-B tools/check_lock.py` passed. `powershell -NoProfile -NonInteractive -File tests/host/test-inventory.ps1` passed 34 assertions.
  - The [frontend checks](docs/tutorials/command-center.md#verify-a-build) passed lint, typecheck, 25 tests and production build with the two existing Lucide directive warnings. `python -B tests/ui/verify_maps.py --preview` passed four widths. `python -B tests/ui/verify_console.py` and `python -B tests/ui/verify_intake.py` passed. Both documentation commands in J passed, including 19 validator tests.
  - Installed both pinned profiles locally under a 3 GB reservation. Repeated `scripts.check_parsers.main()` with `--install --offline` in a temporary root under a 1,500,000,000-byte reservation, supplying the existing uv, interpreter and cache. Both profiles reproduced coverage. Released reservations and retained the installed environments. The [journal](docs/devlogs/006-calibration.md) records the owner lock and next evidence.

- **S013 · 2026-12-30 · Codex · P5-M01-T001 and P3-M01-T003 · feat/phase-5.** `feat: freeze reviewed match groups and gate direct demo transfers`. Started at `a5958ac` with green [documentation](https://github.com/sujal-suhaas/synapse/actions/runs/52742768425), [environment](https://github.com/sujal-suhaas/synapse/actions/runs/52742768432) and [frontend](https://github.com/sujal-suhaas/synapse/actions/runs/52742768502). Nine prior analysis, parsing and grid tests passed. The [journal](docs/devlogs/007-match-partitions.md) records the change to real acquisition. The downloader stopped at the provider policy check. No live demo request or import.
  - Ran `.\.venv\Scripts\ruff.exe check .`, `.\.venv\Scripts\ruff.exe format --check src tests scripts/download_hltv.py` (102 files), `.\.venv\Scripts\mypy.exe src/synapse` (69 sources) and `.\.venv\Scripts\python.exe -B -m pytest -q --tb=short` (220 tests and 15 subtests). With the same Python profile `-B -m pytest -q --tb=short tests/acquisition/test_download.py tests/datasets` passed 31 tests. The [frontend checks](docs/tutorials/command-center.md#verify-a-build) passed lint, typecheck, 25 tests and production build with existing Lucide directive warnings. Both documentation commands in J passed with 19 validator tests.

- **S014 · 2026-12-30 · Codex · P3-M01-T003 · feat/phase-5.** `feat: prepare local replay packages without replacing existing demos` from `ccedbb1`. Adapted batch staging to local packages in `scripts/prepare_replays.py` and `src/synapse/acquisition/adapters/replays.py`. The [trial](docs/devlogs/008-local-replays.md) used a disposable catalog and the local reader. No provider automation, live package or production game writes.
  - Ran `.\.venv\Scripts\python.exe -B -m pytest -q --tb=short tests/acquisition/test_prepare_replays.py` (8 passed) and the same command without the test path (228 tests and 15 subtests passed). `.\.venv\Scripts\ruff.exe check .`, `.\.venv\Scripts\ruff.exe format --check src tests scripts/prepare_replays.py` (104 files), `.\.venv\Scripts\mypy.exe src/synapse` (70 files), `.\.venv\Scripts\python.exe -B scripts/prepare_replays.py --help` and both documentation commands in J passed, including 19 validator tests.

- **S015 · 2026-12-30 · Codex · feat/phase-5.** `feat: verify the private Mirage pilot and expose training round review` closes the approved local P3 adapter, P4 reader, tables and review, and P5 windows, shards and pilot. Owner supplied recording packages. Original checksums were unchanged. [Trial and limits](docs/experiments/mirage-pilot.md) and [verification procedure](docs/tutorials/private-pilot.md) describe the run. Private review, reconstruction, coverage and resource evidence remain under `.runtime/source-evidence/phase5/` and `datasets/private-pilots/`. Keep intermediates private. Original console left running. Restart it when idle to load new routes.
  - From the root with the development environment, `ruff check .`, `ruff format --check src tests scripts/build_pilot.py scripts/datasets` (118 files), `mypy src/synapse` (76 sources), `python -B scripts/check_protocol.py` and `python -B -m pytest -q --tb=short` (235 tests and 15 subtests) passed. `powershell -NoProfile -NonInteractive -File tests/host/test-inventory.ps1` passed 34 assertions.
  - Ran `npm.cmd --prefix frontend --cache .runtime/install/npm run` with format, lint, typecheck, test (25 passed) and build (two existing directive warnings). The four [browser checks](docs/tutorials/command-center.md#verify-a-build) passed on Chromium 158. A separate private replay check used no saved images. The documentation commands in J passed with 111 documents, 1,270 local links and 19 validator tests. No new dependencies, model fit, game activity or disclosure.

- **S016 · 2026-12-30 · Codex · feat/phase-5 · P5-M02-T001.** `fix: explain missing pilot routes after a console update`. The dedicated HTTP 404 guidance is separate from a null selection or withdrawn permission. The current app returned 200 for both paired pilot routes and 404 for a missing route. The browser test reproduced the old service response at 320 px and verified retry. No change to permissions or data. Interactive restart remains with the operator.
  - Passed `npm.cmd --prefix frontend --cache .runtime/install/npm run` with format, typecheck, lint, test (25) and build, `python -B tests/ui/verify_pilot.py`, `ruff check tests/ui/verify_pilot.py`, `ruff format --check tests/ui/verify_pilot.py`, `python -B -m pytest -q tests/datasets/test_pilot.py` (3) and the documentation checks in J. The first format check requested a blank line. Applied Ruff and rechecked.

- **S017 · 2026-12-30 · Codex · feat/phase-6 · P6-M01-T001.** `feat: preregister Mirage controls and pin private experiment inputs`. Verified source membership and recorded the separate owner attestation in the private ledger. The [protocol](docs/experiments/phase-6.md) fixes comparisons before validation. Passed 14 prerequisite tests, `python -B -m pytest -q tests/evaluation tests/recovery` (three cases across the suites), and `.venv-cpu/Scripts/python.exe -I -B tests/ml/verify_controls.py` (two checks including deficient rank and sealed projection). Next run the three real controls. No test labels opened.

- **S017 continued · P6-M01-T001/T002/T003 and P6-M02-T001.** `feat: train bounded motion networks and resume verified optimizer steps`. Three controls on identical validation keys passed an independent score check. Stored coefficients, predictions and timings privately. `tests/ml/verify_models.py` passed in both tensor profiles with the CUDA workspace set to `:4096:8` and `--cuda` for the accelerator. Fixed a duplicate event keyword found by strict mypy. Next check process recovery during each architecture's first real trial. Owner requested a local calibrated Mirage background from a permitted online source.

- **S017 continued · Phase 6 · Codex.** `feat: freeze scoring and display movement on calibrated Mirage artwork`. Added a local-only [setpos.gg drawing](docs/tutorials/forecasting.md), two endpoint examples and separate scoring stages. A generated full comparison passed including rejection before freeze and after test use. No test outcomes used for implementation. Passed `python -B tests/ui/verify_maps.py`, `python -B tests/ui/verify_pilot.py`, private playback and zoom at three widths, frontend format, typecheck, lint, test (26) and build. `python -B -m pytest -q --tb=short` passed 238 tests and 15 subtests, plus 34 host and 19 documentation assertions. Ruff, strict mypy on 88 sources and `scripts/check_protocol.py` passed. The optional Windows CPU workflow exercises generated rows only.

- **S017 close ? 2026-12-31 ? Codex ? feat/phase-6.** `feat: complete private forecast review and retain the selected predictor`. All three controls and six neural trials passed paired scoring. Used `scripts/forecast.py` with the locked CPU profile for controls, score and review and the CUDA profile for train and freeze. Follow the [exact commands](docs/tutorials/forecasting.md). Both initial seeds paused after step five. Resumed the first feedforward trial again after process loss and the first GRU twice after thermal stops. The final pacing settings were applied without changing the optimizer. Exact readings remain private. No active worker reservation remained. No machine reboot. The [previous workflow correction](https://github.com/sujal-suhaas/synapse/actions/runs/52822513995) passed both CPU jobs after a YAML fix and switching interpreter installation to uv.
  - Rebuilt and checked the client and ran `python -B tests/ui/verify_pilot.py` with the refresh regression. A separate real paired browser session verified both private examples, predictor changes through refresh, the calibrated map and playback across phone and desktop layouts. No private screenshots or data committed. The previous owner terminal was no longer listening. The temporary verification server exited cleanly. Next task requires Phase 7 approval.

- **S018 · 2026-12-31 · Codex · feat/phase-7 · P7-M01-T001/T002 and P7-M02-T001/T002.** `feat: operate private CPU training and reveal versioned forecasts`. Added the isolated worker, private run store, API, five Learning pages, [tests](tests/training/test_console.py), [journal](docs/devlogs/011-training.md), protocol, tracker and guide. No subagents. Owner authorized this branch only. Verified the private CPU runs by checking training receipts, matching case histories, layer counts, sampled and unsampled operation, checkpoint hashes and zero remaining holds. No private results published.
  - From the root with the development environment, `ruff check .`, `ruff format --check src tests`, `mypy src/synapse`, `python -B scripts/check_protocol.py` and `python -B -m pytest -q --tb=short` passed with 248 tests and 15 subtests. Ran `npm.cmd --prefix frontend --cache .runtime/install/npm run` with format, typecheck, lint, test (26 passed) and build. Vite warned about chunk size and icon client directives. `python -B tests/ui/verify_console.py` and `python -B tests/ui/verify_training.py` passed on the built client. Documentation commands in J and `git diff --cached --check` form the final publication checks.

- **S018 follow-up · P7-M01-T001 · Codex · feat/phase-7.** `fix: resolve the hidden worker flag on supported platforms`. GitHub's Ubuntu job rejected the Windows-only subprocess constant in `2857867` even behind a conditional expression. The worker now requests a hidden window where supported. Ran `mypy --platform linux src/synapse` and `mypy --platform win32 src/synapse`, Ruff lint and format checks on the launch module, and `python -B -m pytest -q tests/training tests/api --tb=short` with 18 passing tests. The original hosted Windows job passed. No worker, binding or data changes.

- **S018 tracker follow-up · P7-M01-T002 · Codex · feat/phase-7.** `fix: include the training limit in the project tracker`. The checked-in label agreement test detected that the dashboard could no longer account for every ledger issue. Added K07 to the explicit API and client lists with a fixed public description. Arbitrary ledger text remains private. Regenerate with `python -B scripts/check_protocol.py --write`. Repeat the full checks in the S018 record after this ledger change.

- **S019 · 2026-12-31 · Codex · feat/phase-8 · P8-M01-T001/T002 and P8-M02-T001.** `ac22e73` froze configs, code, scripts and [protocol](docs/experiments/behavior.md). Verified independent groups, clearance, native speed agreement, missingness and projected capacity. Ran `.\.venv-cpu\Scripts\python.exe -I -B tests/ml/verify_behavior.py` (five generated checks) then `.\.venv-cpu\Scripts\python.exe -I -B scripts/behavior.py compare` from the clean commit. Verified all 36 final checkpoint hashes plus initial states and recalculated the threshold decisions. No holds remained. CPU FP32, seeds 17, 41 and 73, batch 128, five epochs. Timings, support, decision, identities and weights stay private. No subagents, new recording, test scoring, merge or release.
- **S019 review · Codex · feat/phase-8.** `feat: review paired speed and movement errors in Experiments`. Added the paired aggregate projection, Experiments view, tracker, [generated checks](tests/api/test_behavior.py), [journal](docs/devlogs/012-behavior.md), protocol and handoff. `python -B tests/ui/verify_behavior.py` passed on Chromium using synthetic summaries. Using the development environment, `ruff check .`, `ruff format --check src tests`, `mypy src/synapse`, `mypy --platform linux src/synapse`, `python -B scripts/check_protocol.py` and `python -B -m pytest -q --tb=short` passed with 254 tests and 15 subtests. Ran `npm.cmd --prefix frontend --cache .runtime/install/npm run` with format, typecheck, lint, test (26 passed) and build. Existing size and icon directive warnings remain. `python -B tests/ui/verify_console.py` passed. Both documentation checks in J passed (122 documents, 19 tests). The owner authorized publication on `feat/phase-8` only. Next step requires Phase 9 approval.

- **S020 · 2026-12-31 · Codex · feat/phase-9 · P9-M01-T001/T002.** `fb13bf9` implemented the original layouts, collision sweep, masked observations, scripts, adapter and replay. `.\.venv-cpu\Scripts\python.exe -I -B tests/simulation/check_gym.py` passed for Switchyard and Foundry. `.\.venv\Scripts\python.exe -I -B scripts/bench/relay.py` selected eight workers. The same command with `--sustain` repeated the sweep and completed 600.756 seconds at 16,199.8 decisions/s with matching lane checks. Sixteen workers excluded on an eight-thread CPU. No GPU run, thermal override or new training.
- **S020 · P9-M02-T001 · Codex.** `feat: inspect relay episodes and verify saved traces in the console`. Paired endpoint, generated API schema, simulation playback, masked and spectator views, recording import and export, headless summary, project tracker, tests and [journal](docs/devlogs/013-relay.md). Scope limited to the new branch, no subagents. Verified [the lab](docs/tutorials/simulation.md) and command center on the production build. No cross-platform determinism claim.

- **S020 verification.** In the development environment, `ruff check .`, `ruff format --check src tests scripts/bench`, `mypy src/synapse`, `mypy --platform linux src/synapse`, `python -B scripts/check_protocol.py` and `python -B -m pytest -q --tb=short` passed with 273 tests and 15 subtests. Ran `npm.cmd --prefix frontend --cache .runtime/install/npm run` with format, typecheck, lint, test (26 passed) and build. Existing icon directive and chunk size warnings remain. `python -B tests/ui/verify_simulation.py` and `python -B tests/ui/verify_console.py` passed on Chromium. `python -B -W error tools/check_docs.py` and `python -B -W error -m unittest discover -s tools -p "test_*.py"` passed with 126 documents and 19 tests. Publication is limited to `feat/phase-9`.

- **S021 · 2026-12-31 · Codex · feat/phase-10 · P10-M01-T001/T002 and P10-M02-T001.** `feat: audit relay rewards and freeze the CPU policy comparison`. [Protocol](docs/experiments/relay-policy.md) frozen for CPU-only simulator episodes. `python -B -m pytest -q tests/rewards tests/rl` passed seven cases. `.\.venv-cpu\Scripts\python.exe -I -B tests/rl/verify_ppo.py` verified exact continuation and refused corrupt and incompatible snapshots. The simulator and API prerequisites passed 19 tests. Next run the bounded comparison, then verify progression and console evidence.

- **S021 follow-up · P10-M01-T002 and P10-M02-T001/T002 · Codex · feat/phase-10.** `b587e70` corrected guard clearance and added the eight levels. `feat: evaluate eight progression gates and inspect local policy results` adds verified gates, read-only inspection, tracker and [journal](docs/devlogs/014-approach.md). With `.\.venv-cpu\Scripts\python.exe -I -B`, ran `scripts/bench/policy.py` and `scripts/bench/progression.py` including two full panel replays. Reproduced all 800 trial records. No advancement. The first comparison failed as recorded in I. Only aggregate simulator results published.
  - Development environment checks passed with `ruff check .`, `ruff format --check src tests scripts/bench`, `mypy src/synapse`, `mypy --platform linux src/synapse`, `python -B scripts/check_protocol.py` and `python -B -m pytest -q --tb=short` (285 tests, 15 subtests). Ran `npm.cmd --prefix frontend --cache .runtime/install/npm run` with format, typecheck, lint, test (26 passed) and build. Existing icon and size warnings remain. `python -B tests/ui/verify_simulation.py --study --preview` and `python -B tests/ui/verify_console.py` passed. The local browser fixture uses the source workspace for simulation, so verify actual aggregates there and check missing records separately in an isolated API test. Publication limited to this branch. Both documentation commands in J passed with 129 documents, 1,475 links and 19 tests. Rechecked `python -B -m pytest -q tests/integration/test_operations.py::test_checked_in_labels_agree_with_plan` after the ledger update.

- **S022 · 2026-12-31 · Codex · feat/phase-11 · P11-M01-T001/T002.** `feat: freeze a bounded self-play population and verify paired duel receipts`. [Meridian protocol](docs/experiments/meridian.md) fixed before the generation trial. `python -B -m pytest -q tests/rl tests/rewards tests/training/test_console.py` passed 20 prerequisites. `python -B -m pytest -q tests/selfplay --tb=short` passed six sampling, recovery, rating, evidence and decision tests. Next run and reconstruct the bounded league. No subagents or external data.

- **S022 close · P11-M01-T001/T002 and P11-M02-T001 · Codex · feat/phase-11.** `feat: replay verified self-play duels and explain league decisions`. Added the read-only [arena API](docs/api/local-v1.md#arena), replay console, project tracker, tests, [journal](docs/devlogs/015-meridian.md) and decision. Ran `.\.venv\Scripts\python.exe -I -B scripts/bench/league.py` with `new`, `verify` and `resume`. The 1,000 matches, 21,046 evaluation decisions and promotion reproduced. On a disposable private copy, rollback preserved replay number 5. The original pointer stayed at G2. No power failure was induced.
  - Development checks passed with `ruff check .`, `ruff format --check src tests scripts/bench`, `mypy src/synapse`, `mypy --platform linux src/synapse`, `python -B scripts/check_protocol.py` and `python -B -m pytest -q --tb=short` (292 tests, 15 subtests). Ran `npm.cmd --prefix frontend --cache .runtime/install/npm run` with format, typecheck, lint, test (26 passed) and build. Existing template suggestions and Vite warnings remain. Both `python -B tests/ui/verify_arena.py` and `python -B tests/ui/verify_console.py` passed. Both documentation commands in J passed (133 documents, 1,518 local links, 19 tests). The plan label check passed via `python -B -m pytest -q tests/integration/test_operations.py::test_checked_in_labels_agree_with_plan`. Final staging check uses `git diff --cached --check`. No subagents. Publication only on `feat/phase-11`.

- **S023 · 2026-12-31 · P11-M02-T001 · Codex · feat/phase-11.** `fix: keep Self-play visible in short navigation menus`. Moved Interaction below Workspace in both navigation surfaces. `npm.cmd --prefix frontend --cache .runtime/install/npm run build` passed with existing Vite warnings. `python -B tests/ui/verify_console.py` passed including full Self-play visibility at seven sizes down to 320 × 568 and 683 × 384. `python -B tests/ui/verify_arena.py` passed five widths, paired replay and recovery. The running server served the new bundle. No API, model, promotion or phase change. Next gate remains section J.

- **S024 · 2026-12-31 · Codex · feat/phase-12 · P12-M01-T001/T002 and P12-M02-T001/T002.** `feat: isolate visual sessions and freeze the generated beacon comparison`. [Generated comparison protocol](docs/experiments/beacon.md) and scoped session tools. `python -B -m pytest -q tests/privacy tests/vision --tb=short` passed seven tests. `.\.venv-cpu\Scripts\python.exe -I -B tests/vision/verify_inputs.py` checked device refusal, CPU fallback, cache corruption, frame skipping, missing pixels and split support. No personal recording or imported frames. Next measure the existing isolated profiles.

- **S024 · 2026-12-31 · Codex · feat/phase-12 · P12-M01-T001/T002 and P12-M02-T001/T002.** `feat: add private practice controls and report the corrected vision study`. Followed the exact [study and isolated runtime commands](docs/tutorials/vision.md). Corrected [measurements](docs/experiments/beacon.md) supersede the initial comparison. The generated clip test rejected audio and short inputs, 120 images reduced masked training MAE from 0.266501 to 0.153969. No real gameplay fit. After exclusion tests, completed one owner-approved isolated real-time practice review and cleared it. No private artifacts tracked.
- S024 checks in the development environment · `ruff check .`, `ruff format --check src tests scripts/bench`, `mypy src/synapse` and `mypy --platform linux src/synapse` passed. `python -B scripts/check_protocol.py` and `python -B -m pytest -q --tb=short` passed with 302 tests and 15 subtests. `npm.cmd --prefix frontend --cache .runtime/install/npm run` with format, typecheck, lint, test and build passed, 26 tests, five informational suggestions and existing bundler warnings. `python -B tests/ui/verify_vision.py`, `python -B tests/ui/verify_console.py` and `python -B tests/ui/verify_intake.py` passed on Chromium. Documentation commands in J passed with 137 documents, 1,562 links and 19 tests. `python -B -m pytest -q tests/integration/test_operations.py::test_checked_in_labels_agree_with_plan` passed.

- **S025 · 2026-12-31 · Codex · feat/phase-12 · P12-M02-T001/T002.** `docs: close the private replay training check for phase 12`. The [walkthrough](docs/tutorials/vision.md) commands `.\.venv-cpu\Scripts\python.exe -I -B tests/vision/verify_replay_clip.py` and `.\.venv-cpu\Scripts\python.exe -I -B scripts/bench/replay_clip.py --reviewed-train-01` passed, including generated negative tests, a private CPU fit, unchanged source digest and release of the worker reservation. Timing, memory and losses remain only in the local run ledger. No saved weights or held-out gameplay evaluation. `python -B -W error tools/check_docs.py` passed and `python -B -m pytest -q tests/privacy tests/vision tests/api/test_vision.py tests/integration/test_operations.py::test_checked_in_labels_agree_with_plan` passed 11 tests. Local documentation update only.

- **S026 · 2026-12-31 · Codex · feat/phase-13 · P13-M01-T001/T002.** `feat: isolate simultaneous relay teammates and freeze paired trials`. [Crosswind](docs/experiments/crosswind.md) fixes nine policies and 50 seed pairs. `python -B -m pytest -q tests/team --tb=short` passed seven tests including standalone actor execution, permutation, withdrawal of a seat, credit, delayed delivery, simultaneous loss and replay. Mypy and Ruff passed on the new modules. The preflight found external power, zero worker holds and sufficient storage. Next run `python -B scripts/bench/teams.py` under the project limits.

- **S026 · 2026-12-31 · Codex · feat/phase-13 · P13-M01-T001/T002 and P13-M02-T001.** `feat: replay paired 2v2 teams and explain blocked progression`. `python -B scripts/bench/teams.py` produced [900 paired results](docs/experiments/crosswind.md), complete replay parity, 13.1476 s, 28,893,184 bytes peak sampled RSS and zero remaining holds. No larger runs. `ruff check .`, `ruff format --check src tests scripts/bench`, `mypy src/synapse`, `mypy --platform linux src/synapse` and `python -B scripts/check_protocol.py` passed in the development environment. `python -B -m pytest -q --tb=short` passed 310 tests plus 15 subtests. `npm.cmd --prefix frontend --cache .runtime/install/npm run` with format, typecheck, lint, test and build passed after updating the 17-route expectation. 26 tests, five informational suggestions and existing bundler notices. `python -B tests/ui/verify_teams.py` and `python -B tests/ui/verify_arena.py` passed five widths, replay, swap and recovery. `python -B tests/ui/verify_console.py` verified keyboard navigation including both links, preferences, storage, tracker and sensors. Host resource conditions blocked the job check on this attempt. See the subsequent verification entry. Documentation commands in J and `python -B -m pytest -q tests/integration/test_operations.py::test_checked_in_labels_agree_with_plan` passed.

- **S026 follow-up · 2027-01-01 · Codex · feat/phase-13 · P13-M02-T001.** `docs: record successful phase 13 console recovery check`. Verified the Environment, Frontend and Documentation workflows for `7d9a694`. After external power, memory headroom, no thermal slowdown and zero worker holds were confirmed, `python -B tests/ui/verify_console.py` exited successfully on Chromium 158.0.8127.18. Keyboard access, navigation, job lifecycle, recovery, output and sign-out passed with the dispatch guard intact. No change to the 2v2 result or larger-team prerequisites.

- **S027 · 2027-01-01 · Codex · feat/phase-13 · P13-M01-T001/T002 and P13-M02-T001.** `feat: fit and replay private HLTV team movement on Mirage`. [Recorded study](docs/experiments/recorded-teams.md) and [walkthrough](docs/tutorials/teams.md) cover the estimator, private CPU runs and locked test replay. Ran `.venv-cpu/Scripts/python.exe -I -B scripts/bench/recorded_teams.py` with `OPENBLAS_NUM_THREADS=1`, then verified the completed report through the paired API. The initial fit and follow-up with specialist arms retained separate checkpoints. Repeating the final command gave byte-identical weights and matching support, errors and clip frames after excluding runtime and memory measurements. `.venv-cpu/Scripts/python.exe -I -B tests/team/check_recorded.py` passed five checks. Development environment `ruff check .`, `ruff format --check src tests scripts/bench`, `mypy src/synapse`, `mypy --platform linux src/synapse`, `python -B scripts/check_protocol.py` after `--write` and `python -B -m pytest -q --tb=short` passed, 311 tests plus 15 subtests. `npm.cmd --prefix frontend --cache .runtime/install/npm run` with format, typecheck, lint, test and build passed, 26 tests with existing informational and bundler notices. `python -B tests/ui/verify_teams.py` passed on Chromium 158 at five widths including empty states, playback, model selection and archive recovery. `python -B -W error tools/check_docs.py`, `python -B -W error -m unittest discover -s tools -p "test_*.py"` (19 tests) and `python -B -m pytest -q tests/integration/test_operations.py::test_checked_in_labels_agree_with_plan` passed. Preserve the blocked gate in E.

- **S028 · 2027-01-01 · Codex · feat/phase-14 · P14-M01-T001 and P14-M02-T001.** `feat: compare frozen Mirage forecasts across recorded sampling rates`. [Study](docs/experiments/transfer.md) and [run instructions](docs/tutorials/transfer.md) record the real validation projection, protocol, exclusions and limits. `.venv-cpu/Scripts/python.exe -I -B tests/transfer/verify_transfer.py` passed four numerical checks. With `OPENBLAS_NUM_THREADS=1`, `.venv-cpu/Scripts/python.exe -I -B scripts/bench/transfer.py` reproduced the manifest, ordered anchor digest, support, paired errors and intervals. No shared model or demo changes. Development environment `ruff check .`, `ruff format --check src tests scripts/bench`, `mypy src/synapse`, `mypy --platform linux src/synapse`, `python -B scripts/check_protocol.py` after `--write` and `python -B -m pytest -q --tb=short` passed (314 tests and 15 subtests). `npm.cmd --prefix frontend --cache .runtime/install/npm run` with format, typecheck, lint, test and build passed, 26 tests with five informational suggestions and existing bundler notices. `python -B tests/ui/verify_transfer.py` and `python -B tests/ui/verify_console.py` passed on Chromium 158, including five transfer widths, filters, error and empty states, tracker, keyboard, job recovery and sign-out. `python -B -W error tools/check_docs.py`, `python -B -W error -m unittest discover -s tools -p "test_*.py"` (19 tests) and `python -B -m pytest -q tests/integration/test_operations.py::test_checked_in_labels_agree_with_plan` passed. P14-M02-T001 remains blocked as described in E.

- **S029 · 2027-01-01 · Codex · feat/phase-15 · P15-M01-T001 and P15-M02-T001 preparation.** `feat: benchmark equivalent CPU predictions on verified HLTV windows`. [Protocol](docs/experiments/inference.md) and [support matrix](docs/development/readiness.md). `.venv-cpu/Scripts/python.exe -I -B tests/inference/verify_inference.py` passed two checks. `.venv-cpu/Scripts/python.exe -I -B scripts/bench/inference.py` ran twice with `OPENBLAS_NUM_THREADS=1`. The paired calls passed the frozen correctness and timing criteria. Private output retained locally. Development profile `ruff check .`, `ruff format --check src tests scripts/bench`, `mypy src/synapse`, `mypy --platform linux src/synapse`, `python -B scripts/check_protocol.py` after `--write` and `python -B -m pytest -q --tb=short` passed (315 tests and 15 subtests). `python -B tools/check_lock.py` passed offline installation, CLI and drift recovery. A separate temporary `git checkout-index -a --prefix=<scratch>/` with `uv sync --offline --locked --group dev --python <pinned interpreter>` passed protocol, documentation and the same Python suite without private inputs. `npm.cmd --prefix frontend --cache .runtime/install/npm run` with format, typecheck, lint, test and build passed (26 tests, existing informational and bundler notices). `python -B tests/ui/verify_transfer.py` and `python -B tests/ui/verify_console.py` passed on Chromium 158 including five widths, timing controls, empty and retry states, keyboard, job recovery and sign-out. `python -B tools/check_public_tree.py --staged` checked the 515-file public source tree. `python -B -W error tools/check_docs.py`, `python -B -W error -m unittest discover -s tools -p "test_*.py"` (21 tests) and `python -B -m pytest -q tests/integration/test_operations.py::test_checked_in_labels_agree_with_plan` passed. E lists qualification, integration and release blockers.

- **S030 · 2027-01-01 · Codex · feat/qualification-13-14 · P13-M02-T001 and P14-M02-T001.** `feat: audit recorded formations and measure retained teams through five versus five`. [Procedure](docs/tutorials/teams.md#checking-qualification) and [results](docs/experiments/qualification.md). Both guarded workers completed after external power returned. `.venv-cpu/Scripts/python.exe -I -B tests/team/verify_formation.py` passed three checks. `ruff check .`, `ruff format --check src tests scripts/bench`, `mypy src/synapse`, `mypy --platform linux src/synapse`, `python -B scripts/check_protocol.py` and `python -B -m pytest -q --tb=short` passed before squad extension with 326 tests and 15 subtests. Squad tests added three passing cases. Initial 5v5 failed participation. Check a separate lane adapter on fresh panels. Browser and new evidence pending. No public data or push.

- **S030 follow-up · 2027-01-01 · Codex · feat/qualification-13-14 · P13-M02-T001 and P14-M02-T001.** `feat: verify scripted squad history and measure transfer on retired layouts` follows `24fa251`. [All screens, resources and reproduction](docs/experiments/qualification.md). `.venv/Scripts/python.exe -I -B scripts/bench/squad.py` passed both 200-game fixed panels and both 150-game historical panels for the scripted candidate. `.venv/Scripts/python.exe -I -B scripts/bench/layouts.py` and `--repeat` agreed on one pass and one failure. Two `.venv-cpu/Scripts/python.exe -I -B scripts/bench/qualification.py` runs with `OPENBLAS_NUM_THREADS=1` matched by manifest and all non-resource values. No remaining holds. `ruff check .` and `ruff format --check src tests scripts/bench` passed. `mypy src/synapse` and `mypy --platform linux src/synapse` passed on 153 sources. `python -B scripts/check_protocol.py` and `python -B -m pytest -q --tb=short` passed with 337 tests and 15 subtests. `python -B -W error tools/check_docs.py`, `python -B -W error -m unittest discover -s tools -p "test_*.py"` (21), `python -B -m pytest -q tests/integration/test_operations.py::test_checked_in_labels_agree_with_plan` and `python -B tools/check_public_tree.py --staged` passed. No changes to the console, prior models, main or remote branches. See J for the remaining independent study.

- **S031 · 2027-01-01 · Codex solo · feat/qualification-13-14 · P14-M02-T001.** `feat: evaluate five independent Mirage recordings with bounded replay intake` follows `1145695`. [Preparation, repeat and audit commands](docs/tutorials/transfer.md#independent-recordings) passed on the private host. Initial scoring omitted `--repeat`. Two verification executions agreed. `.venv-cpu/Scripts/python.exe -I -B tests/transfer/verify_independent.py` passed two checks. From `.venv/Scripts` executables at repository root, `ruff check .` and `ruff format --check src tests scripts/bench` passed (258 files), `mypy src/synapse` and `mypy --platform linux src/synapse` passed (156 sources each), `python -B scripts/check_protocol.py` passed and `python -B -m pytest -q --tb=short` passed 342 tests and 15 subtests in 33.70 s. `python -B -W error -m unittest discover -s tools -p "test_*.py"` passed 21 tests. `python -B -W error tools/check_docs.py` initially rejected a link to a configuration outside the documentation scan. Replaced it with the literal configuration path. Recheck passed 155 documents and 1,788 links with zero errors. No data published. Level 12 remains blocked.

- **S032 · 2027-01-01 · Codex solo · feat/qualification-13-14 · P14-M02-T001.** `feat: qualify objective-aware squads and display five independent Mirage matches` follows `c12c34d` and `3334e11`. The [experiment log](docs/experiments/qualification.md#objective-priority) records both controller revisions, development comparison, exact results, seeds and costs. Repeated `.venv/Scripts/python.exe -I -B scripts/bench/squad.py` for each revision, followed by `scripts/bench/layouts.py` and its `--repeat` check. Final panels won 42/50 and 38/50 with eight points lost each. Using the project venv, `ruff check .` and `ruff format --check src tests scripts/bench` passed (261 files), `mypy src/synapse` and `mypy --platform linux src/synapse` passed (158 sources), `python -B scripts/check_protocol.py` passed after reviewed regeneration with `--write`. `python -B -m pytest -q --tb=short` passed 346 tests and 15 subtests in 40.32 s. Frontend `npm run typecheck`, `npm run lint`, `npm test` (26 tests) and `npm run build` passed. Build reported a large bundle and existing icon directives. `python -B tests/ui/verify_transfer.py` passed on real evidence at five widths (320–1366 px) with empty, error and recovery cases. `python -B -W error -m unittest discover -s tools -p "test_*.py"` passed 21 tests. `python -B -W error tools/check_docs.py` passed. Private labels and screenshots remain ignored.

- **S033 · 2027-01-01 · Codex solo · feat/qualification-13-14 · P14-M02-T001.** `fix: resume deferred demo verification after console startup` follows `2c1b6c4`. Startup verification stopped at its time limit. Verified the affected copies under the worker gate, then reproduced automatic completion after restarting the idle live console. All three Transfer tabs worked. In the project venv `ruff check .`, `ruff format --check src tests scripts/bench`, `mypy src/synapse`, `mypy --platform linux src/synapse` and `python -B scripts/check_protocol.py` passed. `python -B -m pytest -q --tb=short` passed 348 tests and 15 subtests in 41.76 s. Frontend `npm run typecheck`, `npm run lint`, `npm test` (26 tests), `npm run build` and `python -B tests/ui/verify_transfer.py` passed including a transient 503 and manual recovery at five widths. `python -B -W error tools/check_docs.py` checked the handoff. No publication.

- **S034 · 2027-01-01 · Codex solo · feat/phase-15-qualification · P15-M01-T001 and P15-M02-T001.** `ae80d36` follows `89a51ab`. `docs: qualify the SYNAPSE v1.0.0 source release` records qualification. [Replication](docs/experiments/inference.md#five-match-replication) and [recovery](docs/development/readiness.md#recovery-drill-on-the-authorized-host) include commands and resource limits. `.venv-cpu/Scripts/python.exe -I -B tests/inference/verify_inference.py` passed 3 tests. `.venv/Scripts/python.exe -B tools/check_lock.py` and `python -B tests/ui/verify_training.py` and `python -B tests/ui/verify_transfer.py` passed. Single-branch clone ran `uv lock --check --offline`, `uv sync --locked --offline --group dev`, `synapse doctor`, `python -B tools/check_public_tree.py`, `python -B -W error tools/check_docs.py`, `python -B -W error -m unittest discover -s tools`, `python -B scripts/check_protocol.py`, `python -B scripts/prepare_console.py`, Ruff check and format, mypy for Windows and Linux, `python -B -m pytest -q --tb=short` (348 tests and 15 subtests in 42.49 s), `npm ci --offline --ignore-scripts --strict-peer-deps --no-audit --no-fund`, lint, typecheck, test and build, and `python -B tests/ui/verify_console.py`. All passed. No tracked changes. The history audit of 61 commits at `ae80d36` covered 1,254 distinct path and blob pairs with zero rejected entries. Transfer sources were already present. No additional download or model publication.

- **S034 publication · 2027-01-01 · Codex solo · feat/phase-15-qualification · P15-M02-T002.** `docs: record verified v1.0.0 publication and rollback` follows the immutable source tag `v1.0.0` at `8d8d701c706f7ea856adea3cbfc65f6bbc9ae7d9`, tree `9723ed570873e8515ca9c091d6353f8deb7c1de0`. A second audit covered 62 commits and 1,262 unique file versions. `python -B tools/check_public_tree.py` accepted 554 source files. After branch push [Documentation](https://github.com/sujal-suhaas/synapse/actions/runs/53120428190), [Environment](https://github.com/sujal-suhaas/synapse/actions/runs/53120428168) and [Frontend](https://github.com/sujal-suhaas/synapse/actions/runs/53120428208) passed on the exact commit. Published the authorized release via `gh release create v1.0.0` targeting the full SHA. Verified with `gh release view v1.0.0`, `git ls-remote origin`, `git rev-parse 'v1.0.0^{commit}'` and the GitHub ZIP and tar archive endpoints. Both formats matched all 554 Git paths and blob IDs. No additional assets. Release page and all six linked pages returned HTTP 200 without authentication. Main remained `e8e8713`. Repository public, no license selected. Roll back locally in a separate checkout of `89a51ab` as described in [readiness](docs/development/readiness.md#compatibility-and-rollback).
