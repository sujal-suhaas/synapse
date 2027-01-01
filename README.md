# SYNAPSE

**[v1.0.0 source release](docs/development/readiness.md)** · Windows local research console. Start with the [setup guide](docs/tutorials/command-center.md). Model weights and match recordings stay private. The Python and npm packages retain their internal development versions to preserve signed-off dependency inventories.

**Can two seconds of movement tell us where a player will be half a second later?**

SYNAPSE is a local research project about learning from authorized Counter-Strike 2 demonstrations and original simulations. The first experiment starts with a player moving across Mirage. Hide the next half-second. Mark where the player would end up by continuing at the same speed. Give a small neural network the same history. Then reveal the path and measure both misses.

[Try the pencil-and-paper example](docs/tutorials/first-prediction.md) · [Read the roadmap](ROADMAP.md) · [Follow the journal](docs/devlogs/README.md)

> **Phase 15 · [CPU inference](docs/experiments/inference.md).** Open **Evidence → Transfer → CPU inference** to compare two implementations of the same recorded forecasts. The [five-match replication](docs/experiments/inference.md#five-match-replication) found that faster prediction calls did not justify replacing the existing predictor.

> **Phase 14 · [Offline evaluation](docs/tutorials/transfer.md).** Open **Evidence → Transfer** to inspect five independent Mirage matches and compare 8 Hz and 4 Hz forecasts. The original pilot remains under **Sampling rate**. Review [unsupported comparisons](docs/research/transfer.md) and the [separate five-match evaluation](docs/experiments/independent.md). The [scripted squad](docs/experiments/qualification.md#objective-priority) passed both final simulator panels after earlier misses.

> **Phase 13 · [Teams](docs/tutorials/teams.md).** Open **Interaction → Teams → HLTV demos** for [recorded Mirage forecasts](docs/experiments/recorded-teams.md) and an anonymous 2v2 training replay. Private inputs are required. The [separate scripted qualification](docs/experiments/qualification.md) passed through 5v5 and three historical opponents. The first layout study missed one panel. A later controller passed on fresh layouts. The console retains the [earlier archive](docs/experiments/crosswind.md).

> **Phase 12 · [Computer vision](docs/tutorials/vision.md).** Open **Datasets → Vision** for private visual practice and the [generated comparison](docs/experiments/beacon.md). The selected model found the beacon on 128/128 held-out images. The private replay check exercised masked image reconstruction only.

> **Phase 11 · [Self-play arena](docs/tutorials/arena.md).** Open **Interaction → Self-play** to replay paired duels and inspect the promotion decision. G2 scored 55% against G1 with 88 draws in 100 matches. See the [full results](docs/experiments/meridian.md).

> **Phase 10 · [CPU policy study](docs/experiments/relay-policy.md).** Open **Interaction → Simulation → Policy study**. Cloning and warm starts each captured 20 of 32 goals per seed. Short PPO from scratch captured none. No curriculum level passed.

> **Phase 9 · [Original simulation](docs/tutorials/simulation.md).** Open **Interaction → Simulation** to follow a runner through Switchyard or Foundry. Compare a reactive controller with a courier, inspect limited sight, and save and verify a recording. No demo, game installation or trained model is needed.

> **Phase 8 · [Speed and movement](docs/experiments/behavior.md).** Compare independent and shared prediction heads with a speed specialist. Open **Experiments → Speed study** in a paired local console to inspect the private validation results. The [generated tests](tests/ml/verify_behavior.py) require no recordings.

> **Phase 7 · [Training command center](docs/tutorials/training.md).** Train a small CPU model, inspect measured layers, compare versions and reveal a validation endpoint. Generated motion works without recordings. The private pilot requires current training clearance.

> **Phase 6 · Movement forecasting.** The [private Mirage pilot](docs/experiments/mirage-pilot.md) supports three mathematical controls, a feedforward network and a GRU. [Run the comparison and inspect forecasts](docs/tutorials/forecasting.md) or play recorded tracks over an optional calibrated minimap. No recordings, private measurements, minimap files or weights ship in the repository.

## Why start with movement?

A player moving steadily down a clear route may be easy to predict. A player who stops, changes direction or turns a corner is harder. An average score can hide that difference. We want to see where each method helps, what information it used, what it cost on a consumer laptop and how it failed.

An accurate forecast answers a limited question about a recording. Learning to make decisions requires another experiment where actions change what happens next. The relay lab supplies an original world with fixed steps and scripted decisions. A learned controller remains future work.

## The first experiment

| Decision | Movement pilot |
| --- | --- |
| Evidence | Five independent, authorized professional Mirage match groups. A recording used for development can only join training or be excluded. |
| Input | 32 samples at 16 Hz in a trailing two-second window. Use audited self-motion and orientation only. |
| Target | Horizontal displacement to the recorded position exactly 500,000 microseconds later. |
| Partition | Three groups for training, one for validation and one sealed for testing. Group matches before creating overlapping sequences. |
| Methods | Stay still, continue at current velocity, fit a linear model, train a feedforward network and train a small gated recurrent unit (GRU). |
| Score | Distance between predicted and true endpoints in native world units. Report the mean, median, 90th percentile, error slices and resource costs. |

A single test match is enough to check the procedure. Broader claims need independent evidence. If constant velocity wins, the report will show that. See the [pilot protocol](docs/experiments/movement-protocol.md), [feature safeguards](specs/09-feature-engineering.md) and [evaluation rules](specs/29-evaluation-metrics.md).

## Proposed architecture

```mermaid
flowchart TD
    UI[Command center] <-->|Local session| API[Loopback API]
    API --> Jobs[Durable coordinator]
    Jobs --> Catalog[(SQLite catalog)]
    Jobs --> CPU[Import and simulation workers]
    Jobs --> GPU[Training and evaluation workers]
    CPU --> Files[(Local artifact store)]
    Files --> GPU
    GPU -->|Checkpoints and reports| Files
    CPU -->|Progress| Jobs
    GPU -->|Metrics| Jobs
```

In the proposed design, one local application will coordinate separate processes so a job can keep running when its browser closes. Training will resume only from a verified checkpoint after checking the artifact, data version and next sample. A supervised recording must stop if consent or supervision is lost.

The learning pipeline separates complete replay evidence, the player's permitted observations, training targets and sealed evaluation truth. The planned command center lets a learner inspect one forecast without exposing the answer beforehand. Its layer inspector will show measured shapes and distributions. Its training controls will show requested and effective settings, checkpoint state and resource warnings.

Explore [system and learning diagrams](docs/diagrams/README.md), [the fifteen workspaces](docs/architecture/command-center.md), [implemented operations](docs/api/local-v1.md) and [the data model](docs/architecture/data-model.md). The wireframes are design studies. Private workspace views stay local.

## Quick start for this checkout

The default branch contains the foundation. For a checkout with the hardware tools, console and demo registry, run these commands from the directory where you want to keep the project.

```powershell
git clone --branch v1.0.0 --single-branch https://github.com/sujal-suhaas/synapse.git
Set-Location synapse
```

To check the documentation locally, use Git and Python 3.12 from the repository root. The checks use the Python standard library. No package installation, game client, GPU or network connection is needed to run them.

```powershell
python tools/check_docs.py
python -m unittest discover -s tools -p "test_*.py"
```

The first command checks structure, links, specification coverage, task dependencies and graph agreement. The second exercises the validator with synthetic cases. See [what the checks cover](docs/development/checks.md) and [how to resolve a failure](docs/troubleshooting/README.md). For a new coding session, read [state.md](state.md) first, then [AGENTS.md](AGENTS.md).

### Use the browser console

Follow [the Windows walkthrough](docs/tutorials/command-center.md) to build the local client and pair with the terminal. Start a quick CPU check, pause at a saved boundary, then close and reopen the tab. [The worker](docs/tutorials/job-recovery.md) owns the job independently of the browser. No tensor installation or game client is required.

For [local demo intake](docs/tutorials/demo-intake.md), put approved DEM or ZIP copies under `demos/inbox`. In **Datasets**, register a source and review the private permission record. Preview entries and space, confirm a selection and follow it in **Intake queue**. **Registry** shows the verified size, checksum, header fields, missing metadata and provenance. A fresh checkout starts empty.

Open [Hardware](docs/tutorials/command-center.md#inspect-the-same-moment-across-counters) to inspect CPU and selected GPU activity at a specific time. [Storage and Project](docs/tutorials/command-center.md#check-capacity-and-project-status) show space after reservations, planned work and the source revision. Missing counters carry an explanation. A driver warning can pause a job even after the tab closes.

The [Windows console test](docs/benchmarks/phase-2.md) measured 900 keyboard actions with a worker active. The slowest 95th percentile was **38.7 ms** across two laptop sizes. A separate [recovery test](docs/devlogs/004-command-center.md) dropped the response after a start request and verified that a retry created no duplicate job. See [troubleshooting](docs/troubleshooting/README.md) if a job waits or the browser disconnects.

### Check the local hardware

On a trusted Windows checkout run `powershell -NoProfile -File scripts/inspect-host.ps1`. The JSON lists device aliases, memory and storage in bytes, available tools, and unavailable readings. Keep snapshots private. The [inventory guide](docs/benchmarks/host-inventory.md) explains how to select an adapter and interpret discrepancies.

Follow [local setup](docs/tutorials/local-setup.md) to choose the project volume and check the 300 GB plan. The [first hardware journal entry](docs/devlogs/001-inventory.md) explains why two memory readings disagreed and how concurrent storage requests are handled.

With a reviewed local selection, 64-bit Python 3.12+ and uv on Windows, install the isolated [development tools](docs/tutorials/local-setup.md#provision-the-development-tools) and check the CPU path.

```powershell
python -B -m src.synapse.core.provision dev
.\.venv\Scripts\synapse.exe doctor
```

The base CLI runs offline after setup. Use `--help` to see commands. The [optional CPU and CUDA profiles](docs/tutorials/local-setup.md#optional-tensor-profiles) passed a [15-value arithmetic and gradient check](docs/benchmarks/qualification.md) on the target laptop. No trained weights or private data are needed.

## What the laptop measured

On a fixed synthetic 32-step workload at batch 32, the RTX 3050 Laptop GPU averaged **8,212 sequences/s** across two short runs. The Ryzen 5 7235HS averaged **2,377 sequences/s** using one intra-op thread.

Over [ten minutes](docs/benchmarks/phase-1.md#ten-minutes-at-batch-32), the GPU averaged **7,994 sequences/s** and peaked at **72 °C**. These measurements cover forward and backward computation on resident inputs. A training pipeline would also have to read data, update parameters and write checkpoints.

![CPU and CUDA throughput for four synthetic batch sizes](docs/benchmarks/throughput.svg)

[View exact measurements and limitations](docs/benchmarks/phase-1.md) · [Reproduce the benchmark](docs/tutorials/local-setup.md#reproduce-the-synthetic-workload)

## Preparing data and running training

The [source checklist](docs/tutorials/source-review.md) separates intake, analysis, training and disclosure. Keep demos, private recordings, consent records, credentials and weights out of Git. [HLTV’s terms, §§3.3–3.7](https://www.hltv.org/terms) restrict automated access and reserve data-mining rights. Do not use material from that source for this project without applicable written permission. The owner confirmed separate private preparation, training and evaluation permissions for this cohort.

See [local replay preparation](docs/tutorials/local-replays.md), [private dataset verification](docs/tutorials/private-pilot.md) and [the frozen movement protocol](docs/experiments/phase-6.md) for the steps between intake and scoring.

## Target laptop and tools

The Windows 11 target has a Ryzen 5 7235HS, an RTX 3050 Laptop GPU with 6 GiB VRAM and 24 GiB RAM. The [first snapshot](docs/benchmarks/host-inventory.md) found 356.7 GB free on the project volume. The initial storage plan allocates 225 GB for growth and keeps 75 GB free. See [capacity calculations](docs/research/laptop-budget.md).

The console uses Python, SQLite, FastAPI and a React/TypeScript interface. PyTorch runs in separate optional profiles for diagnostics and training. The pilot uses Polars and Parquet. The optional demoparser2 and Awpy probes run offline after setup. The simulator offers an optional Gymnasium adapter. Later phases may add PPO and a lightweight vision encoder. The aim is local training with no required paid API or cloud compute. [Compatibility notes](docs/research/compatibility.md) explain what package metadata can and cannot establish.

## Development path

| Stage | What a user should be able to do |
| --- | --- |
| P0 | Review the plan, assumptions and tests. |
| P1–P2 | Inspect this laptop and operate a background job. |
| P3 | Review sources, import eligible files and inspect duplicate results. |
| P4–P5 | Review a parsed replay and inspect a frozen dataset. |
| P6–P8 | Compare forecasts, explore a model and test another reliable behavior. |
| P9–P11 | Observe an original simulation, reinforcement learning and self-play. |
| P12–P15 | Study consenting visual inputs, team play, transfer and reproducible releases. |

For milestone gates see the [roadmap](ROADMAP.md). For stable task IDs, required hardware, dependencies and acceptance tests use the [implementation plan](IMPLEMENTATION_PLAN.md).

## Repository guide

- [Specifications](specs/README.md) cover the 36 topics from goals to session handoff.
- [Research](docs/research/README.md), [decisions](docs/decisions/README.md) and [risks](specs/33-risk-assessment.md) explain why a choice can change.
- [Development journal](docs/devlogs/README.md) and [changelog](CHANGELOG.md) track what actually happened.
- [Documentation tools](tools/check_docs.py) and [contributor checks](docs/development/checks.md) support local review.
- [Original brief](MASTER_PROMPT.md) preserves the initial request. [Project state](state.md) describes current work and unresolved decisions.

## Responsible use and contributions

Work only with authorized offline evidence, controlled private research and original simulations. No live competitive automation, game control, protection bypass, memory access, injection or packet manipulation. The project includes no commercial map artwork or third-party replay data. See [security and privacy](SECURITY.md).

Readers can help by reviewing timing assumptions, proposing reproducible counterexamples and improving documentation. Follow [CONTRIBUTING.md](CONTRIBUTING.md) and the [code of conduct](CODE_OF_CONDUCT.md). Never attach private data to an issue.

The research notes credit the authors of [prior movement and imitation studies](docs/research/learning-from-trajectories.md) and the maintainers of [the replay tools](docs/research/demos-and-rights.md). SYNAPSE is independent of Valve, tournament organizers and data providers.

**License.** The owner has chosen to publish this repository without a software license for now. Third-party rights remain separate.
