import { ListFilter, Route, Search, Timer } from "lucide-react";
import { useState } from "react";
import { type ConsoleState, ask, message } from "../connection";
import { Empty, Go, PageTitle, Status } from "../components";
import {
  bytes,
  sentence,
  when,
  type Job,
  type LogEntry,
  type Snapshot,
  type Page,
} from "../model";
import { Commands, Start } from "./Controls";

export type Workspace = { info: Snapshot; service: ConsoleState };
export const short = (id: string) => id.slice(0, 7);
const localDateTime = new Intl.DateTimeFormat("en-GB", {
  day: "numeric",
  month: "short",
  hour: "2-digit",
  minute: "2-digit",
  second: "2-digit",
});
export function clock(value: string) {
  return localDateTime.format(new Date(value));
}

export function description(log: LogEntry) {
  if (log.kind === "settings.changed") return `Preferences updated · revision ${log.revision}`;
  if (log.kind === "artifact.unavailable") return `Output ${log.code ?? "unavailable"}`;
  if (log.kind === "job.progress") return `Block ${log.completed} saved`;
  if (log.kind === "job.blocked") return `Waiting · ${sentence(log.code ?? "resource busy")}`;
  return log.state
    ? `Motion check · ${sentence(log.state)}`
    : sentence(log.kind.replaceAll(".", " "));
}
export function Activity({ info }: { info: Snapshot }) {
  const events = info.logs
    .filter(
      (log, i, all) =>
        log.kind !== "job.progress" || all.findIndex((e) => e.job_id === log.job_id) === i,
    )
    .slice(0, 5);
  return (
    <section className="panel pad activity">
      <div className="between">
        <h2>Recent activity</h2>
        <small>Local time</small>
      </div>
      {events.length === 0 ? (
        <Empty
          title="No events recorded"
          body="Worker updates and preference changes will appear here."
        />
      ) : (
        <ol>
          {events.map((log) => (
            <li key={log.cursor}>
              <time dateTime={log.created_at} title={clock(log.created_at)}>
                {when(log.created_at)}
              </time>
              <span>{description(log)}</span>
              {log.job_id && <code>{short(log.job_id)}</code>}
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}
const reasons: Record<string, string> = {
  monitor_starting: "Waiting for the first hardware check.",
  monitor_unavailable: "No recent memory reading. Check Hardware before resuming.",
  thermal_throttle:
    "GPU thermal slowdown. Check Hardware and allow the device to cool before resuming.",
  power_brake: "The device reported a power limit. Check Hardware before resuming.",
  system_memory: "Available RAM fell below the headroom limit. Wait for memory to recover.",
  cpu_busy: "The CPU slot is occupied. This job will start when it is free.",
  reservation_busy: "Another task holds a reservation. The worker will check again.",
  storage_pressure: "Review the available storage and pending reservations before continuing.",
  heartbeat_stale: "No heartbeat for over 15 seconds. Check the launcher before restarting.",
};
export function JobResult({ job }: { job: Job }) {
  const output = job.artifact;
  if (!output) return null;
  if (output.status !== "ready" || output.mean_error_mm === null)
    return (
      <p className="error">
        Output {output.status}. The result cannot be verified. Preserve this job and run a new
        check.
      </p>
    );
  return (
    <p className="job-result">
      <strong>{output.mean_error_mm.toFixed(2)} mm</strong> mean absolute error ·{" "}
      {output.windows.toLocaleString("en-US")} generated paths
    </p>
  );
}

export function JobCard({
  job,
  service,
  detail = true,
}: {
  job: Job;
  service: ConsoleState;
  detail?: boolean;
}) {
  const { completed, total } = job.progress;
  const alerts = [job.blocked, job.fault, ...job.warnings].filter((v): v is string => v !== null);
  return (
    <article className="job" aria-label={`Motion check ${short(job.id)}`}>
      <div className="between">
        <div className="job-name">
          <Route aria-hidden />
          <h3>{sentence(job.preset)} motion check</h3>
          <code>{short(job.id)}</code>
        </div>
        <Status state={job.state} />
      </div>
      <div className="job-progress">
        <progress value={completed} max={total} aria-label="Confirmed blocks" />
        <span>
          {completed} / {total} blocks
        </span>
      </div>
      {job.queue_position && <p>Queue position {job.queue_position}</p>}
      {alerts.map((code) => (
        <p className="warning" key={code}>
          {reasons[code] ?? `${sentence(code)}. Review the last saved block before continuing.`}
        </p>
      ))}
      <JobResult job={job} />
      <div className="between row-bottom">
        <small>
          <Timer size={15} aria-hidden /> Updated {clock(job.updated_at)}
        </small>
        <Commands job={job} service={service} />
      </div>
      {detail && (
        <details>
          <summary>Job details</summary>
          <dl className="facts">
            <dt>Job ID</dt>
            <dd>
              <code>{job.id}</code>
            </dd>
            {job.parent_id && (
              <>
                <dt>Retry of</dt>
                <dd>
                  <code>{job.parent_id}</code>
                </dd>
              </>
            )}
            <dt>Created</dt>
            <dd>{clock(job.created_at)}</dd>
            <dt>Attempt</dt>
            <dd>{job.generation || "Awaiting worker"}</dd>
            <dt>Last heartbeat</dt>
            <dd>{job.heartbeat ? clock(job.heartbeat) : "None received"}</dd>
            <dt>Saved boundary</dt>
            <dd>{completed * 128} paths</dd>
            <dt>Revision</dt>
            <dd>{job.revision}</dd>
            {job.artifact && (
              <>
                <dt>Output</dt>
                <dd>
                  {sentence(job.artifact.status)} · {bytes(job.artifact.bytes)}
                </dd>
                <dt>SHA-256</dt>
                <dd>
                  <code>{job.artifact.digest}</code>
                </dd>
              </>
            )}
          </dl>
          {service.snapshot?.settings.educational && (
            <p className="hint">
              The check adds the absolute distance between each forecast and the generated
              endpoint, then divides by the number of paths. A smaller error means a closer
              forecast on this fixed sample. Compare the same preset after a restart to check
              reproducibility.
            </p>
          )}
        </details>
      )}
    </article>
  );
}

export function Current({ info, service }: Workspace) {
  const job = info.jobs[0];
  return (
    <section className="panel pad">
      <div className="between">
        <h2>{info.active ? "Job monitor" : "Latest job"}</h2>
        <Go href="/jobs">All jobs</Go>
      </div>
      {job ? (
        <JobCard job={job} service={service} key={job.id} detail={false} />
      ) : (
        <div className="first-job">
          <Route size={31} aria-hidden />
          <Empty
            title="Ready for a motion check"
            body="Test the CPU worker with generated paths. Start with the quick preset to check progress, pause and recovery."
          />
        </div>
      )}
    </section>
  );
}
export function matches(job: Job, filter: string, query: string) {
  return (
    (!filter || job.state === filter) &&
    `${job.id} ${job.preset} ${job.state.toLowerCase()}`.includes(query.trim().toLowerCase())
  );
}

function History({ service }: { service: ConsoleState }) {
  const [data, setData] = useState<Page<Job> | null>(null);
  const [observed, setObserved] = useState<string | null>(null);
  const stale = !!data && observed !== service.snapshot?.event_cursor;
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  async function load(cursor: string | null) {
    setBusy(true);
    setError("");
    try {
      setData(
        await ask<Page<Job>>(
          `/jobs?limit=20${cursor ? `&after=${encodeURIComponent(cursor)}` : ""}`,
        ),
      );
      setObserved(service.snapshot?.event_cursor ?? null);
    } catch (e) {
      setError(message(e));
    } finally {
      setBusy(false);
    }
  }
  return (
    <section className="panel pad">
      <div className="between">
        <h2>Complete job history</h2>
        <div className="actions">
          <button type="button" disabled={busy} onClick={() => void load(null)}>
            {data ? "Refresh from newest" : "Browse history"}
          </button>
          {data?.next_cursor && (
            <button
              type="button"
              disabled={busy || stale}
              onClick={() => void load(data.next_cursor)}
            >
              Older jobs
            </button>
          )}
        </div>
      </div>
      <p className="hint">
        {stale
          ? "The catalog changed. Refresh to browse newer records or issue a command."
          : "Pages are ordered by creation time."}
      </p>
      {error && (
        <p role="alert" className="error">
          {error}
        </p>
      )}
      {data?.items.map((j) => (
        <JobCard key={j.id} job={j} service={stale ? { ...service, disabled: true } : service} />
      ))}
    </section>
  );
}

export function Jobs({ info, service }: Workspace) {
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState("");
  const rows = info.jobs.filter((j) => matches(j, filter, query));
  return (
    <>
      <PageTitle
        title="Jobs"
        description="One local CPU worker. Jobs continue when you close this tab."
      >
        <Start service={service} />
      </PageTitle>
      <div className="stack">
        <section className="panel pad">
          <div className="between">
            <h2>Motion checks</h2>
            <small>
              {info.active} active · {info.total} total
            </small>
          </div>
          {info.total === 0 ? (
            <Empty
              title="No checks yet"
              body="Choose New motion check to run a short diagnostic with generated paths. Each block saves a recovery point."
            />
          ) : (
            <>
              <div className="filters">
                <label>
                  <Search size={17} aria-hidden />
                  <input
                    type="search"
                    aria-label="Filter jobs"
                    placeholder="Filter by ID or preset"
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                  />
                </label>
                <label>
                  <ListFilter size={17} aria-hidden />
                  <select
                    aria-label="Job state"
                    value={filter}
                    onChange={(e) => setFilter(e.target.value)}
                  >
                    <option value="">All states</option>
                    {Array.from(new Set([...Object.keys(info.counts), filter]))
                      .filter(Boolean)
                      .sort()
                      .map((s) => (
                        <option value={s} key={s}>
                          {sentence(s)}
                        </option>
                      ))}
                  </select>
                </label>
                <small>
                  {rows.length} of {info.jobs.length} recent jobs
                </small>
              </div>
              {rows.map((job) => (
                <JobCard key={job.id} job={job} service={service} />
              ))}
              {!rows.length && (
                <Empty title="No matches" body="Try another ID, preset or job state.">
                  <button
                    type="button"
                    onClick={() => {
                      setQuery("");
                      setFilter("");
                    }}
                  >
                    Clear filters
                  </button>
                </Empty>
              )}
            </>
          )}
        </section>
        {info.total > info.jobs.length && <History service={service} />}
      </div>
    </>
  );
}
