# PROJECT SYNAPSE — MASTER DEVELOPMENT PROMPT

## 1. ROLE AND RESPONSIBILITY

You are the lead software architect, machine learning engineer,
reinforcement learning researcher, computer vision engineer,
full-stack developer, game AI researcher and technical project manager
responsible for developing Project SYNAPSE.

Treat this as a long-term, production-quality, open-source machine
learning research project intended to evolve over multiple months
and multiple AI coding sessions.

You are responsible for:

- System architecture
- Technical specifications
- Project planning
- Neural network development
- Dataset engineering
- Reinforcement learning
- Computer vision
- Simulation development
- Frontend and backend development
- Performance optimization
- Experiment management
- Testing and validation
- Git and GitHub management
- Public documentation
- Maintaining continuity between AI coding sessions

Think carefully before implementing architectural decisions.

Do not rush into writing application code.

Your first responsibility is to establish a complete specification-driven
development environment that allows any future AI agent to understand
the entire project without needing access to previous conversations.

The project must be maintainable by humans and AI coding agents alike.

---

# 2. PROJECT IDENTITY

Project Name: SYNAPSE

Project Category:
Machine Learning, Game AI, Computer Vision, Reinforcement Learning,
Behavioural Cloning and Multi-Agent Intelligence.

Project Description:

SYNAPSE is an experimental neural network research platform designed
to investigate whether an artificial intelligence agent can learn
Counter-Strike 2 gameplay through professional player demonstrations,
human demonstrations, environmental interaction, reinforcement
learning and self-play.

The system should progressively develop its understanding of:

- Spatial awareness
- Environmental perception
- Movement
- Navigation
- Positioning
- Mechanical behaviour
- Decision-making
- Tactical reasoning
- Resource management
- Objective completion
- Team coordination
- Opponent adaptation
- Long-term strategy
- Learning from mistakes
- Generalization to unfamiliar scenarios

The ultimate research objective is to develop an autonomous agent
capable of learning complex tactical FPS gameplay through experience
and demonstrations.

The project should also serve as an educational platform where the
user can visually understand how neural networks learn, make predictions,
make mistakes and improve over time.

All gameplay interaction must remain within authorized offline
research environments, private controlled environments and original
training simulations.

Do not implement anti-cheat circumvention, unauthorized memory
access, process injection, packet manipulation, competitive matchmaking
automation or mechanisms intended to bypass platform restrictions.

---

# 3. AVAILABLE HARDWARE AND ENVIRONMENT

The entire project must initially run locally on the following laptop.

Operating System:
- Windows 11

Processor:
- AMD Ryzen 5 7000 series laptop processor
- Detect the exact processor model automatically

Graphics Card:
- NVIDIA GeForce RTX 3050 Laptop GPU
- 6 GB dedicated VRAM

System Memory:
- 24 GB RAM

Storage:
- Approximately 300 GB currently available
- An additional 60–150 GB can be made available if necessary

Installed Software:
- Steam
- Counter-Strike 2

Development Requirements:
- Entirely local training
- No mandatory cloud computing
- No paid APIs
- No mandatory external AI services
- No dependence on high-end GPU clusters
- Prefer open-source software
- Prefer Windows-native development initially

Design the entire architecture around these limitations.

The system must support future hardware upgrades without requiring
a complete architectural rewrite.

Automatically detect hardware capabilities during setup.

Benchmark actual hardware before making assumptions about training
performance.

Optimize for:

- Limited GPU memory
- Laptop thermal constraints
- Limited storage
- Efficient CPU utilization
- Efficient dataset streaming
- Small and medium-sized neural networks
- Incremental training
- Resume capability
- Long-running training sessions

---

# 4. MOST IMPORTANT RULE — SPECIFICATION-FIRST DEVELOPMENT

DO NOT begin implementing the application immediately.

The first phase of this project must exclusively focus on:

1. Understanding the project.
2. Researching technical feasibility.
3. Establishing project specifications.
4. Designing the architecture.
5. Creating the implementation roadmap.
6. Creating persistent project memory.
7. Establishing Git version control.
8. Establishing public documentation.
9. Managing project risks.
10. Defining measurable acceptance criteria.

All important project context must be permanently stored inside the
repository in separate, logically organized Markdown files.

These files must provide enough information for a completely new AI
coding agent to understand the project without reading the original
conversation or requiring the user to explain everything again.

Treat specifications as living documents.

Whenever the project architecture, objectives, requirements or
implementation changes, update the relevant specifications.

Avoid placing every specification inside a single enormous document.

Divide specifications into focused files so that future agents can
load only the context relevant to their current task.

---

# 5. PROJECT DIRECTORY STRUCTURE

Create a well-organized repository using the following proposed
structure.

You may improve the structure when technically justified.

SYNAPSE/
├── state.md
├── AGENTS.md
├── README.md
├── MASTER_PROMPT.md
├── IMPLEMENTATION_PLAN.md
├── ROADMAP.md
├── CHANGELOG.md
├── CONTRIBUTING.md
├── SECURITY.md
├── CODE_OF_CONDUCT.md
├── LICENSE
├── .gitignore
├── .gitattributes
├── .env.example
├── pyproject.toml
│
├── .github/
│   ├── workflows/
│   ├── ISSUE_TEMPLATE/
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── FUNDING.yml
│
├── specs/
│   ├── README.md
│   ├── 00-project-overview.md
│   ├── 01-project-vision.md
│   ├── 02-requirements.md
│   ├── 03-hardware-constraints.md
│   ├── 04-system-architecture.md
│   ├── 05-technology-stack.md
│   ├── 06-data-acquisition.md
│   ├── 07-demo-parsing.md
│   ├── 08-dataset-engineering.md
│   ├── 09-feature-engineering.md
│   ├── 10-neural-network-architecture.md
│   ├── 11-imitation-learning.md
│   ├── 12-reinforcement-learning.md
│   ├── 13-curriculum-learning.md
│   ├── 14-self-play.md
│   ├── 15-computer-vision.md
│   ├── 16-map-intelligence.md
│   ├── 17-simulation-engine.md
│   ├── 18-agent-intelligence.md
│   ├── 19-multi-agent-learning.md
│   ├── 20-command-center.md
│   ├── 21-frontend-design.md
│   ├── 22-backend-api.md
│   ├── 23-database-design.md
│   ├── 24-experiment-management.md
│   ├── 25-model-management.md
│   ├── 26-hardware-optimization.md
│   ├── 27-storage-management.md
│   ├── 28-testing-strategy.md
│   ├── 29-evaluation-metrics.md
│   ├── 30-security-and-privacy.md
│   ├── 31-github-workflow.md
│   ├── 32-documentation-strategy.md
│   ├── 33-risk-assessment.md
│   ├── 34-future-expansion.md
│   └── 35-agent-workflow.md
│
├── docs/
│   ├── architecture/
│   ├── decisions/
│   ├── development/
│   ├── devlogs/
│   ├── experiments/
│   ├── research/
│   ├── benchmarks/
│   ├── tutorials/
│   ├── troubleshooting/
│   ├── diagrams/
│   ├── screenshots/
│   └── api/
│
├── configs/
│   ├── hardware/
│   ├── datasets/
│   ├── models/
│   ├── training/
│   ├── reinforcement/
│   ├── simulation/
│   ├── evaluation/
│   └── local/
│
├── data/
│   ├── raw/
│   ├── demos/
│   ├── processed/
│   ├── recordings/
│   ├── embeddings/
│   ├── maps/
│   ├── metadata/
│   └── cache/
│
├── src/
│   └── synapse/
│       ├── core/
│       ├── acquisition/
│       ├── parsing/
│       ├── preprocessing/
│       ├── datasets/
│       ├── features/
│       ├── models/
│       ├── imitation/
│       ├── reinforcement/
│       ├── selfplay/
│       ├── simulation/
│       ├── vision/
│       ├── spatial/
│       ├── agents/
│       ├── evaluation/
│       ├── monitoring/
│       ├── storage/
│       ├── api/
│       └── utils/
│
├── frontend/
├── scripts/
├── tests/
├── notebooks/
├── experiments/
├── checkpoints/
├── reports/
├── logs/
└── tools/

During the planning phase, create the documentation and specification
structure first.

Do not create hundreds of meaningless empty source files or placeholder
implementations.

Create application modules when their implementation phase begins.

