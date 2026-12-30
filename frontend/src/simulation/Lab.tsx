import { useState, useEffect, useRef } from "react";
import { Play, Pause, StepForward, StepBack, RotateCcw, Download, Upload } from "lucide-react";
import { ApiError, type ConsoleState, message } from "../connection";
import { PageTitle } from "../components";
import { Course, type Episode, type Trace, type View, type Setup } from "./Course";
import { PolicyStudy } from "./PolicyStudy";
import "./lab.css";

const initial: Setup = {
  layout: "switchyard",
  mode: "escort",
  seed: 17,
  mirrored: false,
  cap: 288,
};
const controllers = {
  escort: "Reactive escort",
  courier: "Courier",
  direct: "Straight line",
  hold: "Hold position",
};
const courses = { switchyard: "Switchyard", foundry: "Foundry" };
const seconds = (s: number) => `${s.toFixed(2)} s`;
function save(trace: Trace) {
  const href = URL.createObjectURL(
    new Blob([JSON.stringify(trace)], { type: "application/json" }),
  );
  const a = document.createElement("a");
  a.href = href;
  a.download = `relay-${trace.layout}-${trace.seed}.json`;
  a.click();
  window.setTimeout(() => URL.revokeObjectURL(href), 3000);
}

export function Lab({ service }: { service: ConsoleState }) {
  const [draft, edit] = useState(initial);
  const [run, set] = useState<Episode>();
  const [fault, report] = useState("");
  const [at, seek] = useState(0);
  const [speed, rate] = useState(1);
  const [review, showReview] = useState(false);
  const [playing, play] = useState(false);
  const [trail, path] = useState(true);
  const [rays, show] = useState(true);
  const [verified, mark] = useState(false);
  const file = useRef<HTMLInputElement>(null);
  const started = useRef(false);
  const can = !service.disabled;
  async function load(source: Setup | Trace, view: View, keep = false, imported = false) {
    play(false);
    report("");
    try {
      const result = await service.mutate<Episode | { mismatch: number; version: string }>(
        "/simulation/episodes",
        { source, view },
      );
      if ("mismatch" in result) {
        report(
          `Replay stopped at frame ${result.mismatch}. State does not match ${result.version}. The prior episode is unchanged.`,
        );
        return;
      }
      const { layout, mode, seed, cap, mirrored } = result.trace;
      if (imported) edit({ layout, mode, seed, cap, mirrored });
      set(result);
      mark("actions" in source);
      seek(keep ? Math.min(at, result.steps) : 0);
    } catch (e) {
      report(
        e instanceof ApiError && e.status === 404 && e.code === "unsupported_operation"
          ? "This server lacks the simulation lab. When jobs are idle, quit the old console, restart it from the current checkout and pair again."
          : message(e),
      );
    }
  }
  const launch = useRef(load);
  launch.current = load;
  useEffect(() => {
    if (can && !started.current) {
      started.current = true;
      void launch.current(initial, "runner");
    }
  }, [can]);
  useEffect(() => {
    if (!playing || !run) return;
    let before = performance.now();
    let carry = 0;
    let id = 0;
    const update = (now: number) => {
      carry += ((now - before) * speed) / (run.course.dt * 1000);
      before = now;
      const steps = Math.floor(carry);
      if (steps > 0) {
        carry -= steps;
        seek((n) => Math.min(run.steps, n + steps));
      }
      id = requestAnimationFrame(update);
    };
    id = requestAnimationFrame(update);
    return () => cancelAnimationFrame(id);
  }, [playing, speed, run]);
  useEffect(() => {
    if (run && at >= run.steps) play(false);
  }, [at, run]);
  function jump(i: number) {
    play(false);
    seek(i);
  }
  const frame = run?.frames[at];
  const action = run?.trace.actions[at - 1];
  const events =
    run?.frames
      .slice(0, at + 1)
      .flatMap((f, index) => f.events.map((e) => ({ ...e, index })))
      .slice(-7)
      .reverse() ?? [];
  return (
    <div className="relay">
      <div className="study-tabs">
        <button type="button" aria-pressed={!review} onClick={() => showReview(false)}>
          Relay playback
        </button>
        <button
          type="button"
          aria-pressed={review}
          onClick={() => {
            play(false);
            showReview(true);
          }}
        >
          Policy study
        </button>
      </div>
      {review && <PolicyStudy />}
      <div hidden={review}>
        <PageTitle
          title="Simulation"
          description="Hold the relay for 0.75 seconds before the 18-second deadline."
        >
          <div className="relay-tools">
            <input
              hidden
              type="file"
              accept=".json,application/json"
              ref={file}
              aria-label="Episode file"
              onChange={async (e) => {
                const selected = e.target.files?.[0];
                e.target.value = "";
                if (!selected) return;
                try {
                  if (selected.size > 256 * 1024) throw new Error();
                  const trace: Trace = JSON.parse(await selected.text());
                  if (!trace || !Array.isArray(trace.actions) || !Array.isArray(trace.hashes))
                    throw new Error();
                  await load(trace, "runner", false, true);
                } catch {
                  report("Choose a recorded relay JSON file under 256 KiB.");
                }
              }}
            />
            <button type="button" disabled={!can} onClick={() => file.current?.click()}>
              <Upload aria-hidden />
              Open trace
            </button>
            <button type="button" disabled={!run} onClick={() => run && save(run.trace)}>
              <Download aria-hidden />
              Save trace
            </button>
          </div>
        </PageTitle>
        <form
          className="relay-settings"
          onSubmit={(e) => {
            e.preventDefault();
            void load(draft, run?.view === "spectator" ? "spectator" : "runner");
          }}
        >
          <label>
            Course
            <select
              value={draft.layout}
              onChange={(e) => edit({ ...draft, layout: e.target.value })}
            >
              {Object.entries(courses).map(([id, text]) => (
                <option key={id} value={id}>
                  {text}
                </option>
              ))}
            </select>
          </label>
          <label>
            Controller
            <select value={draft.mode} onChange={(e) => edit({ ...draft, mode: e.target.value })}>
              {Object.entries(controllers).map(([id, text]) => (
                <option key={id} value={id}>
                  {text}
                </option>
              ))}
            </select>
          </label>
          <label>
            Seed
            <input
              type="number"
              required
              min={0}
              max={999999}
              value={Number.isNaN(draft.seed) ? "" : draft.seed}
              onChange={(e) => edit({ ...draft, seed: e.target.valueAsNumber })}
            />
          </label>
          <label>
            Step limit
            <input
              type="number"
              required
              min={1}
              max={288}
              value={draft.cap || ""}
              onChange={(e) => edit({ ...draft, cap: e.target.valueAsNumber })}
            />
          </label>
          <label className="relay-toggle">
            <input
              type="checkbox"
              checked={draft.mirrored}
              onChange={(e) => edit({ ...draft, mirrored: e.target.checked })}
            />
            Mirror
          </label>
          <button type="submit" className="primary" disabled={!can}>
            Run episode
          </button>
          <button
            type="button"
            disabled={!can || !Number.isInteger(draft.seed) || !draft.cap}
            onClick={() => load(draft, "headless")}
          >
            Headless
          </button>
        </form>
        {fault && (
          <p role="alert" className="notice">
            {fault}
          </p>
        )}
        {!run ? (
          !fault && <p role="status">Preparing local course…</p>
        ) : (
          <section className="panel relay-panel">
            <div className="relay-header">
              <h2>
                {courses[run.trace.layout as keyof typeof courses]}{" "}
                <small>
                  · Seed {run.trace.seed} ·{" "}
                  {controllers[run.trace.mode as keyof typeof controllers]}
                </small>
              </h2>
              <div className="relay-tools">
                {(["runner", "spectator"] as const).map((v) => (
                  <button
                    type="button"
                    key={v}
                    disabled={!can}
                    aria-pressed={run.view === v}
                    onClick={() => load(run.trace, v, true)}
                  >
                    {v === "runner" ? "Runner view" : "Spectator"}
                  </button>
                ))}
              </div>
            </div>
            {frame ? (
              <div className="relay-grid">
                <section className="relay-screen">
                  <Course run={run} at={at} frame={frame} rays={rays} trail={trail} />
                  <div className="relay-strip">
                    <span className="runner-dot">Runner</span>
                    <span className="sentry-dot">Sentry</span>
                    <span className="goal-dot">Relay</span>
                    <label>
                      <input
                        type="checkbox"
                        checked={rays}
                        onChange={(e) => show(e.target.checked)}
                      />
                      Sight rays
                    </label>
                    <label>
                      <input
                        type="checkbox"
                        checked={trail}
                        onChange={(e) => path(e.target.checked)}
                      />
                      Trail
                    </label>
                  </div>
                  <div className="relay-transport">
                    <input
                      aria-label="Frame"
                      type="range"
                      min={0}
                      max={run.steps}
                      value={at}
                      onChange={(e) => jump(Number(e.target.value))}
                    />
                    <div className="relay-tools">
                      <button type="button" aria-label="Reset playback" onClick={() => jump(0)}>
                        <RotateCcw />
                      </button>
                      <button
                        type="button"
                        disabled={at === 0}
                        aria-label="Previous step"
                        onClick={() => jump(at - 1)}
                      >
                        <StepBack />
                      </button>
                      <button
                        type="button"
                        className="primary"
                        aria-label={playing ? "Pause" : "Play"}
                        onClick={() => {
                          if (at === run.steps) seek(0);
                          play(!playing);
                        }}
                      >
                        {playing ? <Pause /> : <Play />}
                      </button>
                      <button
                        type="button"
                        disabled={at === run.steps}
                        aria-label="Next step"
                        onClick={() => jump(at + 1)}
                      >
                        <StepForward />
                      </button>
                      <select
                        aria-label="Playback speed"
                        value={speed}
                        onChange={(e) => rate(Number(e.target.value))}
                      >
                        {[0.25, 0.5, 1, 2].map((v) => (
                          <option key={v} value={v}>
                            {v}×
                          </option>
                        ))}
                      </select>
                      <span>
                        {seconds(at * run.course.dt)} · {at} / {run.steps}
                      </span>
                    </div>
                  </div>
                </section>
                <aside className="relay-detail">
                  <div className="relay-status">
                    <h3>{at === run.steps ? run.outcome : playing ? "Playing" : "Paused"}</h3>
                    <code>{seconds((run.course.timeout - at) * run.course.dt)} left</code>
                  </div>
                  <dl>
                    {[
                      ["Health", `${frame.hp} / 3`],
                      ["Pulses", `${frame.ammo} / 8`],
                      ["Speed", `${Math.hypot(...frame.velocity).toFixed(2)} m/s`],
                      ["On relay", `${frame.progress} / ${run.course.hold}`],
                    ].map(([name, value]) => (
                      <div key={name}>
                        <dt>{name}</dt>
                        <dd>{value}</dd>
                      </div>
                    ))}
                  </dl>
                  <p>
                    {run.view === "runner"
                      ? "Runner sees only contacts in sight."
                      : "Spectator shows the sentry and relay through cover."}
                  </p>
                  <p>
                    {frame.contact[0] ? "Sentry visible" : "No sentry in sight"} ·{" "}
                    {frame.goal[0] ? "Relay visible" : "Relay out of sight"}
                  </p>
                  <details>
                    <summary>Decision inputs</summary>
                    <p>Forward, strafe, turn, pulse</p>
                    <code>{action ? action.join("  /  ") : "Initial state"}</code>
                    <p>
                      Position {frame.pos.map((v) => v.toFixed(2)).join(", ")} m · heading{" "}
                      {frame.heading.toFixed(2)} rad · cooldown {frame.cooldown} steps
                    </p>
                    <p>Wall range in metres</p>
                    <code>
                      {frame.rays.map((d) => (d * run.course.sight).toFixed(1)).join(" · ")}
                    </code>
                  </details>
                  <h3>
                    Events <small>· reward {at === run.steps ? run.reward : 0}</small>
                  </h3>
                  {!events.length && <p>Events appear as you step through the episode.</p>}
                  {events.map((e) => (
                    <button type="button" key={e.id} onClick={() => jump(e.index)}>
                      <time>{seconds(e.index * run.course.dt)}</time>
                      {e.kind}
                      <b>
                        {e.reward > 0 ? "+" : ""}
                        {e.reward}
                      </b>
                    </button>
                  ))}
                </aside>
              </div>
            ) : (
              <div className="relay-headless">
                <h3>Headless · {run.outcome}</h3>
                <p>
                  {run.steps} steps · {seconds(run.steps * run.course.dt)} · reward {run.reward}
                </p>
                <p>Open Runner view or Spectator to replay the recorded actions.</p>
              </div>
            )}
            <div className="relay-footer">
              <span role="status">
                {verified ? "Replay verified" : "Recorded locally"} · {run.trace.version} ·{" "}
                {run.trace.hashes[run.steps]?.slice(0, 12)}
              </span>
              <button
                type="button"
                disabled={!can}
                onClick={() => load(run.trace, run.view, true)}
              >
                Verify replay
              </button>
            </div>
          </section>
        )}
      </div>
    </div>
  );
}
