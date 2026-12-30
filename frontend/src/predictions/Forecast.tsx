import { useEffect, useState } from "react";
import { ask, pilotError } from "../connection";
import { Credit, radar } from "../maps/Radar";
import "./forecast.css";

type Point = [number, number];
type Metric = { mean: number; median: number; p90: number; mae: number; rmse: number };
type Result = {
  network: string;
  control: string;
  anchors: number;
  eligible: number;
  delta: number;
  metrics: Record<string, Metric>;
  examples: { origin: Point; actual: Point; predicted: Record<string, Point> }[];
};
const names: Record<string, string> = {
  stationary: "Stationary",
  velocity: "Velocity",
  linear: "Linear",
  feedforward: "Feedforward",
  gru: "GRU",
};
function title(key: string) {
  const [model, seed] = key.split("-");
  return (names[model ?? ""] ?? key) + (seed ? ` · ${seed}` : "");
}
const mapPoint = ([x, y]: Point) => [(x + 3230) / 5, (1713 - y) / 5] as const;

export function Forecast({ refreshed }: { refreshed: number }) {
  const [data, set] = useState<Result | null>(null);
  const [show, open] = useState(false);
  const [error, report] = useState("");
  const [choice, choose] = useState("");
  const [index, select] = useState(0);
  useEffect(() => {
    if (!show || !refreshed) return;
    const controller = new AbortController();
    let timer: number | undefined;
    function load() {
      ask<Result | null>("/pilot/forecast", {
        signal: AbortSignal.any([controller.signal, AbortSignal.timeout(7000)]),
      })
        .then((value) => {
          if (controller.signal.aborted) return;
          set(value);
          report(value ? "" : "No scored comparison is selected.");
          if (value) timer = window.setTimeout(load, 12000);
        })
        .catch((e) => {
          if (!controller.signal.aborted) {
            report(pilotError(e));
            set(null);
          }
        });
    }
    load();
    return () => {
      controller.abort();
      window.clearTimeout(timer);
    };
  }, [show, refreshed]);
  const method = choice || `${data?.network}-17`;
  const example = data?.examples[index];
  const forecast = example?.predicted[method];
  return (
    <section className="panel pad forecast">
      <div className="between">
        <h2>Movement forecast</h2>
        <button
          type="button"
          aria-expanded={show}
          onClick={() => {
            open(!show);
            set(null);
            report("");
          }}
        >
          {show ? "Hide results" : "Review results"}
        </button>
      </div>
      {!show && <p>Inspect the private half-second comparison on one held-out Mirage match.</p>}
      {show &&
        (!data || !example || !forecast ? (
          <p role="status">{error || "Reading verified results…"}</p>
        ) : (
          <>
            <p>
              {title(data.network)} averaged{" "}
              <strong>
                {Math.abs(data.delta).toFixed(2)} world units {data.delta >= 0 ? "less" : "more"}{" "}
                error
              </strong>{" "}
              than {title(data.control)} over {data.eligible.toLocaleString("en-US")} of{" "}
              {data.anchors.toLocaleString("en-US")} windows. The comparison averages three seed
              scores. One match cannot establish performance on other matches.
            </p>
            <div className="forecast-body">
              <div>
                <div className="forecast-plot">
                  <Plot origin={example.origin} actual={example.actual} forecast={forecast} />
                  {radar && <Credit />}
                </div>
                <div className="forecast-key">
                  <span>● Start</span>
                  <span>■ Recorded</span>
                  <span>◆ Forecast</span>
                </div>
                <div className="actions">
                  <select
                    aria-label="Example"
                    value={index}
                    onChange={(e) => select(Number(e.target.value))}
                  >
                    <option value="0">First eligible window</option>
                    <option value="1">Largest miss · {title(data.network)} · 17</option>
                  </select>
                  <strong>
                    {Math.hypot(
                      forecast[0] - example.actual[0],
                      forecast[1] - example.actual[1],
                    ).toFixed(2)}{" "}
                    units off
                  </strong>
                </div>
              </div>
              <div>
                <label>
                  Predictor{" "}
                  <select
                    aria-label="Predictor"
                    value={method}
                    onChange={(e) => choose(e.target.value)}
                  >
                    {Object.keys(data.metrics).map((name) => (
                      <option key={name} value={name}>
                        {title(name)}
                      </option>
                    ))}
                  </select>
                </label>
                <table>
                  <caption>Endpoint error in world units</caption>
                  <thead>
                    <tr>
                      <th>Method</th>
                      <th>Mean</th>
                      <th>Median</th>
                      <th>P90</th>
                    </tr>
                  </thead>
                  <tbody>
                    {Object.entries(data.metrics).map(([k, m]) => (
                      <tr key={k} aria-current={k === method}>
                        <th>{title(k)}</th>
                        <td>{m.mean.toFixed(2)}</td>
                        <td>{m.median.toFixed(2)}</td>
                        <td>{m.p90.toFixed(2)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                <small>
                  Coordinate MAE {data.metrics[method]?.mae.toFixed(2)} · RMSE{" "}
                  {data.metrics[method]?.rmse.toFixed(2)}. The dashed line measures the miss at
                  500 ms.
                </small>
              </div>
            </div>
          </>
        ))}
    </section>
  );
}

function Plot({ origin, actual, forecast }: { origin: Point; actual: Point; forecast: Point }) {
  const [x, y] = mapPoint(origin),
    [u, v] = mapPoint(actual),
    [a, b] = mapPoint(forecast);
  const size = Math.max(
    96,
    2.6 * Math.max(Math.abs(x - u), Math.abs(x - a), Math.abs(y - v), Math.abs(y - b)),
  );
  const r = size / 52;
  return (
    <svg
      viewBox={[x - size / 2, y - size / 2, size, size].join(" ")}
      role="img"
      aria-label="Endpoint comparison at 500 milliseconds"
    >
      {radar && <image href={radar} width="1024" height="1024" opacity=".7" />}
      <path
        d={`M${u} ${v}L${a} ${b}`}
        stroke="#ffe092"
        strokeWidth={r / 3}
        strokeDasharray={`${r} ${r}`}
      />
      <circle cx={x} cy={y} r={r * 1.25} stroke="white" fill="#10191f" strokeWidth={r / 3} />
      <rect x={u - r} y={v - r} width={2 * r} height={2 * r} fill="#62d8f4" />
      <rect
        x={a - r * 0.65}
        y={b - r * 0.65}
        width={1.3 * r}
        height={1.3 * r}
        fill="#ffb65a"
        stroke="#111"
        strokeWidth={r * 0.15}
        transform={`rotate(45 ${a} ${b})`}
      />
    </svg>
  );
}
