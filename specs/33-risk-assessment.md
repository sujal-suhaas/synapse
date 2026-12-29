# 33 · Risk assessment

[Index](README.md) · Initial risk register · 2026-12-28 · [Delivery plan](../IMPLEMENTATION_PLAN.md)

Ratings are qualitative planning judgments. H, M and L mean high, medium and low. A gate identifies the earliest affected activity. See [research priorities](../docs/research/README.md). The assigned role reviews each trigger before advancing and records evidence in the ledger.

| ID | Likelihood / impact | Owner and gate | Trigger | Mitigation and fallback |
| --- | --- | --- | --- | --- |
| K01 | H/H | Data steward · P3 | Missing permission, changed terms or removed dataset | Block ingestion or use. Obtain written clearance or separately authorized examples. Synthetic tests cannot establish professional performance. |
| K02 | H/H | Parser · P4 | Signature passes but timing, fields or build differ | Audit one reference round, compare adapters, pin build profile, quarantine unsupported intervals. |
| K03 | H/H | Data science · P5 | Same match in two splits, later state changes earlier features | Freeze groups first, allowlist observations, mutation tests. Invalidate affected results and rebuild from raw evidence. |
| K04 | H/H | Research · P6 | Too few independent matches or simple velocity wins | Publish pilot limits, investigate error slices, avoid scaling complexity without support. |
| K05 | M/H | Platform · P1 | Memory pressure, unavailable CUDA or sustained slowdown | CPU controls, small batches, bounded backoff, thermal stop and benchmark before growth. |
| K06 | M/H | Storage · P1 | Staging plus final bytes threaten reserve | Reserve worst case, bound ingestion and preview safe cleanup. Pause growth. |
| K07 | M/H | Coordinator · P2 | Lost worker, duplicate receipt, corrupt checkpoint or stale lease | Fence attempts, verify recovery points, simulate hard interruption and preserve prior verified state. |
| K08 | M/H | Privacy · P2 | Local endpoint exposed, untrusted payload or unintended capture | Reject origins, constrain handles, redact output, disable capture on uncertainty and review incident. |
| K09 | M/M | UI · P2 | Stale telemetry appears live or charts block controls | Explicit freshness, bounded series, snapshot recovery, keyboard and loaded latency tests. |
| K10 | H/H | RL · P10 | Reward rises while task success falls | Inspect event attribution, remove shaping, audit loops, retain independent scenarios. |
| K11 | H/M | League · P11 | Cycling, collapse or forgotten prior skills | Historical panels, diversity traces, promotion block, rollback and rehearsal. |
| K12 | H/H | Vision · P12 | Frame drift, overlay leak or loss of consent | Reject affected sessions, audit alignment, halt downstream reuse and keep structured track. |
| K13 | H/H | Transfer · P14 | Different units, actions, legal scope or unseen domains | Report incompatibility, keep offline comparison and use original-simulator controls only. |
| K14 | M/M | Maintainers · P0 onward | Dependency drift, abandoned session, asset or license uncertainty | Lock by stage, maintain handoff and decisions, require publication review. |
| K15 | M/H | Database · P2 | Migration fails or unsupported journal build | Version gate, verified snapshot, rollback journal and restore drill. |

A high-impact unresolved trigger blocks the affected operation. Continue independent safe work. Log the observed condition, evidence, temporary workaround, owner and retest criterion. Revisit at each phase, new source, hardware change or major dependency update.
