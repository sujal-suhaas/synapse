import {
  ArrowUpRight,
  ChevronRight,
  CircleCheck,
  CircleDashed,
  GitCommitHorizontal,
} from "lucide-react";
import { useProject, type Tracker, type Task } from "./data";
import type { Workspace } from "./Jobs";
import { sentence, when } from "../model";
import { FeedStatus } from "./FeedStatus";
import { PageTitle } from "../components";
import { routes } from "../navigation";

export function Roadmap() {
  return (
    <section className="panel pad">
      <h2>Upcoming workspaces</h2>
      <p className="subline">Open a planned workspace to check its prerequisites.</p>
      <div className="roadmap">
        {routes
          .filter((r) => r.phase)
          .sort((a, b) => (a.phase ?? 0) - (b.phase ?? 0))
          .map(({ icon: Icon, phase, name, path }) => (
            <a href={path} key={path}>
              <Icon size={18} aria-hidden />
              <span>{name}</span>
              <small>Phase {phase}</small>
              <ChevronRight size={16} aria-hidden />
            </a>
          ))}
      </div>
    </section>
  );
}

const phases = [
  "Project foundation",
  "Local environment",
  "Command center foundation",
  "Demo intake",
  "Demo parsing and visualization",
  "Dataset engineering",
  "First neural network",
  "Training command center",
  "Advanced imitation",
  "Original simulation",
  "Reinforcement learning",
  "Self-play",
  "Computer vision",
  "Multi-agent intelligence",
  "Offline evaluation",
  "Long-term research",
];
const issues = {
  K01: "Professional training data needs written clearance. Importing a demo never authorizes training.",
  K05: "The laptop qualification covers the measured Phase 1 workload. Each new workload needs a separate resource check.",
  K07: "The console retains up to 64 runs. Archives keep their files. Duplicate a run if its code binding has changed.",
  K14: "The repository is public with no license or release tag. Licensing is still an owner decision.",
};
const repo = "https://github.com/sujal-suhaas/synapse";
const branch = `${repo}/blob/feat/phase-15/`;
const evidence = [
  ["P15-M01-T001", "CPU inference study", "docs/experiments/inference.md"],
  ["P15-M02-T001", "Readiness and recovery", "docs/development/readiness.md"],
  ["P14-M01-T001", "Offline mappings", "docs/research/transfer.md"],
  ["P14-M02-T001", "Transfer limits", "docs/experiments/transfer.md"],
  ["P13-M01-T002", "Team results", "docs/experiments/recorded-teams.md"],
  ["P13-M02-T001", "Team replay", "docs/tutorials/teams.md"],
  ["P12-M01-T001", "Practice controls", "docs/tutorials/vision.md"],
  ["P12-M02-T001", "Beacon comparison", "docs/experiments/beacon.md"],
  ["P11-M01-T002", "Duel tournament", "docs/experiments/meridian.md"],
  ["P11-M02-T001", "Arena playback", "docs/tutorials/arena.md"],
  ["P10-M02-T001", "CPU policy comparison", "docs/experiments/relay-policy.md"],
  ["P10-M02-T002", "Advancement gates", "specs/13-curriculum-learning.md"],
  ["P9-M01-T001", "Relay world", "specs/17-simulation-engine.md"],
  ["P9-M02-T001", "Playback and measurements", "docs/tutorials/simulation.md"],
  ["P8-M01-T001", "Speed label checks", "docs/research/speed-labels.md"],
  ["P8-M02-T001", "Specialist comparison", "docs/experiments/behavior.md"],
  ["P7-M01-T001", "Train and inspect a forecast", "docs/tutorials/training.md"],
  ["P6-M02-T002", "Movement review", "docs/experiments/movement-review.md"],
  ["P5-M01-T001", "Match partitions", "specs/08-dataset-engineering.md"],
  ["P3-M01-T003", "Approved package downloads", "docs/tutorials/download-hltv.md"],
  ["P4-M02-T001", "Check the coordinate grid", "docs/tutorials/calibration.md"],
  ["P4-M01-T001", "Parser review", "docs/research/parser-audit.md"],
  ["P3-M01-T001", "Review a source", "docs/tutorials/source-review.md"],
  ["P3-M01-T002", "Local demo intake", "docs/tutorials/demo-intake.md"],
  ["P3-M02-T001", "How duplicate imports work", "docs/devlogs/005-demo-intake.md"],
  ["P2-M01-T001", "SQLite and durable jobs", "docs/decisions/ADR-006-sqlite-metadata-storage.md"],
  ["P2-M01-T002", "Local API and session recovery", "docs/api/local-v1.md"],
  ["P2-M02-T001", "Browser interface decision", "docs/decisions/ADR-005-react-command-center.md"],
  ["P2-M02-T002", "Operating the console", "docs/tutorials/command-center.md"],
  ["P1-M03-T001", "Why time ten minutes?", "docs/devlogs/003-batch-size.md"],
] as const;
const reviewed: Record<string, string> = {
  a5958ac90ddb5411d6edad11ed331109396377ac: "P4-M02-T001 · Generated calibration",
  ab0e29fcdf230ea38470ff6a8af551434e15a302: "P3-M02-T001 · Demo registry",
  a1e552d36883c703016ff78b5a9610a6ce8ca607: "P3-M01-T002 · Local import worker",
  "6ca5fd8ee268fa47aa9b6a54f28ae8f86621faaa": "P3-M01-T001 · Source permissions",
  "8550b563150c82b53e71fa5a13ed2c0a2d6c024b": "P2-M02-T002 · Console measurements",
  "9708b8bdaf671112052cc8ac08eb5d4a0a7133dd": "P2-M02-T001 · Browser shell",
  "43a882a6d1e58fc0caefcaa8c7dd8dc73a9d1b79": "P2-M01-T002 · Local sessions",
  "1d9d92eca6ab86550a3868b2195d436429d7fe78": "P2-M01-T001 · Recoverable jobs",
  "6f5bf3fa78e78efd5da59a6eb513b85b5eceb062": "P1-M03-T001 · Laptop measurements",
};

