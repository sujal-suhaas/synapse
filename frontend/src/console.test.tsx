import { renderToStaticMarkup as render } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { Unavailable } from "./Shell";
import { bytes, delay, follow, type Job, type LogEntry, type Settings } from "./model";
import { known, routeFor, routes } from "./navigation";
import { JobResult, description, matches } from "./operations/Jobs";
import { changedValues, validLimit } from "./operations/Settings";
import { blocks } from "./operations/Controls";

const event = (cursor: string, previous: string): LogEntry => ({
  cursor,
  previous_cursor: previous,
  job_id: null,
  state: null,
  kind: "settings.changed",
  revision: 2,
  code: null,
  completed: null,
  created_at: "2000-01-01T00:00:00Z",
});
const values: Settings = {
  schema: 1,
  revision: 3,
  compact: false,
  educational: true,
  free_space_alert_gb: 80,
  temperature_alert_c: 75,
  default_preset: "quick",
  sample_seconds: 2,
};
const job: Job = {
  id: "0123456789abcdef".repeat(2),
  parent_id: null,
  attempt_id: null,
  generation: 1,
  kind: "synthetic_motion",
  preset: "quick",
  state: "COMPLETED",
  revision: 4,
  created_at: "2000-01-01T00:00:00Z",
  updated_at: "2000-01-01T00:00:12Z",
  heartbeat: null,
  progress: { completed: 24, total: 24, unit: "blocks" },
  allowed_actions: [],
  warnings: [],
  fault: null,
  queue_position: null,
  blocked: null,
  artifact: null,
};

describe("durable stream", () => {
  it("accepts adjacent updates and ignores duplicate deliveries", () => {
    const first = event("a.2", "a.1");
    expect(follow("a.1", [first, first, event("a.3", "a.2")])).toBe("a.3");
    expect(follow("a.3", [first])).toBe("a.3");
    expect(description(first)).toContain("revision 2");
  });
  it("requires recovery on gaps, a restore or malformed cursors", () => {
    for (const cursor of ["a.3", "b.2", "a.2.more", "a.2.", ".2", "a.bad", "a.-1"])
      expect(follow("a.1", [event(cursor, "a.1")])).toBeNull();
    expect(follow("a.1", [event("a.2", "a.0")])).toBeNull();
  });
  it("compares large cursor positions without rounding and caps backoff", () => {
    const cursor = "a.9007199254740992";
    expect(follow(cursor, [event("a.9007199254740993", cursor)])).toBe("a.9007199254740993");
    expect(delay(0, 0.5)).toBe(1000);
    expect(delay(100, 1)).toBe(30000);
  });
});
describe("operator views", () => {
  it("resolves all workspaces and explains unavailable deep links", () => {
    expect(new Set(routes.map((r) => r.path)).size).toBe(18);
    expect(routeFor("/transfer")).toMatchObject({ name: "Transfer", group: "Evidence" });
    expect(routeFor("/teams")).toMatchObject({ name: "Teams", group: "Interaction" });
    for (const r of routes) {
      expect(known(r.path)).toBe(true);
      expect(routeFor(r.path)).toBe(r);
      if (r.phase) {
        const markup = render(<Unavailable route={r} />);
        expect(markup).toContain(`Planned for Phase ${r.phase}`);
        expect(markup).toContain("Back to overview");
        expect(markup).not.toContain("<button");
      }
    }
    expect(render(<Unavailable route={routeFor("/<svg>")} />)).not.toContain("/<svg>");
  });
  it("keeps missing values distinct from measured zeros", () => {
    expect(bytes(null)).toBe("Unavailable");
    expect(bytes(0)).toBe("0 B");
    expect(bytes(10 ** 9)).toBe("1 GB");
    expect(bytes(6 * 1024 ** 3, 1024)).toBe("6 GiB");
    expect(bytes(1024 ** 2 - 1024, 1024)).toBe("1023 KiB");
  });
  it("never draws a diagnostic value for absent or corrupt evidence", () => {
    expect(render(<JobResult job={job} />)).toBe("");
    const artifact = {
      status: "corrupt" as const,
      id: job.id,
      windows: blocks.quick * 128,
      mean_error_mm: null,
      digest: "0".repeat(64),
      bytes: 45,
    };
    const bad = render(<JobResult job={{ ...job, artifact }} />);
    expect(bad).toContain("cannot be verified");
    expect(bad).not.toContain("mm");
    const ready = render(
      <JobResult
        job={{ ...job, artifact: { ...artifact, status: "ready", mean_error_mm: 0 } }}
      />,
    );
    expect(ready).toContain("0.00 mm");
    expect(ready).toContain("3,072");
  });
  it("checks a dense history without mutating the source", () => {
    const records = Array.from({ length: 200 }, (_, n) => ({
      ...job,
      id: String(n).padStart(32, "0"),
    }));
    expect(records.filter((row) => matches(row, "COMPLETED", " QUick "))).toHaveLength(200);
    expect(records.filter((row) => matches(row, "PAUSED", ""))).toHaveLength(0);
    expect(records.filter((row) => matches(row, "", "0199"))).toHaveLength(1);
  });
  it("sends only reviewed differences and retains independent future values", () => {
    const edits = changedValues(values, {
      compact: false,
      educational: false,
      sample_seconds: 1,
    });
    expect(edits).toEqual({ educational: false, sample_seconds: 1 });
    const newer = { ...values, compact: true, sample_seconds: 1 as const };
    expect(changedValues(newer, edits)).toEqual({ educational: false });
    expect(changedValues(newer, {})).toEqual({});
    for (const v of [59, 80.5, Number.NaN, Infinity]) expect(validLimit(v, 60, 80)).toBe(false);
    for (const v of [60, 75, 80]) expect(validLimit(v, 60, 80)).toBe(true);
  });
});
