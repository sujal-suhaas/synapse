import { useEffect, useState } from "react";
import { ask, message } from "../connection";
import { bytes } from "../model";
import "./speed.css";

type Slice = { n: number; mae: number | null; bias: number | null };
type Score = {
  windows: number;
  movement_n: number;
  distance: number;
  speed: Slice;
  slow: Slice;
  moving: Slice;
};
type Trial = Score & {
  seed: number;
  arm: "separate" | "shared" | "specialist";
  parameters: number;
  seconds: number;
  rss: number;
  p95_ms: number;
};
type Fold = {
  held: number;
  controls: { median: Score; persistence: Score };
  scores: Trial[];
  passed: boolean;
  speed_delta: number;
  movement_delta: number;
  sharing_speed_delta: number;
  sharing_movement_delta: number;
};
type Study = { version: string; retain: boolean; bounded: boolean; folds: Fold[] };
const names = { separate: "Separate", shared: "Shared", specialist: "Specialist" };
const metrics = ["speed", "slow", "moving", "distance"] as const;
type Metric = (typeof metrics)[number];
const labels = {
  speed: "All speeds",
  slow: "Below 10 units/s",
  moving: "At least 10 units/s",
  distance: "Movement",
};
const group = (held: number) => (held === 3 ? "Validation" : `Training holdout ${held + 1}`);
const signed = (x: number) => (x > 0 ? "+" : "") + x.toFixed(3);
function error(score: Score, metric: Metric) {
  return metric === "distance" ? score.distance : score[metric].mae;
}