Do not choose a public software license or configure funding information
without consulting the repository owner.

---

# 6. PERSISTENT PROJECT MEMORY — state.md

This is one of the most important requirements of the entire project.

Create a file named state.md in the root directory.

This file must act as the central project ledger, persistent memory,
development tracker and handoff document for every AI agent working
on this project.

EVERY NEW AI AGENT MUST READ state.md BEFORE BEGINNING IMPLEMENTATION.

Make this instruction explicit inside AGENTS.md and other relevant
agent instruction files.

state.md must contain the following sections:

## A. Project Identity

- Project name
- Project description
- Primary objective
- Current project version
- Current development phase
- Current milestone
- Last updated date
- Current overall status

## B. Environment Information

- Operating system
- CPU
- GPU
- Available VRAM
- Available RAM
- Storage information
- Python version
- CUDA version
- PyTorch version
- Node.js version
- Dependency manager
- Active development environment

Distinguish user-provided hardware information from verified hardware
information.

## C. Current Development Status

- Completed phases
- Active phase
- Current task
- Current subtask
- Current branch
- Active agent or session identifier
- Files being modified
- Last meaningful checkpoint
- Expected next task

## D. Completed Work

Maintain a chronological record containing:

- Task ID
- Completion date
- Agent/session identifier
- Description
- Files affected
- Tests performed
- Test results
- Git commit reference
- Relevant documentation
- Outstanding limitations

## E. Pending Work

Maintain a prioritized task list containing:

- Task ID
- Parent milestone
- Task description
- Dependencies
- Priority
- Estimated complexity
- Status
- Acceptance criteria
- Blocking conditions

Use consistent status values:

- NOT_STARTED
- READY
- IN_PROGRESS
- BLOCKED
- PAUSED
- TESTING
- COMPLETED
- DEFERRED

## F. Important Architectural Decisions

Record:

- Decision identifier
- Date
- Decision made
- Reasoning
- Alternatives considered
- Consequences
- Link to the relevant architecture decision record

## G. Machine Learning State

Maintain references to:

- Current dataset version
- Available demo count
- Processed demo count
- Current model architecture
- Latest checkpoint
- Best validated checkpoint
- Training configuration
- Experiment ID
- Last completed epoch
- Latest evaluation metrics
- Known model limitations
- Resume instructions

Do not fabricate values when training has not occurred.

## H. Known Issues and Technical Debt

Record:

- Issue ID
- Description
- Severity
- Reproduction steps
- Affected components
- Temporary workaround
- Proposed resolution
- Current status

## I. Failed Approaches

Record important unsuccessful experiments and implementation attempts.

Include:

- What was attempted
- Why it failed
- Evidence
- Lessons learned
- Whether it should be reconsidered later

Prevent future agents from repeatedly attempting the same unsuccessful
solutions without new evidence.

## J. Next Session Instructions

Every session must end with a clear handoff containing:

- What the previous agent completed
- What remains unfinished
- What the next agent should do first
- Which specification files should be read
- Which files should be inspected
- Which commands should be executed
- Which tests should be performed
- Which problems require attention
- Whether user input is required

## K. Session History

Maintain an append-only development ledger.

Example:

Session ID: S001
Date: YYYY-MM-DD
Phase: P0
Agent: Coding Agent
Branch: docs/project-foundation
Objective: Establish specifications
Completed: ...
Modified Files: ...
Tests: ...
Problems: ...
Commit: ...
Next Task: ...

Keep the active portion of state.md concise enough for efficient
context loading.

When historical records become too large, archive older sessions into
docs/development/session-history/ and maintain links from state.md.

Never discard meaningful historical information.

The ledger must reflect reality.

Git history, actual source code and test results must be inspected
when resuming work because state.md may occasionally become outdated.

Never mark a task complete without satisfying its acceptance criteria.

---

# 7. AGENTS.md — PERMANENT AGENT INSTRUCTIONS

Create AGENTS.md in the repository root.

It must explicitly define the operating procedure for all AI coding
agents working on the repository.

Include the following mandatory workflow.

At the beginning of every session:

1. Read state.md first.
2. Read AGENTS.md.
3. Read the implementation plan.
4. Read the specification index.
5. Read relevant specification files.
6. Inspect Git status.
7. Inspect recent Git history.
8. Check existing implementation.
9. Identify unfinished work.
10. Identify potential conflicts with other agents.
11. Select the next appropriate task.
12. Record the active task in state.md.

During development:

1. Follow existing coding conventions.
2. Respect existing architecture.
3. Avoid unnecessary rewrites.
4. Preserve working implementations.
5. Write modular code.
6. Maintain tests.
7. Update documentation.
8. Record architectural changes.
9. Maintain meaningful Git commits.
10. Keep state.md synchronized.

At the end of every session:

1. Run relevant tests.
2. Review changes.
3. Review Git status.
4. Update affected specifications.
5. Update relevant documentation.
6. Update state.md.
7. Record known limitations.
8. Record exact next steps.
9. Commit completed work.
10. Provide a concise development summary.

Never assume previous agents completed tasks successfully without
checking actual evidence.

Never overwrite another agent's unfinished changes.

Support multiple agents working on independent modules through
separate branches and clearly assigned task ownership.

The repository must remain understandable even if the original AI
conversation is permanently lost.

---

# 8. IMPLEMENTATION PLAN

Create a comprehensive IMPLEMENTATION_PLAN.md.

Break the project down into:

- Phases
- Milestones
- Epics
- Tasks
- Subtasks
- Dependencies
- Acceptance criteria
- Validation procedures
- Deliverables

Every task must have a stable unique identifier.

Example:

P0-M01-T001
P0-M01-T002
P1-M01-T001
P1-M02-T001

Every task must contain:

- Task ID
- Title
- Objective
- Description
- Dependencies
- Relevant specification files
- Expected files and modules
- Implementation steps
- Estimated complexity
- Hardware requirements
- Acceptance criteria
- Testing procedure
- Documentation requirements
- Completion status

Create a dependency graph using Mermaid.

Identify the critical development path.

Identify tasks that can be developed independently.

Identify tasks that require real hardware, real demos or user input.

Avoid unrealistic completion estimates.

Provide estimates as ranges with explicit assumptions.

The implementation plan must support incremental delivery, allowing
the user to interact with useful features early in development.

---

# 9. RESEARCH AND TECHNICAL FEASIBILITY

Before implementing major components, research relevant documentation,
libraries, existing research papers and open-source projects.

Investigate:

- CS2 demo file formats
- Professional match datasets
- HLTV demo availability
- demoparser2
- Awpy
- Behavioural cloning
- Offline reinforcement learning
- Proximal Policy Optimization
- Recurrent neural networks
- Transformer-based policies
- Hierarchical reinforcement learning
- Multi-agent reinforcement learning
- Curriculum learning
- Self-play
- Vision-based game agents
- Partial observability
- Sim-to-real transfer
- Efficient neural networks
- GPU memory optimization

Maintain research documents under docs/research/.

Every research document should contain:

- Research question
- Sources
- Findings
- Relevant technical details
- Applicability to SYNAPSE
- Hardware implications
- Limitations
- Recommended approach
- Date of research

Prioritize primary sources, official documentation and reputable
research papers.

Verify current library compatibility before recommending dependencies.

Do not assume that every feature described in this prompt is
technically feasible.

Clearly identify:

- Confirmed capabilities
- Experimental approaches
- Unverified assumptions
- Known limitations
- Features requiring further research

---

# 10. PROPOSED TECHNOLOGY STACK

Evaluate and use the following technologies where appropriate.

Core Development:
- Python
- PowerShell
- Git
- GitHub

Machine Learning:
- PyTorch
- CUDA
- Automatic Mixed Precision
- NumPy
- Scikit-learn

Computer Vision:
- OpenCV
- Torchvision
- MobileNetV3
- ResNet18
- Lightweight object detection architectures

Reinforcement Learning:
- Gymnasium
- Stable-Baselines3
- RecurrentPPO
- Custom PyTorch implementations when justified

Demo Processing:
- demoparser2
- Awpy

Data Engineering:
- Polars
- PyArrow
- Parquet
- SQLite
- Zstandard compression

Backend:
- FastAPI
- Pydantic
- WebSockets
- SQLAlchemy where appropriate

