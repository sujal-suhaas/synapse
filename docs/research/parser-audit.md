# Phase 4 reader audit

**2026-12-30 · P4-M01-T001 · Initial generated trial** · No recording was opened for this trial. The subsequent [private comparison](../experiments/mirage-pilot.md) supports [ADR-013](../decisions/ADR-013-private-pilot.md).

## Reproduce on Windows x64

Use the [locked development profile](../tutorials/local-setup.md) with an idle workspace. The first command needs approval for local native packages. It creates missing environments under `.runtime/install/parsers` with pinned Windows CPython 3.12 wheel hashes in `configs/parsers`. An existing profile must already match its lock. Run the second command for a repeat from cache.

```powershell
.\.venv\Scripts\python.exe -B scripts/check_parsers.py --install
.\.venv\Scripts\python.exe -B scripts/check_parsers.py --offline
```

[The launcher](../../scripts/check_parsers.py) accepts no demo path. It checks both dependency sets, takes the owner and worker locks and runs one isolated interpreter at a time. The install requests 3,000,000,000 dependency bytes. The probe reserves 32 MiB temporary space. The parent checks the 30 s timeout, 512 MiB working set ceiling and host headroom by polling. These are sampled safeguards. The processes are local native code with user privileges.

## What the readers saw

The [78-byte fixture](../../src/synapse/parsing/adapters/probe.py) is deterministic. It encodes a PBDEMS2 header, sync at zero, stop at tick 64 and file information. It has no class or entity stream. See the [frame layout](https://cs2.samh.dev/format/frames) and [message definitions](https://github.com/SteamTracking/Protobufs/blob/master/csgo/demo.proto). Values below are observations for this input only.

| Requested evidence | [Awpy 3.7.0](https://pypi.org/project/awpy/3.7.0/) | [demoparser2 0.42.2](https://pypi.org/project/demoparser2/0.42.2/) |
| --- | --- | --- |
| Map and game directory | de_grid, csgo | de_grid, csgo |
| Build number | 10001 | Missing |
| Patch version | Missing | 14000, converted to integer |
| Playback ticks and seconds | 64 and 1.0 | Missing |
| X, Y, Z | Missing serializers | Missing class mapper |

The two common header values agree. The independent [envelope reader](../../src/synapse/acquisition/header.py) also reports the intended map, build and patch. Both position requests failed as expected. There are no comparable positions, events, roster rows or round boundaries. A playback duration and final tick alone cannot establish a stable clock.

## Measurements

Windows 11 x64, Ryzen 5 7235HS, 24 GiB, CPython 3.12.16, uv 0.14.0. Fixed order as shown, after compatibility probes. First pass used the installed environments. The repeat used fresh offline installs, reusing the pinned interpreter and package cache in a disposable workspace. No random sampling or seed.

| Pass | Reader | Wall ns | Child CPU ns | Sampled peak RSS bytes |
| --- | --- | ---: | ---: | ---: |
| Installed | Awpy | 1,759,816,700 | 1,453,125,000 | 62,455,808 |
| Installed | demoparser2 | 281,993,000 | 140,625,000 | 25,165,824 |
| Offline repeat | Awpy | 1,655,800,500 | 1,437,500,000 | 60,264,448 |
| Offline repeat | demoparser2 | 294,842,900 | 171,875,000 | 26,017,792 |

Wall time includes startup, imports, the negative request and exit. Child CPU is sampled before printing. Process-tree RSS is sampled roughly every 10 ms and can miss peaks. Each child wrote and rechecked one temporary 78-byte file. No replay tables were created. Managed dependency usage changed from 4,589,656,802 to 4,940,462,828 bytes within the 15 GB budget. These observations do not measure real parse throughput.

## Next evidence

[Generated tests](../../tests/parsing/test_audit.py) check an affine clock within a single segment using integer microseconds, exact rational interpolation and nearest-even rounding of elapsed time. At least one interior anchor must agree with the endpoint fit within an explicit tolerance. Split pauses and resets, reject extrapolation and retain the native tick. Compare sample keys by tick and alias, event keys by tick and ordinal. Missing positions stay outside the distance denominator. The reported maximum discrepancy is absent without common evidence.

Before choosing a profile, obtain a separately cleared recording, validate the exact [origin and reviews](../../src/synapse/parsing/access.py) and recheck before publication. Compare identical columns and events on that build. Independently annotate a round, including identities, side or life changes, clock anchors, simultaneous events and positions. Record units, masks, disagreement, bytes and resource limits privately. Follow [specification 07](../../specs/07-demo-parsing.md).
