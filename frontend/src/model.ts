export type Preset = "quick" | "standard" | "extended";
export type Action = "pause" | "resume" | "retry" | "stop";
export type JobState =
  | "QUEUED"
  | "PREPARING"
  | "RUNNING"
  | "PAUSING"
  | "PAUSED"
  | "STOPPING"
  | "STOPPED"
  | "COMPLETED"
  | "FAILED"
  | "INTERRUPTED";
export type Settings = {
  schema: 1;
  revision: number;
  default_preset: Preset;
  sample_seconds: 1 | 2 | 5;
  compact: boolean;
  educational: boolean;
  temperature_alert_c: number;
  free_space_alert_gb: number;
};
export type Preferences = Omit<Settings, "schema" | "revision">;
export type Job = {
  id: string;
  parent_id: string | null;
  kind: "synthetic_motion";
  preset: Preset;
  state: JobState;
  revision: number;
  attempt_id: string | null;
  generation: number;
  created_at: string;
  updated_at: string;
  heartbeat: string | null;
  progress: { completed: number; total: number; unit: "blocks" };
  allowed_actions: Action[];
  queue_position: number | null;
  blocked: string | null;
  fault: string | null;
  warnings: string[];
  artifact: {
    id: string;
    status: "ready" | "missing" | "corrupt";
    bytes: number;
    digest: string;
    windows: number;
    mean_error_mm: number | null;
  } | null;
};
export type LogEntry = {
  cursor: string;
  previous_cursor: string;
  kind: string;
  job_id: string | null;
  revision: number;
  state: JobState | null;
  completed: number | null;
  code: string | null;
  created_at: string;
};
export type Events = { items: LogEntry[]; event_cursor: string; has_more: boolean };
export type Snapshot = {
  schema: 1;
  event_cursor: string;
  jobs: Job[];
  logs: LogEntry[];
  counts: Partial<Record<JobState, number>>;
  active: number;
  active_imports: number;
  registered_demos: number;
  total: number;
  settings: Settings;
  system: {
    version: string;
    status: "ready" | "degraded";
    issue: string | null;
    observed_at: string;
    capabilities: Record<string, string | null>;
  };
};
export type Receipt = {
  schema: 1;
  job_id: string | null;
  accepted_revision: number;
  action: string;
};
export type Page<T> = { items: T[]; next_cursor: string | null };
export function sentence(value: string) {
  const text = value.toLowerCase().replaceAll("_", " ");
  return text.charAt(0).toUpperCase() + text.slice(1);
}
const localTime = new Intl.DateTimeFormat("en-GB", {
  hour: "2-digit",
  minute: "2-digit",
  second: "2-digit",
  hour12: false,
});
export function when(value: string | null) {
  return value ? localTime.format(new Date(value)) : "Unavailable";
}
export function bytes(value: number | null, base = 1000) {
  if (value === null) return "Unavailable";
  const units = base === 1000 ? ["B", "kB", "MB", "GB", "TB"] : ["B", "KiB", "MiB", "GiB", "TiB"];
  let i = 0;
  while (i < units.length - 1 && Math.abs(value) >= base ** (i + 1)) i++;
  const rounded = Number((value / base ** i).toFixed(i ? 2 : 0));
  return `${rounded} ${units[i]}`;
}
export function follow(cursor: string, events: LogEntry[]): string | null {
  let current = cursor;
  for (const event of events) {
    const [scope, pos, overflow] = current.split(".");
    const [newScope, next, extra] = event.cursor.split(".");
    if (
      !scope ||
      overflow !== undefined ||
      extra !== undefined ||
      scope !== newScope ||
      !pos ||
      !next ||
      !/^\d+$/.test(next) ||
      !/^\d+$/.test(pos)
    )
      return null;
    if (BigInt(next) <= BigInt(pos)) continue;
    if (event.previous_cursor !== current || BigInt(next) !== BigInt(pos) + 1n) return null;
    current = event.cursor;
  }
  return current;
}
export function delay(attempt: number, random = Math.random()) {
  return Math.min(30000, 1000 * 2 ** Math.min(attempt, 5) * (0.85 + random * 0.3));
}