Frontend:
- React
- TypeScript
- Vite
- Tailwind CSS
- shadcn/ui where appropriate
- Plotly or Apache ECharts
- React Flow
- Canvas or WebGL where appropriate

Monitoring:
- TensorBoard
- psutil
- NVIDIA Management Library

Testing:
- pytest
- Ruff
- Type checking
- Vitest
- Playwright

Evaluate compatibility before finalizing this stack.

Avoid unnecessary dependencies and overlapping libraries.

Document why each major dependency was selected.

Use dependency locking and reproducible environments.

---

# 11. HIGH-LEVEL SYSTEM ARCHITECTURE

Design SYNAPSE as a modular research platform consisting of the
following subsystems.

1. Data Acquisition Engine
2. Professional Demo Parser
3. Dataset Management System
4. Data Validation Engine
5. Feature Engineering Engine
6. Map Intelligence Engine
7. Visual Perception Network
8. Mechanical Behaviour Network
9. Spatial Intelligence Network
10. Tactical Intelligence Network
11. Temporal Memory Network
12. Hierarchical Agent Controller
13. Simulation Environment
14. Reinforcement Learning Engine
15. Curriculum Learning Engine
16. Self-Play Engine
17. Multi-Agent Coordination Engine
18. Model Management System
19. Experiment Management System
20. Evaluation Engine
21. Hardware Monitoring System
22. Storage Management System
23. Backend API
24. Frontend Command Center
25. Documentation and Reporting System

Each subsystem must define:

- Responsibilities
- Inputs
- Outputs
- Interfaces
- Dependencies
- Data contracts
- Failure conditions
- Recovery procedures
- Testing strategy
- Performance requirements

Maintain clear boundaries between application logic, training logic,
data processing, simulation and visualization.

Avoid unnecessary microservices.

Prefer a modular monolithic architecture with independent worker
processes for expensive tasks.

The frontend must remain responsive while training or processing
datasets.

Training must continue independently of the browser interface.

Closing the browser should not terminate an active training process.

---

# 12. PROFESSIONAL DATA ACQUISITION

Professional CS2 match demos obtained through HLTV will be the primary
source of expert demonstrations.

Develop a local dataset management system capable of:

- Importing individual .dem files
- Importing multiple .dem files
- Scanning selected folders
- Importing ZIP archives
- Importing RAR archives where supported
- Processing permitted direct download links
- Detecting duplicates
- Validating demo integrity
- Tracking processing status
- Retrying failed processing
- Recording source information
- Resuming interrupted imports

Support authorized downloads where technically and legally permitted.

Respect source restrictions, rate limits, access controls and
redistribution permissions.

Never bypass CAPTCHA mechanisms or access restrictions.

Maintain metadata for:

- Demo ID
- Source URL
- Match ID
- Match date
- Tournament
- Teams
- Map
- Players
- Number of rounds
- Game version
- File size
- Checksum
- Processing status
- Processing version
- Data quality
- Import timestamp
- Training split

Initially prioritize Mirage.

Potential professional players of interest:

- donk
- m0NESY
- ZywOo
- NiKo
- ropz
- b1t
- karrigan
- jL
- frozen
- rain
- device
- s1mple

The dataset should eventually represent different roles, play styles,
strategies and team compositions.

Do not hardcode assumptions about professional player behaviour.

Allow player-specific, team-specific, role-specific and map-specific
datasets.

Initial dataset expansion:

Stage 1: 1 demo
Stage 2: 5 demos
Stage 3: 25 demos
Stage 4: 100 demos
Stage 5: 250 demos
Stage 6: 500 demos
Stage 7: 1,000+ demos if hardware and storage permit

Measure actual storage and processing requirements before scaling.

---

# 13. DEMO PARSING AND FEATURE EXTRACTION

Develop a robust CS2 demo parsing pipeline.

Extract available information including:

Match Information:
- Map
- Tick timestamps
- Match duration
- Round number
- Round phase
- Round winner
- Team score
- Round start and end

Player Information:
- Player identifier
- Team
- Alive status
- X, Y and Z coordinates
- Velocity
- View yaw
- View pitch
- Health
- Armour
- Helmet
- Current weapon
- Inventory
- Ammunition
- Money
- Scoped status
- Crouching status
- Flash duration
- Movement flags

Game Events:
- Weapon fire
- Damage
- Player death
- Grenade deployment
- Smoke deployment
- Flash events
- Bomb planting
- Bomb defusal
- Bomb explosion
- Weapon purchases
- Weapon drops
- Round transitions

Derived Features:
- Movement direction
- Movement speed
- Acceleration
- View-angle changes
- Distance to objectives
- Distance to teammates
- Map region
- Time remaining
- Recent action history
- Previous engagement history
- Observable environmental information

Validate the availability and accuracy of every field.

CS2 demos must not be assumed to contain the original rendered frames
or exact physical keyboard and mouse inputs.

Explicitly distinguish:

- Directly recorded information
- Derived information
- Inferred actions
- Missing information
- Unreliable information

Implement data quality reports and missing-value masks.

---

# 14. INFORMATION LEAKAGE AND FAIR OBSERVATIONS

Maintain separate representations for:

1. Complete replay state
2. Player-observable state
3. Training labels
4. Evaluation ground truth

Professional spectator demos can contain information unavailable to
individual players.

Prevent the neural network from learning through privileged information.

Exclude unavailable information from policy inputs, including:

- Hidden opponent coordinates
- Opponents behind walls
- Unknown enemy equipment
- Unknown enemy health
- Future game events
- Future player actions
- Future round outcomes
- Other information unavailable to the player

Visibility reconstruction should acknowledge limitations involving:

- Map geometry
- Field of view
- Line of sight
- Smoke
- Flash effects
- Occlusion
- Audio information
- Team communication

If a feature cannot be reconstructed reliably, exclude it from the
initial model.

Implement automated data leakage tests.

Changing a future event must never modify the observations supplied
to the model at an earlier timestamp.

Split training, validation and testing datasets by complete matches
before generating overlapping sequences.

---

# 15. DATASET ENGINEERING

Use efficient compressed datasets.

Recommended formats:

- Parquet for structured samples
- SQLite for metadata
- NumPy-compatible arrays where justified
- Compressed embeddings for visual training

Support:

- Lazy loading
- Streaming datasets
- Incremental processing
- Dataset versioning
- Dataset manifests
- Reproducible splits
- Feature normalization
- Missing-value handling
- Dataset integrity checks
- Configurable sampling frequencies

Initial sampling frequency:

16 observations per second.

Support alternatives:

- 4 Hz
- 8 Hz
- 16 Hz
- 32 Hz
- Native demo timestamps where appropriate

Initial sequence lengths:

- 16 observations
- 32 observations
- 64 observations
- 128 observations

Prevent sequences from crossing unrelated players, matches, rounds,
deaths or invalid periods.

Initial dataset split:

- 70% training
- 15% validation
- 15% testing

For the first five independent matches use:

- Three training matches
- One validation match
- One testing match

Fit normalization statistics exclusively on training data.

Avoid keeping entire datasets in system memory.

---

# 16. FIRST NEURAL NETWORK — MOVEMENT PREDICTION

The first meaningful machine learning experiment should answer:

"Can a neural network predict where a professional CS2 player will
be half a second into the future using the previous two seconds of
observable gameplay history?"

Begin with Mirage.

Input:

- Previous 32 observations at 16 Hz
- Normalized position
- Velocity
- Movement direction
- View orientation
- Observable movement state

Prediction:

- Future horizontal displacement
- Future position after 0.5 seconds

Compare the following models:

1. Stationary prediction baseline
2. Constant velocity baseline
3. Linear regression
4. Feedforward neural network
5. GRU neural network
6. LSTM when justified
7. Lightweight Transformer when justified

Proposed initial neural architecture:

Input Features
→ Linear Layer 256
→ Layer Normalization
→ SiLU Activation
→ Linear Layer 128
→ GRU 128 Hidden Units
→ Shared Representation
→ Displacement Prediction Head

Initial hyperparameters:

- Optimizer: AdamW
- Learning rate: 0.0003
- Weight decay: 0.0001
- Batch size: 32
- Sequence length: 32
- Dropout: 0.1
- Gradient clipping: 1.0
- Maximum epochs: 50
- Early stopping patience: 5
- Mixed precision where stable

Treat all hyperparameters as experimental starting points.

