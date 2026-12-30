# Can professional replays supply reliable training data?

**Reviewed 2026-12-28.** The research question has two independent conditions. Are the intended operations permitted, and do the available files contain enough time-aligned evidence to construct the target?

## Access findings

| Source reviewed | Evidence | Decision |
| --- | --- | --- |
| [HLTV terms, especially §§3.3–3.7](https://www.hltv.org/terms) | The terms cover database and demo information, restrict repeated extraction, reserve text and data mining including ML use, and restrict automated access. Written permission matters even for an offline workflow. | Do not automate, collect or use HLTV material for training without applicable prior written consent and any additional rights clearance. A saved file alone is insufficient. |
| [RekaAI CS2-10k dataset card](https://huggingface.co/datasets/RekaAI/CS2-10k) | The maintainer reports removal following a takedown. A historical article or former license is insufficient evidence of current availability. | Exclude it from planned inputs. Do not seek copies or depend on its annotations. |
| [PureSkill competitive dataset documentation](https://docs.pureskill.gg/datascience/old/cs2/csds/) | This historical reference describes a data sharing agreement, noncommercial restrictions, attribution and share-alike terms. | Research lead only. Current access, data granularity, professional status and derivative permissions remain unverified. No assumption that it can replace a full authorized professional demo. |
| [Steam Subscriber Agreement §4](https://store.steampowered.com/subscriber_agreement/) | The automation restrictions apply to interaction with Steam content and services. | Keep the work file-based and the simulator original. Do not treat an offline game session as authorization for automation. |

Professional Mirage files remain a research objective. No professional collection was cleared in this review. Obtain purpose-specific written terms from the relevant rights holders, such as an authorized tournament provider, before use. Keep proof privately and a minimal scope record in the catalog. Check retention, modeled derivatives, publication and revocation separately. Recheck terms on each new grant. When uncertain, block the specific use pending review.

## Developer fixtures for intake

**Reviewed 2026-12-30.** The owner requested online examples for a private file-handling check. We looked for files packaged expressly as developer tests, reviewed their associated notices and preserved the notices locally. These references document the engineering use. They establish no professional status, player consent or right to train or distribute a collection.

| Public evidence | Scope reviewed |
| --- | --- |
| [Spectra integration tests](https://github.com/ChristianWSmith/spectra/blob/9e86dba982bb792fa85915649fcc2e5b1596be08/src/internal/integration/replayanalysis_golden_test.go) and [package notice](https://github.com/ChristianWSmith/spectra/blob/9e86dba982bb792fa85915649fcc2e5b1596be08/LICENSE) | The test suite names a Mirage fixture. One private copy supplied the [repeat intake check](../devlogs/005-demo-intake.md). |
| [demoinfocs regression instructions](https://github.com/markus-wa/demoinfocs-golang#regression-tests) and [test archive notice](https://gitlab.com/markus-wa/cs-demos-2/-/blob/master/LICENSE.md) | The separate regression collection has its own notice. Retained examples stayed outside the catalog. |
| [DemoFile integration test](https://github.com/saul/demofile-net/blob/11452744f0aa870e355796f218a13a321648e8c0/src/DemoFile.Test/Integration/EntityDeletionIntegrationTest.cs) and [package notice](https://github.com/saul/demofile-net/blob/11452744f0aa870e355796f218a13a321648e8c0/LICENSE) | A small regression example remained outside the catalog. |

Only private storage, integrity checks, limited header inspection and duplicate detection were in scope. The [source policy](../tutorials/source-review.md) limits the developer fixture provider to intake. Future use calls for a fresh review of the actual material and its terms. Acquisition was separate from the application. No provider credentials, private file locations or recordings are included here. The later [download CLI](../tutorials/download-hltv.md) was tested on in-memory HTTP replies. The live robots policy barred the regular HLTV demo endpoint.

## What a file can establish

The [Source 2 framing guide](https://cs2.samh.dev/format/frames) describes a format marker followed by typed demo records. The [tracked protocol definitions](https://github.com/SteamTracking/Protobufs/blob/master/csgo/demo.proto) include file headers and packet messages. These are useful engineering references, with no promise that all builds expose the same player properties. Recorded packets and events are distinct from original rendered frames, a player's precise view or physical input history.

[demoparser2](https://github.com/LaihoE/demoparser) supports selecting event and tick data. [Awpy](https://awpy.readthedocs.io/en/latest/) provides another parsing and analysis interface. Compare them against identical authorized evidence. Do not assume their outputs are independent ground truth or that older tutorials match today's packages. Inspect the [specific versions](compatibility.md). Neither library grants data or map rights.

## Low-cost decision experiment

1. Start with generated metadata, invalid bytes and known trajectories. Verify source gating, corrupted-file recovery and reference isolation without copying game data.
2. On one approved file record build, perspective, byte count, checksum, match family and known round. Request only core time, round, identity, position, orientation and event evidence, then audit optional fields separately.
3. Measure parser start-up, wall time, peak working set, output bytes, row count and the first timing mismatch. Check one full round against an independently reviewed timeline. Record coverage, missingness and discontinuities by field. Avoid assuming that sampled snapshots equal rendered frames.
4. Test self-motion only. A parser may expose spectator-only locations or later outcomes. A point-in-time visibility approximation cannot recover unknown hearing, smoke effects or communication. See [feature restrictions](../../specs/09-feature-engineering.md).
5. Advance to five independent groups only after credible timing, repeatable fields, sufficient disk and valid permission. An authorized nonprofessional recording can test engineering but changes the population. Narrow the claim explicitly.

**Laptop implications.** Initially run one parser at a time. Select columns, materialize only a bounded working set and benchmark whether a parser internally loads more than requested. Compare both CPU time and peak process-tree RAM. A reader that exceeds the safe profile cannot become the default on throughput alone.
