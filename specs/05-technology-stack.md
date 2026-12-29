# 05 · Technology stack

[Index](README.md) · Proposed stack · no runtime installed by P0 · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Selection order

Choose a narrow stack per task. [Version and compatibility evidence](../docs/research/compatibility.md) records the registry snapshot and open checks. Recheck supported releases and security fixes at adoption. A listed candidate is neither a lock nor an installed dependency.

| Layer | First choice and reason | Boundary or alternative |
| --- | --- | --- |
| Host | Windows PowerShell and Git for setup, CPython 3.12 x64 for worker and tooling support | Validate architecture, launcher and package indexes on the actual host. Keep paths configurable. |
| Environment | uv with committed project lock and explicit CPU / accelerator profiles | Validate each profile from an empty environment. Record the chosen wheel source and exact versions. No global installs. |
| Data | demoparser2 as narrow adapter candidate, Awpy as comparison, Polars lazy scans, PyArrow interchange, Parquet with Zstandard | Benchmark both parsers against an authorized file. Use arrays only at the batch boundary. Test other codecs before changing. |
| Numeric | NumPy, simple formulae, then scikit-learn for a reference fit if useful | Keep the stationary and velocity controls independently testable without a deep learning stack. |
| Learning | PyTorch eager execution on CPU first, CUDA and AMP after probes | One implementation of each baseline. No trainer framework until measured need. |
| Interaction | Gymnasium contract, Stable-Baselines3 PPO, optional sb3-contrib recurrent comparison | Require compatible observation/action spaces. Custom training loop only after a documented library gap. |
| Vision | Scoped capture adapter, headless OpenCV for preprocessing, matched torchvision encoders | Defer model downloads, detectors and quantization until consent and profiling. |
| Service | FastAPI, typed Pydantic messages, same-origin WebSocket stream, SQLite through a small repository | Introduce SQLAlchemy only for demonstrated migration or query cost. One writer, explicit transactions. |
| Interface | React, TypeScript, Vite, CSS design tokens, Apache ECharts, Canvas for paths | Consider Tailwind and selected shadcn/ui primitives if accessible. Avoid a second chart stack. React Flow only for the inspector, WebGL only after profiling. |
| Metrics | psutil and optional NVML via nvidia-ml-py, durable job metrics | Unavailable sensors are normal. TensorBoard export is optional, never a second run registry. |
| Quality | pytest, Ruff, mypy, Vitest, Playwright | Standard-library documentation checks now. Add application checks with the code they exercise. |

## Adopted environment

P1-M02-T001 uses [CPython 3.12.16](https://www.python.org/downloads/release/python-31216/) and [uv 0.14.0](https://pypi.org/project/uv/0.14.0/) in a project-local environment. The base CLI requires no third-party runtime package. The development group adds pytest, Ruff and mypy. Use the [setup and lock procedure](../docs/tutorials/local-setup.md) and [CI checks](../.github/workflows/environment.yml). A successful base diagnostic only covers interpreter and arithmetic behavior.

P1-M02-T002 adds [separate Windows x64 CPU and CUDA profiles](../docs/benchmarks/qualification.md) with PyTorch 2.16.0, NumPy 2.6.0 and psutil 7.2.2. CUDA also uses nvidia-ml-py 13.620.70. Accelerator packages are optional, excluded from development CI and constrained to the reviewed indexes. Retest the independently derived control after a wheel, driver or adapter change.

P2 uses the development group for the local console. It includes FastAPI 0.170.1, Pydantic 2.14.4, Uvicorn 0.58.0, websockets 17.4 and psutil 7.2.2. The Windows environment includes NVML bindings. The loopback tests use actual connections to the same server as the launcher. [API notes](../docs/api/local-v1.md) describe the trusted browser pairing step.

## Reproduction contract

Commit the Python project and lock at P1 and a single frontend lock at P2. Record versions of the package manager, Python, Node, installed distributions, runtime, drivers, DB and schema. Choose a supported Node LTS satisfying tool peer constraints. Fail CI on lock drift, incompatible peers or unreviewed indexes. Avoid installing parsing, vision and RL groups for lighter tasks.

On a clean Windows environment test import, serialization round trip, one CPU step and, separately, a real GPU step after authorization. If a profile fails, preserve the previously working lock and isolate the conflicting group. See [Experiment management](24-experiment-management.md) and [GitHub workflow](31-github-workflow.md).