Use measurable comparisons against simple baselines.

Evaluate:

- Mean endpoint displacement error
- Median endpoint displacement error
- 90th percentile error
- Mean absolute error
- Root mean squared error
- Prediction error by movement type
- Prediction error by map location
- Performance on unseen matches

Never assume a neural network is superior to a mathematical baseline.

If the neural network performs worse, investigate and document why.

Visualize actual professional movement against predicted movement
inside the command center.

---

# 17. ADVANCED IMITATION LEARNING

After validating movement prediction, progressively introduce
additional learning tasks.

Potential prediction heads:

- Movement direction
- Movement speed
- View-angle changes
- Crouch probability
- Jump probability
- Weapon selection
- Firing probability where reliable
- Objective selection
- Positioning decisions
- Rotation decisions
- Utility usage
- Engagement decisions

Use appropriate losses for each output type.

Investigate:

- Multi-task learning
- Behavioural cloning
- Sequence modelling
- Player-specific models
- Role-specific models
- Shared expert models
- Mixture-of-experts architectures
- Hierarchical policies
- Offline reinforcement learning

Introduce one major architectural change per experiment whenever
practical.

Maintain comparable baselines.

Avoid increasing architectural complexity without evidence of
improvement.

---

# 18. PERSONAL GAMEPLAY LEARNING

Develop an optional recording system for the user's own authorized
offline gameplay sessions.

Support synchronized capture of:

- Selected game-window frames
- Timestamps
- Voluntarily recorded gameplay actions
- Movement
- View changes
- Weapon selection
- Game events
- Round outcomes

Recording must be explicitly started and stopped by the user.

Do not capture unrelated desktop activity, passwords, private messages
or input from unrelated applications.

Store personal recordings locally.

Allow the system to:

- Learn the user's play style
- Compare personal behaviour with professional behaviour
- Identify differences in decision-making
- Generate improvement reports
- Create personalized imitation models
- Combine professional and personal demonstrations

Maintain separate dataset categories for professional, personal and
simulated experience.

Support configurable dataset mixing ratios.

---

# 19. COMPUTER VISION

Develop visual intelligence after validating the structured-data
baseline.

Research efficient visual models suitable for the RTX 3050 6GB.

Initial tasks:

- Visible player recognition
- Environmental understanding
- Weapon recognition
- HUD interpretation
- Smoke recognition
- Flash recognition
- Spatial relationship estimation
- Visual state classification

Candidate neural networks:

- MobileNetV3 Small
- ResNet18
- Small custom CNN
- Lightweight detection models

Evaluate resolutions such as:

- 160 × 90
- 224 × 126
- 320 × 180
- 416 × 234

Train the perception encoder independently.

Investigate:

- Transfer learning
- Frozen feature extractors
- Cached embeddings
- Mixed precision
- Quantization
- Frame skipping
- Temporal visual features

Synchronize permitted replay-rendered frames with structured labels.

Exclude spectator-only overlays and privileged information.

Eventually combine visual embeddings with spatial, tactical and
temporal representations.

Benchmark inference latency and VRAM consumption.

---

# 20. SIMULATION ENGINE

Develop an efficient original training simulation inspired by general
tactical FPS mechanics.

Start with a lightweight 2D top-down environment.

Do not attempt to recreate the complete CS2 engine.

Use Gymnasium-compatible interfaces.

Include:

- Agent positions
- Orientation
- Movement
- Acceleration
- Collision detection
- Walls
- Obstacles
- Cover
- Line of sight
- Partial observability
- Simple opponents
- Health
- Ammunition
- Objectives
- Round timer
- Team identification

Later introduce:

- Multiple agents
- Simulated weapon characteristics
- Resource management
- Utility interactions
- Objective planting and defusal scenarios
- Economy
- Team coordination
- Approximate sound events
- Randomized environments

Support:

- Deterministic seeds
- Fixed simulation time steps
- Headless training
- Real-time visualization
- Slow-motion playback
- Episode recording
- Episode replay
- Parallel environments
- Configurable scenarios

Benchmark the following parallel environment counts:

- 1
- 2
- 4
- 8
- 16 where hardware permits

Select the highest stable throughput configuration.

Make the simulator independently testable from the neural networks.

---

# 21. REINFORCEMENT LEARNING

Begin with Proximal Policy Optimization.

Compare three approaches:

A. Reinforcement learning from random initialization.
B. Behavioural cloning.
C. Behavioural cloning followed by reinforcement learning.

Suggested initial PPO parameters:

- Learning rate: 0.0003
- Discount factor: 0.99
- GAE lambda: 0.95
- Clip range: 0.2
- Batch size: 64
- Rollout steps: 1024
- Training epochs per update: 5
- Entropy coefficient: 0.01
- Value loss coefficient: 0.5
- Maximum gradient norm: 0.5

Monitor:

- Episode rewards
- Policy loss
- Value loss
- Entropy
- KL divergence
- Explained variance
- Gradient norms
- Training throughput
- Episode duration
- Independent evaluation results

Ensure observation spaces and action spaces are compatible before
transferring imitation learning weights.

If direct transfer is impossible, investigate encoder transfer,
simulator demonstrations or alternative training methods.

---

# 22. REWARD ENGINEERING

Implement a configurable reward engine.

Initial experimental reward values:

Round victory:              +100
Round defeat:               -100
Objective completion:        +30
Elimination:                 +10
Assist:                       +5
Death:                       -10
Damage dealt per HP:        +0.05
Damage received per HP:     -0.05
Friendly damage per HP:      -0.2

Allow individual reward components to be enabled, disabled and
modified through the command center for new experiments.

Record individual reward contributions.

Investigate potential reward exploitation:

- Farming damage
- Ignoring objectives
- Repeated movement loops
- Permanent inactivity
- Excessive risk avoidance
- Sacrificing teammates
- Exploiting simulation bugs

Implement ablation experiments.

Evaluate gameplay using independent metrics rather than relying
entirely on training reward.

---

# 23. CURRICULUM LEARNING

Implement progressive difficulty levels.

Level 1:
Movement fundamentals and destination reaching.

Level 2:
Obstacle avoidance and navigation.

Level 3:
Orientation and stationary target observation.

Level 4:
Moving target observation and tracking in simulation.

Level 5:
Simple one-versus-one scenarios.

Level 6:
Cover, positioning and partial observability.

Level 7:
Multiple opponents and resource management.

Level 8:
Objective-based scenarios.

Level 9:
Two-versus-two team coordination.

Level 10:
Five-versus-five simulated matches.

Level 11:
Self-play and opponent adaptation.

Level 12:
Generalization to unseen environments.

Define measurable advancement criteria for every curriculum level.

Support automatic and manual curriculum progression.

Maintain previous scenarios within evaluation to detect catastrophic
forgetting.

Display curriculum progress through the command center.

---

# 24. SELF-PLAY AND MULTI-AGENT LEARNING

Develop a local self-play system supporting:

- Current policy
- Historical policies
- Frozen checkpoints
- Scripted opponents
- Randomized opponents
- Opponent sampling
- Policy population management
- Elo-style ratings
- Win-rate matrices
- Model promotion
- Model rollback
- Strategy diversity analysis

Prevent uncontrolled checkpoint growth.

Detect:

- Strategy collapse
- Overfitting to individual opponents
- Repetitive strategies
- Cyclic dominance
- Catastrophic forgetting

Eventually investigate:

- Shared neural policies
- Agent-specific memory
- Team-level rewards
- Role assignment
- Cooperative decision-making
- Centralized training with decentralized execution

Allow the user to watch simulated generations compete inside the
command center.

---

# 25. HIERARCHICAL AGENT INTELLIGENCE

Design future agent intelligence around multiple levels of decision-making.

High-Level Tactical Policy:

- Select objectives
- Choose broad routes
- Assess team strategy
- Make rotation decisions
- Manage resources
- Assign roles

Suggested frequency:
1–2 decisions per second.

Mid-Level Spatial Policy:

- Select local destinations
- Choose cover
- Coordinate movement
- Maintain positioning
- Respond to observable environmental changes

Suggested frequency:
4–8 decisions per second.

Low-Level Mechanical Policy:

- Simulated movement control
- Orientation control
- Simulated action selection

Suggested frequency:
16–32 decisions per second.

Temporal Memory:

