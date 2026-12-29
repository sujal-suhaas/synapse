# How SYNAPSE fits together

These are design diagrams. [Component contracts](../architecture/boundaries.md) define the boundaries and [the delivery graph](../../IMPLEMENTATION_PLAN.md) tracks the work. All diagram labels describe proposed behavior.

## System architecture

```mermaid
flowchart TB
    Web[Command center] -->|Local session| API[Loopback API]
    CLI[Diagnostic CLI] --> Service[Application commands]
    API --> Service
    Service --> Coord[Coordinator and admission checks]
    Coord -->|One metadata writer| DB[(Local SQLite)]
    Coord -->|Lease and job ID| CPU[Import and simulation workers]
    Coord -->|Exclusive device lease| ML[Training or evaluation worker]
    CPU -->|Stage verified bytes| Store[(Local artifact store)]
    ML -->|Read manifest and stage checkpoints| Store
    Store -->|Verified references| Coord
    CPU -->|Progress and results| Coord
    ML -->|Heartbeats and metrics| Coord
    Host[Read-only host probes] --> Coord
    DB -->|Authorized snapshots and events| API
    API -->|Bounded updates| Web
    Docs[Versioned project files] -->|Sanitized projection| Service
```

The coordinator owns worker lifetime. Closing a browser discards its view and subscriptions. Ordinary jobs continue. Supervised personal capture stops on lost supervision. Durable state stays local. Only the coordinator can mark an artifact ready. A file with no committed reference is reconciled after a crash.

## Data flow and trust

```mermaid
flowchart TD
    A[Selected local source] --> B{Scope verified}
    B -->|No| Q[Blocked and reviewed]
    B -->|Yes| C[Bounded staging and checksum]
    C --> D{Unique and intact}
    D -->|Duplicate| L[Link existing content]
    D -->|Invalid| Q
    D -->|Yes| P[Versioned parser]
    P --> R[Privileged replay tables]
    R --> G[Group whole matches]
    G --> S[Freeze split assignments]
    S --> O[Past-only self-state builder]
    S --> Y[Separate target builder]
    S --> T[Sealed evaluation truth]
    O --> N[Train-only normalization]
    N --> M[Immutable manifests and shards]
    Y -->|Train and validation targets| M
    R -->|Explicit spectator view| V[Replay review]
    M -->|Observations only| F[Forecast]
    F -->|Commit outputs| E[Scorer and reveal]
    T -->|After selection| E
```

Group assignment precedes windowing. Normalization learns from training rows only. Later truth or hidden actors must never affect an earlier observation. The split digest, content lineage and grant are checked again before use.

## Learning pipeline

```mermaid
flowchart TD
    H[32 observed slots at 16 Hz] --> Z[Stationary]
    H --> C[Constant velocity]
    H --> L[Linear fit]
    H --> F[Feedforward]
    H --> G[Projection and GRU]
    Z --> V[Matched validation anchors]
    C --> V
    L --> V
    F --> V
    G --> V
    V --> K[Freeze model choices and predictions]
    K --> E[Sealed 0.5 second endpoint scores]
    E --> A[Error slices and report]
    A --> D{New evidence supports extension}
    D -->|No| N[Keep the simple reference]
    D -->|Yes| X[One declared ablation]
```

The reference set stays fixed through validation. A new hypothesis belongs to another experiment with its own evaluation plan.

## Learning through interaction

```mermaid
flowchart TD
    S[Original seeded simulation] --> B[Simulator demonstrations]
    B --> J[Cloning baseline]
    S --> P[PPO from scratch]
    J --> W[Cloning then PPO]
    P --> M[Independent scenario panel]
    J --> M
    W --> M
    M --> O[Frozen opponents and team trials]
```

The simulator comparison has its own action labels. A movement forecast is never treated as a ready-made controller. Transfer requires a separate compatibility check.

## Runtime agent loop

```mermaid
flowchart TD
    S[Private simulator state] --> M[Per-agent visibility mask]
    M --> H[Local observation history]
    H --> T[Tactical goal at 1 to 2 Hz]
    H --> P[Local waypoint at 4 to 8 Hz]
    T -->|Dated goal| P
    H --> C[Simulated action at 16 to 32 Hz]
    P -->|Expiring waypoint| C
    C --> V[Validate all actors together]
    V --> W[Fixed physics step]
    W --> S
    S --> R[Independent scoring and spectator replay]
```

The optional hierarchy is evaluated against a flat policy. Private state is exposed only to simulation and auditing. In a centralized-training experiment only a separate training critic may receive additional truth.

## Durable pause and reconnect

```mermaid
sequenceDiagram
    participant U as Browser
    participant A as Local API
    participant C as Coordinator
    participant W as Worker
    participant F as Artifact store
    U->>A: Pause with key<br/>and revision
    A->>C: Verify owner<br/>and state
    C->>C: Commit PAUSING
    C-->>A: Job revision
    A-->>U: PAUSING receipt
    C->>W: Pause after update
    Note over U,A: Tab may close here
    W->>F: Write and verify<br/>checkpoint
    W->>C: Digest and<br/>generation
    C->>C: Check file and<br/>worker state
    C->>C: Commit PAUSED<br/>and release lease
    U->>A: Reconnect
    A->>C: Read snapshot
    C-->>A: PAUSED with<br/>checkpoint ID
    A-->>U: Snapshot then<br/>new events
```

A receipt is not a completed pause. Commit the paused state, checkpoint reference and logical lease release in the same metadata transaction after the worker has relinquished execution. A lost worker enters reconciliation. See [job transitions](../../specs/22-backend-api.md).

## Contributor workflow

```mermaid
flowchart TD
    S[Read state and agent instructions] --> P[Review plan and relevant specs]
    P --> G[Inspect status history code and evidence]
    G --> O{Ownership and scope clear}
    O -->|No| B[Record block and preserve existing work]
    O -->|Yes| T[Record session task and branch]
    T --> I[Make one scoped change]
    I --> V[Run positive negative and recovery checks]
    V --> A{Acceptance evidence complete}
    A -->|No| F[Record evidence and investigate]
    F -->|New evidence| I
    F -->|External dependency| B
    A -->|Yes| D[Update specs plan documentation and ledger]
    D --> R[Review staged files and commit]
    R --> H[Verify history and leave exact handoff]
    B --> H
    H --> X[Stop at the authorized phase boundary]
```

Use [the agent procedure](../../AGENTS.md) when resuming. A blocked handoff must preserve partial work and identify the missing verification.