export function SpeedStudy() {
  const [study, set] = useState<Study | null>();
  const [issue, report] = useState("");
  const [retry, refresh] = useState(0);
  const [held, select] = useState(3);
  const [seed, choose] = useState(17);
  const [metric, measure] = useState<Metric>("speed");
  useEffect(() => {
    const control = new AbortController();
    ask<Study | null>("/pilot/behavior", {
      signal: AbortSignal.any([control.signal, AbortSignal.timeout(10000)]),
    })
      .then((data) => {
        if (!control.signal.aborted) {
          set(data);
          report("");
        }
      })
      .catch((e) => {
        if (!control.signal.aborted) {
          set(undefined);
          report(message(e));
        }
      });
    const timer = window.setTimeout(() => refresh(retry + 1), 15000);
    return () => {
      control.abort();
      window.clearTimeout(timer);
    };
  }, [retry]);
  const fold = study?.folds.find((f) => f.held === held);
  if (!study || !fold)
    return (
      <section className="panel pad">
        <h2>Speed at half a second</h2>
        <p role="status">
          {issue ||
            (study === null
              ? "No verified speed comparison is available for this pilot. Check the local training permissions and completed study."
              : "Loading the private comparison…")}
        </p>
        <button
          type="button"
          onClick={() => {
            report("");
            set(undefined);
            refresh((n) => n + 1);
          }}
        >
          Refresh study
        </button>
      </section>
    );
  const trials = fold.scores.filter((t) => t.seed === seed);
  const points = [
    { name: "Fitted median", score: fold.controls.median },
    { name: "Last speed", score: fold.controls.persistence },
    ...trials.map((t) => ({ name: names[t.arm], score: t })),
  ];
  const display = metric === "distance" ? points.slice(1) : points;
  const highest = Math.max(0.001, ...display.map((p) => error(p.score, metric) ?? 0));
  const sample = fold.controls.persistence;
  const n = metric === "distance" ? sample.movement_n : sample[metric].n;
  const valid = study.folds.filter((f) => f.held !== 3 && f.passed).length;
  return (
    <section className="panel pad speed-review">
      <div className="between">
        <h2>Speed at half a second</h2>
        <code>Private · {study.version}</code>
      </div>
      <p>Exploratory results on four development matches. The spent test match is excluded.</p>
      <div className="speed-inputs">
        <label>
          Held-out group
          <select value={held} onChange={(e) => select(Number(e.target.value))}>
            {study.folds.map((f) => (
              <option key={f.held} value={f.held}>
                {group(f.held)}
              </option>
            ))}
          </select>
        </label>
        <label>
          Seed
          <select value={seed} onChange={(e) => choose(Number(e.target.value))}>
            {[17, 41, 73].map((s) => (
              <option key={s}>{s}</option>
            ))}
          </select>
        </label>
        <label>
          Measure
          <select value={metric} onChange={(e) => measure(e.target.value as Metric)}>
            {metrics.map((m) => (
              <option key={m} value={m}>
                {labels[m]}
              </option>
            ))}
          </select>
        </label>
      </div>
      <div className="speed-view">
        <div>
          <h3>
            {metric === "distance"
              ? "Mean endpoint error · units"
              : "Mean absolute speed error · units/s"}
          </h3>
          <p role="status">
            {n.toLocaleString("en-US")} scored · {sample.windows.toLocaleString("en-US")} sampled
            · lower is better
          </p>
          {display.map(({ name, score }) => {
            const value = error(score, metric);
            return (
              <div className="speed-line" key={name}>
                <span>{metric === "distance" && name === "Last speed" ? "Velocity" : name}</span>
                <div aria-hidden="true">
                  <i style={{ width: `${(100 * (value ?? 0)) / highest}%` }} />
                </div>
                <b>{value?.toFixed(3) ?? "—"}</b>
              </div>
            );
          })}
          <p>
            Bars start at zero. Speed groups use the final observed frame. Missing endpoints are
            excluded. Both controls use constant velocity for movement.
          </p>
        </div>
        <div className="speed-verdict">
          <h3>{study.retain ? "Keep the specialist for study" : "Retire the specialist"}</h3>
          <p>
            Require at least 2% lower speed error with at most 1% more movement error versus
            shared, averaged across three seeds.
          </p>
          <dl>
            <div>
              <dt>Validation</dt>
              <dd>{study.folds.find((f) => f.held === 3)?.passed ? "Passed" : "Missed"}</dd>
            </div>
            <div>
              <dt>Training holdouts</dt>
              <dd>{valid} / 3 · need 2</dd>
            </div>
            <div>
              <dt>Latency and RAM</dt>
              <dd>{study.bounded ? "Passed" : "Missed"}</dd>
            </div>
          </dl>
          <p>Decision covers every group and seed. No automatic promotion.</p>
        </div>
      </div>
      <details open>
        <summary>Paired differences · {group(held)}</summary>
        <p>Means over seeds 17, 41 and 73. Negative values indicate smaller errors.</p>
        <table>
          <thead>
            <tr>
              <th>Comparison</th>
              <th>Speed · units/s</th>
              <th>Movement · units</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>Shared minus separate</td>
              <td>{signed(fold.sharing_speed_delta)}</td>
              <td>{signed(fold.sharing_movement_delta)}</td>
            </tr>
            <tr>
              <td>Specialist minus shared</td>
              <td>{signed(fold.speed_delta)}</td>
              <td>{signed(fold.movement_delta)}</td>
            </tr>
          </tbody>
        </table>
      </details>
      <details>
        <summary>CPU cost and speed bias · seed {seed}</summary>
        <p>
          Single-window p95 limit of 5 ms and sampled process memory limit of 6 GB. Positive bias
          means overestimated speed.
        </p>
        {trials.map((t) => (
          <p key={t.arm}>
            <strong>{names[t.arm]}</strong> · {t.parameters.toLocaleString("en-US")} parameters ·{" "}
            {t.seconds.toFixed(2)} s training · {t.p95_ms.toFixed(3)} ms p95 · {bytes(t.rss)} RAM
            · {t.speed.bias == null ? "No bias estimate" : `${signed(t.speed.bias)} units/s bias`}
          </p>
        ))}
      </details>
    </section>
  );
}