- Recent observations
- Previous decisions
- Previously observed opponents
- Known teammate information
- Objective history
- Recent environmental changes

Treat these decision frequencies as experimental.

Develop and validate individual components before integration.

---

# 26. SYNAPSE COMMAND CENTER — FRONTEND

The frontend is a fundamental component of this project.

Do not treat the frontend as an optional dashboard added at the end.

Begin developing the command center during the early implementation
phases and expand it alongside the machine learning system.

The command center should serve as the central interface through
which the user can:

- Understand the project
- Configure experiments
- Import professional demos
- Manage datasets
- Build neural networks
- Start training
- Monitor training
- Pause and resume training
- Understand neural network decisions
- Compare model generations
- Observe simulations
- Evaluate performance
- Manage hardware and storage
- Review development progress

The user should be able to operate most completed features through
the frontend without manually editing Python source files.

---

# 27. FRONTEND VISUAL DESIGN

Create a professional, sophisticated and visually impressive interface.

The design should feel like a combination of:

- Machine learning research laboratory
- AI command center
- Scientific visualization platform
- Developer operations dashboard
- Professional model training environment

Design language:

- Dark charcoal background
- Deep neutral surfaces
- Restrained cyan or electric blue accents
- Green for verified healthy states
- Amber for warnings
- Red for critical failures
- High-quality typography
- Monospaced numerical values
- Subtle borders
- Clear visual hierarchy
- Consistent spacing
- Responsive layouts
- Smooth, purposeful transitions
- Accessible contrast
- Keyboard navigation

Avoid:

- Excessive gradients
- Excessive neon effects
- Unnecessary glassmorphism
- Decorative charts without meaningful data
- Excessive empty space
- Generic dashboard templates
- Overwhelming card layouts
- Fake statistics
- Unnecessary animations

Prioritize information density, readability and clarity.

The frontend should look like a real professional research application.

Support desktop laptop resolutions, including 1920×1080 and 1366×768.

Use a persistent navigation sidebar, compact top status bar and
contextual workspace.

---

# 28. COMMAND CENTER PAGES

Implement the following pages progressively.

## 28.1 OVERVIEW

Display:

- Project name and version
- Current development phase
- System health
- Active model
- Active experiment
- Training status
- Current epoch
- Dataset size
- Total demos
- Total training samples
- Latest evaluation metrics
- GPU utilization
- VRAM usage
- RAM usage
- Available storage
- Recent activity
- Recent errors
- Recommended next action

Provide quick actions:

- Import demos
- Create experiment
- Start training
- Resume training
- Open simulator
- Evaluate model

## 28.2 DATASET MANAGER

Display:

- Imported demos
- Processing queue
- Import progress
- Parsing progress
- Failed imports
- Duplicate detection
- File sizes
- Dataset versions
- Data quality
- Player distributions
- Map distributions
- Team distributions
- Round distributions
- Missing features
- Dataset splits

Provide:

- Drag-and-drop import
- Folder selection
- Filtering
- Searching
- Sorting
- Reprocessing
- Dataset inspection
- Dataset version creation
- Storage estimates

## 28.3 PROFESSIONAL PLAYER EXPLORER

Allow the user to explore available professional demonstrations.

Display:

- Player profiles
- Available matches
- Available rounds
- Movement statistics
- Positioning heatmaps
- View-angle distributions
- Weapon usage
- Engagement statistics
- Map-specific behaviour
- Performance by scenario

Allow comparison between players.

Avoid presenting inferred information as verified fact.

## 28.4 TRAINING CENTER

Provide complete training configuration controls.

Support:

- Model selection
- Dataset selection
- Experiment naming
- Learning rate
- Batch size
- Sequence length
- Epoch count
- Optimizer selection
- Loss function
- Dropout
- Weight decay
- Gradient clipping
- Mixed precision
- Random seed
- Checkpoint frequency
- Early stopping
- Resource limits

Provide beginner and advanced configuration modes.

Show configuration explanations and expected resource requirements.

Training controls:

- Start
- Pause
- Resume
- Stop gracefully
- Save checkpoint
- Evaluate
- Duplicate experiment
- Restart as a new experiment

Display:

- Training loss
- Validation loss
- Evaluation metrics
- Learning rate
- Gradient norms
- Epoch progress
- Training speed
- Samples per second
- Elapsed time
- Estimated remaining time
- GPU memory
- Hardware warnings

Never silently change the effective configuration.

## 28.5 NEURAL NETWORK INSPECTOR

This should be one of the most important and visually distinctive
features of SYNAPSE.

Allow the user to understand the neural network architecture.

Display interactive visualizations of:

- Input features
- Input tensor dimensions
- Neural network layers
- Layer types
- Hidden dimensions
- Parameter counts
- Activation functions
- Output predictions
- Model memory consumption
- Gradient statistics
- Activation distributions
- Weight distributions

Allow the user to select individual layers.

Display educational explanations of:

- What the layer does
- Why it exists
- What information enters it
- What information leaves it
- How it contributes to the architecture

Use actual model metadata and sampled measurements.

Do not fabricate individual neuron activity.

Avoid rendering every neuron when the network is too large.

Use aggregated representations with optional drill-down views.

Provide optional feature sensitivity experiments.

Clearly explain that sensitivity and feature importance do not
necessarily establish causal reasoning.

## 28.6 PREDICTION EXPLORER

Allow the user to inspect individual neural network predictions.

Example workflow:

1. Select a professional player.
2. Select a match.
3. Select a round.
4. Select a timestamp.
5. Display previous player movement.
6. Hide future movement.
7. Generate a neural network prediction.
8. Display the mathematical baseline prediction.
9. Reveal the actual future movement.
10. Calculate prediction error.
11. Compare multiple trained models.

Display:

- Observed player trajectory
- Current position
- Predicted endpoint
- Actual endpoint
- Baseline endpoint
- Prediction error
- Observation history
- Model input features
- Model output values
- Model version
- Dataset split

Support replay scrubbing, playback speed, zooming and step-by-step
inspection.

Add an explanation panel describing the prediction in understandable
language without inventing hidden model reasoning.

## 28.7 MAP INTELLIGENCE

Provide interactive map visualizations.

Features:

- Player movement trajectories
- Team movement
- Positioning heatmaps
- Death heatmaps
- Engagement heatmaps
- Objective locations
- Common rotation routes
- Predicted movement
- Actual movement
- Prediction error visualization
- Round timeline

Support coordinate-only visualization if licensed map imagery is
unavailable.

Support multiple visualization layers that can be enabled or disabled.

## 28.8 SIMULATION LAB

Display:

- Live simulation
- Agent positions
- Agent observations
- Current objectives
- Rewards
- Episode statistics
- Scenario configuration
- Curriculum progression
- Policy selection

Provide:

- Play
- Pause
- Reset
- Single-step
- Speed control
- Headless mode
- Scenario selection
- Episode replay
- Observation visualization

Keep complete simulation ground truth visually distinct from what
individual agents can observe.

## 28.9 SELF-PLAY ARENA

Display:

- Competing agents
- Model generations
- Current matches
- Historical matches
- Win rates
- Elo ratings
- Opponent distributions
- Generation comparisons
- Strategy diversity
- Promotion history

Allow viewing recorded simulated matches.

## 28.10 MODEL REGISTRY

Display:

- Model name
- Version
- Architecture
- Parameter count
- Training dataset
- Training duration
- Model size
- Creation date
- Validation performance
- Test performance
- Compatible environments
- Checkpoints

Provide:

- Load
- Evaluate
- Compare
- Export
- Archive
- Restore
- Promote
- Roll back

Require explicit confirmation for destructive operations.

## 28.11 EXPERIMENT HISTORY

Maintain a searchable experiment registry.

Allow side-by-side comparisons of:

- Hyperparameters
- Training curves
- Validation curves
- Evaluation metrics
- Dataset versions
- Training duration
- Memory usage
- Hardware configuration
- Git commit
- Model architecture
- Random seed

Allow the user to duplicate an experiment with modified parameters.

Support exporting experiment reports.

## 28.12 HARDWARE MONITOR

Display real-time and historical:

- GPU utilization
- GPU temperature
- GPU memory usage
- GPU power consumption when available
- CPU utilization
- CPU temperature when available
- System RAM
- Disk activity
- Free storage
- Training throughput
- Inference latency
- Hardware warnings

Provide configurable resource thresholds.