function Tasks({ items }: { items: Task[] }) {
  return (
    <ul className="task-list">
      {items.map((task) => {
        const Icon = task.status === "COMPLETED" ? CircleCheck : CircleDashed;
        return (
          <li key={task.id} data-done={task.status === "COMPLETED"}>
            <Icon size={16} aria-hidden />
            <code>{task.id}</code>
            <span>{task.title}</span>
            <small>{sentence(task.status)}</small>
          </li>
        );
      })}
    </ul>
  );
}

function Milestones({ data }: { data: Tracker }) {
  const current = data.tasks.filter((task) => task.id.startsWith("P15-"));
  const done = current.filter((task) => task.status === "COMPLETED").length;
  const total = data.tasks.filter((task) => task.status === "COMPLETED").length;
  const pending = data.tasks.find((t) => t.status !== "COMPLETED" && t.status !== "DEFERRED");
  return (
    <section className="panel pad milestones">
      <div className="between">
        <h2>Phase 15 · Long-term research</h2>
        {current.length > 0 && (
          <small>
            {done} complete · {current.filter((task) => task.status === "BLOCKED").length} blocked
          </small>
        )}
      </div>
      {!current.length ? (
        <p className="warning subline">
          The local plan is missing or differs from its reviewed structure. Check
          IMPLEMENTATION_PLAN.md.
        </p>
      ) : (
        <>
          <Tasks items={current} />
          {pending && (
            <p className="next">
              Next open task · <strong>{pending.id}</strong> · {pending.title}
            </p>
          )}
          <details className="all-phases">
            <summary>
              Full plan · {total} of {data.tasks.length} tasks complete
            </summary>
            {phases.map((name, index) => {
              const tasks = data.tasks.filter((t) => t.id.startsWith(`P${index}-`));
              return (
                <details key={name}>
                  <summary>
                    Phase {index} · {name}
                  </summary>
                  <Tasks items={tasks} />
                </details>
              );
            })}
          </details>
        </>
      )}
    </section>
  );
}

function Sources({ data }: { data: Tracker }) {
  return (
    <section className="panel pad sources">
      <h2>Source revision</h2>
      {data.revisions[0] && (
        <div className="revision">
          <GitCommitHorizontal size={19} />
          <code>{data.revisions[0].slice(0, 12)}</code>
        </div>
      )}
      <p>
        {data.source === "matched"
          ? "The local plan and ledger match this commit."
          : data.source === "local_edits"
            ? "Local edits differ from this commit. Statuses reflect the reviewed fields in the working files."
            : "Git metadata or public documents could not be verified."}
      </p>
      {data.source !== "matched" && (
        <p className="hint">
          Last verified reference · <code>{data.last_verified.slice(0, 12)}</code>
        </p>
      )}
      <h3>Reviewed commits</h3>
      {data.revisions
        .filter((id) => id in reviewed)
        .map((id) => (
          <a key={id} href={`${repo}/commit/${id}`} target="_blank" rel="noreferrer">
            <code>{id.slice(0, 7)}</code>
            {reviewed[id]}
            <ArrowUpRight size={15} />
          </a>
        ))}
      {!data.revisions.some((id) => id in reviewed) && (
        <p className="hint">No recent commit matches the public reference list.</p>
      )}
      <h3>Decisions and journal</h3>
      {evidence.map(([task, name, doc]) => (
        <a key={doc} href={branch + doc} target="_blank" rel="noreferrer">
          <span>
            <small>{task}</small>
            {name}
          </span>
          <ArrowUpRight size={15} />
        </a>
      ))}
      <p className="hint">These references open the public repository on GitHub.</p>
    </section>
  );
}

export function Project({ service }: Workspace) {
  const feed = useProject(service.state === "connected");
  const data = feed.data;
  return (
    <>
      <PageTitle
        title="Project"
        description={
          data
            ? `Development tracker · Last checked at ${when(data.observed_at)}`
            : "Development tracker"
        }
      />
      <FeedStatus feed={feed} title="Project tracker" />
      <div className="tracker-grid">
        <div className="stack">
          {data && (
            <>
              <Milestones data={data} />
              <section className="panel pad">
                <h2>Known issues and decisions</h2>
                {!data.ledger_complete && (
                  <p className="warning">The public issue list is incomplete. Review state.md.</p>
                )}
                <dl className="issues">
                  {data.issues.map((id) => (
                    <div key={id}>
                      <dt>{id}</dt>
                      <dd>{issues[id]}</dd>
                    </div>
                  ))}
                </dl>
              </section>
            </>
          )}
          <Roadmap />
        </div>
        {data && <Sources data={data} />}
      </div>
    </>
  );
}