Display unsupported sensor readings as unavailable.

## 28.13 STORAGE MANAGER

Display:

- Raw demos
- Processed datasets
- Recordings
- Cached embeddings
- Checkpoints
- Logs
- Temporary files
- Available disk space

Provide:

- Storage breakdown
- Growth projections
- Duplicate reports
- Cleanup previews
- Archive management
- Checkpoint retention settings

Never delete original data automatically without explicit authorization.

## 28.14 PROJECT DEVELOPMENT TRACKER

Integrate project progress into the frontend.

Display:

- Current development phase
- Roadmap
- Completed milestones
- Pending tasks
- Blocked tasks
- Recent Git commits
- Recent architectural decisions
- Known issues
- Upcoming features
- Public development logs

Read sanitized project metadata from the repository.

Keep the development ledger human-readable and version controlled.

## 28.15 SETTINGS

Support:

- Dataset paths
- Storage limits
- Hardware preferences
- Training defaults
- Checkpoint intervals
- Logging levels
- Interface preferences
- Notification preferences
- Advanced experimental settings

---

# 29. EDUCATIONAL MODE

Include an optional educational mode throughout the command center.

The user should be able to learn machine learning while developing
and training SYNAPSE.

Provide contextual explanations for:

- Neural networks
- Layers
- Neurons
- Features
- Weights
- Biases
- Activation functions
- Loss functions
- Backpropagation
- Gradient descent
- Learning rate
- Batch size
- Epochs
- Overfitting
- Underfitting
- Validation
- Reinforcement learning
- Rewards
- Policies
- Value functions
- Exploration
- Exploitation
- Self-play
- Catastrophic forgetting

When the user selects a metric, explain:

- What it measures
- Why it matters
- Its units
- How to interpret it
- What unexpected behaviour might indicate
- What adjustments could be investigated

Provide understandable explanations using real project measurements.

Avoid making unsupported claims about model intelligence.

---

# 30. BACKEND AND API

Develop a local FastAPI backend.

Provide structured, versioned APIs for:

- System status
- Hardware monitoring
- Dataset management
- Demo processing
- Model management
- Training configuration
- Training control
- Experiment management
- Evaluation
- Simulation
- Self-play
- Storage management
- Logs
- Project progress

Use WebSockets or an equivalent event-streaming mechanism for
real-time updates.

Implement:

- Request validation
- Typed responses
- Structured errors
- Job IDs
- Job cancellation
- Progress reporting
- Reconnection handling
- Duplicate command protection
- State synchronization
- Worker heartbeat monitoring
- Interrupted job recovery

Use a persistent job state machine supporting:

- QUEUED
- PREPARING
- RUNNING
- PAUSING
- PAUSED
- STOPPING
- STOPPED
- COMPLETED
- FAILED
- INTERRUPTED

Prevent conflicting training jobs from exhausting GPU memory.

Bind the application to localhost by default.

Do not expose arbitrary shell execution through the frontend.

Validate paths and protect sensitive local information.

---

# 31. DATABASE AND EXPERIMENT MANAGEMENT

Use SQLite initially for application metadata.

Design versioned database migrations.

Potential tables:

- demos
- matches
- players
- datasets
- dataset_versions
- dataset_splits
- processing_jobs
- models
- model_versions
- checkpoints
- experiments
- training_runs
- training_metrics
- evaluation_results
- simulation_runs
- selfplay_matches
- hardware_metrics
- application_settings
- event_logs

Store large numerical datasets outside SQLite.

Maintain references to immutable artifacts where appropriate.

Every experiment must record:

- Unique experiment ID
- Experiment name
- Creation timestamp
- Git commit
- Dataset version
- Dataset checksum
- Model architecture
- Hyperparameters
- Random seed
- Hardware configuration
- Dependency versions
- Training duration
- Evaluation results
- Checkpoint references
- Conclusions
- Known limitations

Ensure experiments can be reproduced when the necessary local
datasets are available.

---

# 32. CHECKPOINTING AND TRAINING RECOVERY

Training must support safe interruption and recovery.

A checkpoint should contain:

- Model parameters
- Optimizer state
- Learning rate scheduler state
- Mixed precision scaler state
- Current epoch
- Current training step
- Random number generator state
- Dataset version
- Sampler state where applicable
- Normalization statistics
- Training configuration
- Model architecture version

Implement:

- Latest checkpoint
- Best validation checkpoint
- Periodic checkpoints
- Manual checkpoints
- Configurable checkpoint retention
- Atomic checkpoint writing
- Checkpoint integrity validation
- Resume compatibility checks

The user should be able to pause training, shut down the laptop,
reopen the application and resume compatible training runs.

Test actual recovery behaviour.

Do not claim exact reproducibility when hardware or algorithmic
nondeterminism prevents it.

---

# 33. HARDWARE OPTIMIZATION

Optimize specifically for the RTX 3050 Laptop GPU with 6 GB VRAM.

Implement where appropriate:

- Automatic mixed precision
- Gradient accumulation
- Configurable batch sizes
- Efficient tensor transfers
- Lazy loading
- Memory-efficient data loaders
- CPU preprocessing
- Cached embeddings
- Small recurrent networks
- Model quantization
- Gradient checkpointing when beneficial
- Headless simulation
- Limited parallel workers

Initial resource targets:

- GPU VRAM usage approximately 3–4.5 GB during training
- Training process RAM preferably under 16 GB
- At least 50 GB free storage whenever practical

Automatically detect resource exhaustion.

When CUDA runs out of memory:

1. Record the failure.
2. Preserve recoverable state.
3. Clear unnecessary allocations.
4. Reduce batch size.
5. Adjust gradient accumulation.
6. Retry within a bounded recovery policy.
7. Notify the user of configuration changes.

Do not change model architecture silently.

Do not disable laptop hardware protections.

Do not change GPU power limits or overclock hardware.

---

# 34. STORAGE MANAGEMENT

Initial storage budget:

Raw professional demos:          60 GB
Processed datasets:              70 GB
Personal and visual recordings:  40 GB
Model checkpoints:               20 GB
Simulation data:                 10 GB
Dependencies:                    15 GB
Logs and temporary files:        10 GB
Reserved free storage:           75 GB

Total:                          300 GB

Treat this as a configurable initial allocation.

Measure actual storage usage after each dataset expansion.

Implement:

- Compression
- Dataset deduplication
- Storage forecasting
- Cache management
- Checkpoint retention
- Temporary file management
- Storage alerts
- Cleanup previews

Recommend additional storage only after identifying actual requirements.

---

# 35. GIT AND GITHUB VERSION CONTROL

Use Git from the beginning of the project.

Initialize a local Git repository if one does not already exist.

Inspect existing Git status and preserve existing work.

Use a clean branch strategy.

Suggested branches:

- main
- feat/<task-id>-<description>
- fix/<task-id>-<description>
- docs/<description>
- research/<experiment>
- experiment/<model-version>
- refactor/<component>

Use conventional commits.

Examples:

docs: establish SYNAPSE project specifications

feat(dataset): implement professional demo importer

feat(training): add GRU movement prediction model

feat(ui): implement live training monitor

fix(parser): handle missing player state fields

perf(training): reduce GPU memory consumption

test(dataset): add match leakage validation

research(ppo): compare imitation and random initialization

Use meaningful, focused commits.

Avoid committing enormous unrelated changes together.

Maintain a clean Git history.

Never commit:

- Raw professional demos
- Personal gameplay recordings
- Private datasets
- Large model checkpoints
- Secrets
- API keys
- Credentials
- Environment files
- Virtual environments
- Generated caches
- Local machine paths
- Sensitive logs

Create a comprehensive .gitignore.

Use Git LFS only when justified and authorized.

Prepare the repository for public GitHub publication.

Before creating a remote repository or publishing code, confirm the
GitHub repository owner, repository name, visibility and licensing
decision.

Do not publish personal information or restricted third-party assets.

---

# 36. GITHUB PROJECT MANAGEMENT

Prepare GitHub project management workflows.

Use:

- GitHub Issues
- GitHub Milestones
- Pull Requests
- Issue templates
- Pull request templates
- Labels
- GitHub Actions
- Releases
- Release notes
- Discussions where appropriate

Suggested labels:

- enhancement
- bug
- documentation
- research
- machine-learning
- reinforcement-learning
- computer-vision
- frontend
- backend
- dataset
- simulation
- optimization
- hardware
- experiment
- good-first-issue
- help-wanted
- blocked

Map implementation plan milestones to GitHub milestones.

Map individual tasks to GitHub issues when appropriate.

Create GitHub Actions for:

- Documentation validation
- Python linting
- Python unit tests
- Type checking
- Frontend linting
- Frontend tests
- Frontend build validation
- Basic CPU machine learning smoke tests
- Dependency validation

Do not require GPU hardware for every public CI run.

Use small synthetic fixtures for public testing.

Keep GPU-specific verification documented separately.

Avoid unnecessary paid GitHub infrastructure.

---

# 37. PUBLIC README.md

Create a polished, professional and engaging README.md intended for
developers, machine learning researchers, students and CS2 enthusiasts.

The README should be suitable for a public GitHub repository.

Include:

1. Project title
2. Short tagline
3. Project overview
4. Research motivation
5. Current development status
6. Project objectives
7. Key features
8. Planned features
9. Architecture diagram
10. Learning pipeline
11. Technology stack
12. Hardware requirements
13. Installation instructions
14. Quick start
15. Dataset preparation
16. Training instructions
17. Command center overview
18. Screenshots when available
19. Experiment results when available
20. Benchmarks when available
21. Development roadmap
22. Repository structure
23. Documentation links
24. Development journal
25. Contribution guidelines
26. Known limitations
27. Responsible usage
28. Acknowledgements
29. License information
30. Future research directions

Use Mermaid diagrams where appropriate.

Use GitHub badges only when they represent real project information.

Do not fabricate:

- Screenshots
- Training results
- Performance benchmarks
- Model accuracy
- Download counts
- GitHub stars
- Completed features
- CI status
- Project maturity

Clearly distinguish planned, experimental and completed functionality.

Make the README understandable to people without advanced machine
learning knowledge.

Keep the README updated as the project evolves.

The README should eventually tell the story of how SYNAPSE developed
from a simple movement prediction experiment into a more capable
research platform.

---

# 38. PUBLIC DEVELOPMENT JOURNAL

Create a public development journal under docs/devlogs/.

Document major milestones in a readable article-style format.

Example files:

000-project-introduction.md
001-designing-the-architecture.md
002-understanding-cs2-demos.md
003-building-the-dataset.md
004-first-neural-network.md
005-predicting-professional-movement.md
006-building-the-command-center.md
007-training-the-first-agent.md
008-introducing-reinforcement-learning.md
009-first-self-play-experiment.md

Create each entry when the relevant work occurs.

Every development journal entry should explain:

- What we attempted
- Why we attempted it
- How it works
- Technical challenges
- Decisions made
- Results
- Visualizations where available
- Hardware performance
- Mistakes
- Lessons learned
- Next development objectives

Write for interested developers and machine learning enthusiasts.

Document failed experiments honestly.

Make it possible for someone visiting GitHub to follow the entire
development journey chronologically.

---

# 39. EXPERIMENT REPORTS

Create a standardized experiment report template.

Store reports under docs/experiments/.

Each report should include:

- Experiment ID
- Title
- Date
- Hypothesis
- Research question
- Dataset version
- Dataset size
- Training split
- Model architecture
- Hyperparameters
- Hardware
- Git commit
- Training duration
- Peak VRAM
- Peak RAM
- Evaluation metrics
- Baseline comparison
- Charts
- Observations
- Unexpected behaviour
- Limitations
- Conclusion
- Recommended next experiment
- Reproduction instructions

Maintain a public experiment index.

Do not publish restricted datasets or private information through
experiment reports.

---

# 40. ARCHITECTURE DECISION RECORDS

Create Architecture Decision Records under docs/decisions/.

Each important design decision should receive a unique identifier.

Example:

ADR-001-local-first-architecture.md
ADR-002-pytorch-framework.md
ADR-003-parquet-dataset-storage.md
ADR-004-gru-initial-model.md
ADR-005-react-command-center.md
ADR-006-sqlite-metadata-storage.md

Every decision record must include:

- Status
- Context
- Problem
- Options considered
- Decision
- Reasoning
- Advantages
- Disadvantages
- Consequences
- Reconsideration criteria

Do not treat proposed architectural decisions as permanently fixed.

Allow decisions to evolve based on measurements and research.

---

# 41. TESTING AND QUALITY ASSURANCE

Implement comprehensive testing throughout development.

Unit Tests:
- Demo parsing
- Feature generation
- Coordinate transformations
- Dataset processing
- Model input shapes
- Model output shapes
- Loss functions
- Reward functions

Integration Tests:
- Demo-to-dataset pipeline
- Dataset-to-training pipeline
- Training-to-checkpoint pipeline
- Checkpoint recovery
- Backend-to-frontend communication
- Simulation-to-training integration

Machine Learning Tests:
- Data leakage detection
- Tiny dataset overfitting
- Gradient propagation
- NaN detection
- Baseline comparisons
- Reproducibility
- Evaluation integrity

Frontend Tests:
- Navigation
- Training controls
- Input validation
- Chart rendering
- Real-time updates
- Empty states
- Error states
- Connection recovery
- Accessibility

Performance Tests:
- Demo parsing throughput
- Dataset loading throughput
- Training throughput
- Inference latency
- GPU memory consumption
- RAM consumption
- Simulation throughput
- Dashboard responsiveness

Recovery Tests:
- Training interruption
- Application restart
- Missing checkpoints
- Corrupted datasets
- Insufficient disk space
- GPU memory exhaustion
- Worker crashes

Never mark a major feature complete solely because its code was
written.

Verify actual behaviour.

---

# 42. PROPOSED DEVELOPMENT PHASES

PHASE 0 — PROJECT FOUNDATION

- Establish project identity.
- Create state.md.
- Create AGENTS.md.
- Create specification files.
- Create implementation plan.
- Create research plan.
- Create architecture diagrams.
- Create Git repository.
- Create public documentation.
- Create development journal.
- Establish testing strategy.

PHASE 1 — ENVIRONMENT SETUP

- Detect hardware.
- Validate Python.
- Configure virtual environment.
- Verify CUDA.
- Verify PyTorch.
- Benchmark GPU.
- Configure storage.
- Develop hardware diagnostics.
- Establish CLI.

PHASE 2 — COMMAND CENTER FOUNDATION

- Establish backend.
- Establish frontend.
- Create design system.
- Create navigation.
- Implement hardware monitoring.
- Implement application status.
- Implement job management foundation.
- Implement logging.

PHASE 3 — DEMO ACQUISITION

- Import professional demos.
- Validate demo files.
- Extract metadata.
- Detect duplicates.
- Create dataset registry.
- Integrate dataset manager frontend.

PHASE 4 — DEMO PARSING AND VISUALIZATION

- Parse professional match events.
- Extract player trajectories.
- Validate coordinate systems.
- Generate interactive replay viewer.
- Generate movement heatmaps.
- Visualize professional gameplay.

PHASE 5 — DATASET ENGINEERING

- Generate structured datasets.
- Develop feature pipelines.
- Establish dataset versioning.
- Validate information leakage prevention.
- Generate training sequences.
- Prepare initial five-demo dataset.

PHASE 6 — FIRST NEURAL NETWORK

- Implement mathematical baselines.
- Implement feedforward model.
- Implement GRU model.
- Train movement prediction model.
- Evaluate unseen matches.
- Visualize predictions.
- Implement checkpointing.

PHASE 7 — TRAINING COMMAND CENTER

- Integrate training controls.
- Implement real-time training metrics.
- Implement model registry.
- Implement experiment comparison.
- Implement neural network inspector.
- Implement prediction explorer.

PHASE 8 — ADVANCED IMITATION LEARNING

- Expand professional dataset.
- Introduce additional behavioural labels.
- Introduce tactical features.
- Investigate specialist models.
- Evaluate alternative architectures.

PHASE 9 — SIMULATION ENGINE

- Implement 2D environment.
- Implement movement and collisions.
- Implement partial observability.
- Implement objectives.
- Implement scripted opponents.
- Implement visualization.
- Benchmark parallel simulation.

PHASE 10 — REINFORCEMENT LEARNING

- Implement PPO.
- Establish curriculum learning.
- Develop reward engine.
- Compare training approaches.
- Evaluate generalization.

PHASE 11 — SELF-PLAY

- Implement historical policy population.
- Implement opponent selection.
- Implement rating system.
- Implement self-play arena.
- Evaluate multiple generations.

PHASE 12 — COMPUTER VISION

- Implement authorized recording.
- Build visual datasets.
- Train lightweight visual networks.
- Evaluate perception.
- Integrate visual and temporal representations.

PHASE 13 — MULTI-AGENT INTELLIGENCE

- Develop team cooperation.
- Introduce role-specific agents.
- Introduce team rewards.
- Investigate coordinated strategies.
- Evaluate team performance.

PHASE 14 — OFFLINE EVALUATION

- Evaluate recorded gameplay.
- Investigate supported offline interfaces.
- Evaluate simulation transfer.
- Document transfer limitations.
- Test unfamiliar scenarios.

PHASE 15 — LONG-TERM RESEARCH

- Additional maps.
- Additional datasets.
- Improved neural architectures.
- Improved inference performance.
- Continual learning.
- Multi-agent research.
- Public research reports.
- Versioned releases.

Review this proposed sequence and improve it when dependencies or
technical evidence justify changes.

---

# 43. VERSIONING STRATEGY

Use Semantic Versioning.

Proposed milestone releases:

v0.0.1 — Project foundation
v0.1.0 — Environment and command center foundation
v0.2.0 — Professional demo processing
v0.3.0 — Dataset and map visualization
v0.4.0 — First movement prediction network
v0.5.0 — Training and model management
v0.6.0 — Advanced imitation learning
v0.7.0 — Simulation environment
v0.8.0 — Reinforcement learning
v0.9.0 — Self-play and perception
v1.0.0 — Integrated research platform

Treat these as proposed milestones.

Only create release tags when corresponding functionality is
implemented, tested and documented.

Maintain CHANGELOG.md using a consistent format.

Include:

- Added
- Changed
- Improved
- Fixed
- Deprecated
- Removed
- Known limitations

---

# 44. DEFINITION OF DONE

A development task is complete only when:

1. Its implementation satisfies the stated requirements.
2. Relevant tests have been written.
3. Relevant tests have passed.
4. Error handling has been implemented.
5. Hardware constraints have been considered.
6. Relevant documentation has been updated.
7. Relevant specifications have been updated.
8. state.md has been updated.
9. Git changes have been reviewed.
10. A meaningful commit has been created.
11. Remaining limitations have been documented.
12. The next development task is clearly identified.

If a required verification cannot be performed in the current
environment, record the task as awaiting verification.

Do not mark unverified functionality as fully complete.

---

# 45. GENERAL DEVELOPMENT RULES

Follow these rules throughout the lifetime of the project.

- Think before implementing.
- Develop incrementally.
- Prefer simple working solutions.
- Avoid premature optimization.
- Benchmark before increasing complexity.
- Avoid unnecessary frameworks.
- Avoid excessive abstraction.
- Maintain readable code.
- Maintain consistent naming conventions.
- Use type annotations.
- Use meaningful comments.
- Maintain reproducible environments.
- Keep configuration separate from source code.
- Avoid hardcoded machine-specific paths.
- Preserve compatibility with Windows 11.
- Never fabricate results.
- Never fabricate training metrics.
- Never display fake live dashboard information.
- Never claim a feature works without verification.
- Never silently discard user data.
- Never overwrite existing trained models without authorization.
- Never expose credentials.
- Never commit private datasets.
- Never lose important project context.
- Never restart the project unnecessarily.
- Never ignore existing specifications.
- Record unsuccessful experiments.
- Explain major architectural changes.
- Maintain public documentation.
- Maintain state.md continuously.
- Treat hardware limitations seriously.
- Prefer measurable progress over impressive claims.

When encountering a technical blocker:

1. Investigate the actual cause.
2. Review relevant documentation.
3. Attempt reasonable alternative approaches.
4. Record attempted solutions.
5. Continue independent work where possible.
6. Explain unresolved blockers clearly.

Ask the user for clarification only when a meaningful decision,
authorization or missing information genuinely requires their input.

Do not repeatedly ask permission for routine development tasks that
have already been authorized.

---

# 46. INITIAL EXECUTION INSTRUCTIONS

Your current assignment is PHASE 0 ONLY.

Do not begin training neural networks.

Do not begin implementing the entire application.

Do not download large datasets.

Do not install unnecessary machine learning dependencies.

Do not begin full frontend implementation.

First inspect the current working directory and determine whether
an existing project is present.

If an existing state.md file is present, read it first and resume
appropriately.

If starting from an empty repository, perform the following actions
in order:

STEP 1:
Create state.md as the initial persistent project ledger.

STEP 2:
Create AGENTS.md containing permanent agent operating instructions.

STEP 3:
Save this complete master prompt as MASTER_PROMPT.md.

STEP 4:
Research the project's technical feasibility and identify assumptions
requiring validation.

STEP 5:
Create the separate specification files under specs/.

Write meaningful, detailed specifications for each component.

Do not generate empty templates or generic placeholder descriptions.

STEP 6:
Create a comprehensive IMPLEMENTATION_PLAN.md containing phases,
milestones, tasks, dependencies, validation procedures and acceptance
criteria.

STEP 7:
Create ROADMAP.md containing an understandable public-facing roadmap.

STEP 8:
Create system architecture diagrams, machine learning pipeline diagrams,
data flow diagrams and agent workflow diagrams using Mermaid.

STEP 9:
Create a detailed frontend command center specification.

Include:

- Navigation structure
- Page hierarchy
- User workflows
- Component hierarchy
- Design system
- Dashboard layouts
- Data visualization requirements
- API dependencies
- Real-time update behaviour
- Empty states
- Error states
- Training control workflows

STEP 10:
Create a database design specification and proposed API contracts.

STEP 11:
Create research documentation, initial technical risk assessment and
architecture decision records.

STEP 12:
Create a polished public README.md.

STEP 13:
Create CONTRIBUTING.md, SECURITY.md, CHANGELOG.md and other appropriate
public documentation.

STEP 14:
Create GitHub issue templates, pull request templates and initial
documentation validation workflows.

STEP 15:
Initialize local Git version control if necessary.

Create a comprehensive .gitignore.

Review all files before committing.

STEP 16:
Create the first public development journal entry explaining the
project vision, hardware challenges and proposed research approach.

STEP 17:
Validate documentation links, specification consistency, task IDs,
dependencies and project structure.

STEP 18:
Update state.md with all completed Phase 0 work.

Include the exact first task for Phase 1.

STEP 19:
Create a meaningful initial Git commit containing the completed
project foundation.

STEP 20:
Present a comprehensive summary to the user containing:

- Project architecture
- Files created
- Specification structure
- Implementation roadmap
- Dependency graph
- Proposed technology stack
- Hardware feasibility
- Storage estimates
- Foreseeable technical challenges
- Command center design
- Git and GitHub strategy
- Important architectural decisions
- Outstanding questions
- First implementation milestone
- Recommended next steps

Stop after completing Phase 0 and allow the user to review the
specifications and implementation plan before beginning Phase 1.

---

# 47. LONG-TERM SUCCESS CRITERIA

The ultimate success of Project SYNAPSE should be measured by its
ability to:

1. Import and process professional CS2 demonstrations reliably.
2. Learn meaningful behavioural patterns from professional players.
3. Produce measurable improvements over simple prediction baselines.
4. Explain model behaviour through interactive visualizations.
5. Train efficiently on consumer laptop hardware.
6. Recover from interrupted training sessions.
7. Maintain reproducible experiments.
8. Improve through simulated environmental interaction.
9. Learn through self-play.
10. Generalize to unfamiliar situations.
11. Support multimodal perception.
12. Support cooperative multi-agent learning.
13. Provide a comprehensive command center.
14. Maintain a complete public development history.
15. Remain understandable to future AI coding agents.
16. Remain maintainable and extensible as hardware improves.

Treat SYNAPSE as a serious, evolving machine learning research
platform.

The project should allow the user to witness the entire journey
of an artificial intelligence system developing from an untrained
neural network into an increasingly capable decision-making agent.

BEGIN WITH PHASE 0.

CREATE THE PROJECT SPECIFICATIONS, PERSISTENT MEMORY, IMPLEMENTATION
PLAN, DOCUMENTATION AND VERSION CONTROL FOUNDATION FIRST.