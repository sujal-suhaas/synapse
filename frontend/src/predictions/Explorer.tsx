import { useEffect, useState } from "react";
import { ask, message, type ConsoleState } from "../connection";
import { radar, Credit } from "../maps/Radar";
import { type Run, label } from "../training/Learning";

type Point = [number, number, ...number[]];
type Context = { history: Point[]; version: string; channels: string[] };
type Forecast = { id: string; versions: string[]; tips: Record<string, Point> };
type Truth = { actual: Point | null };
const colors: Record<string, string> = {
  model: "#62d8f4",
  stationary: "#ffffff",
  velocity: "#ffb65a",
  comparison: "#c7adff",
};
const names: Record<string, string> = {
  model: "▲ Model",
  stationary: "● Stationary",
  velocity: "■ Velocity",
  comparison: "◆ Comparison",
};
type Props = { service: ConsoleState; run: Run };
export function Explorer({ service, run, items }: Props & { items: Run[] }) {
  const [index, seek] = useState(0);
  const [id, compare] = useState("");
  const eligible = items.filter(
    (r) => r.id !== run.id && r.review.dataset === run.review.dataset,
  );
  const other = eligible.find((r) => r.id === id);
  return (
    <>
      <div className="actions case-picker">
        <button type="button" disabled={!index} onClick={() => seek(index - 1)}>
          Previous
        </button>
        <label>
          Case {index + 1} of 24
          <input
            type="range"
            aria-label="Validation case"
            min={0}
            max={23}
            value={index}
            onChange={(e) => seek(Number(e.target.value))}
          />
        </label>
        <button type="button" disabled={index === 23} onClick={() => seek(index + 1)}>
          Next
        </button>
        <select
          aria-label="Second version"
          value={other?.id ?? ""}
          onChange={(e) => compare(e.target.value)}
        >
          <option value="">Baselines only</option>
          {eligible.map((r) => (
            <option value={r.id} key={r.id}>
              {label(r)}
            </option>
          ))}
        </select>
      </div>
      <Study
        key={`${index}:${other?.id ?? ""}`}
        service={service}
        run={run}
        other={other}
        index={index}
      />
    </>
  );
}

function Study({ service, run, other, index }: Props & { other?: Run; index: number }) {
  const [data, load] = useState<Context>();
  const [forecast, commit] = useState<Forecast>();
  const [truth, reveal] = useState<Truth>();
  const [error, report] = useState("");
  const [slot, pick] = useState(31);
  const [wide, zoom] = useState(false);
  useEffect(() => {
    let live = true;
    ask<Context>(`/observations/${run.id}/${index}`)
      .then((d) => {
        if (live) load(d);
      })
      .catch((e) => {
        if (live) report(message(e));
      });
    return () => {
      live = false;
    };
  }, [index, run.id]);
  async function advance() {
    report("");
    try {
      if (!forecast)
        commit(
          await service.mutate<Forecast>("/predictions", {
            run: run.id,
            index,
            other: other?.id ?? null,
          }),
        );
      else reveal(await service.mutate<Truth>(`/predictions/${forecast.id}/reveal`, {}));
    } catch (e) {
      report(message(e));
    }
  }
  if (!data)
    return error ? <p role="alert">{error}</p> : <p role="status">Loading observed positions…</p>;
  const { history, version } = data;
  const now = history[31],
    frame = history[slot];
  if (!now || !frame) return <p role="alert">Missing observation.</p>;
  const [x, y] = now;
  const actual = truth?.actual;
  const tips = Object.entries(forecast?.tips ?? {});
  const range = [...history, ...tips.map(([, tip]) => tip), ...(actual ? [actual] : [])];
  const span =
    Math.max(
      run.draft.source === "mirage" ? 75 : 3,
      ...range.map(([a, b]) => Math.max(Math.abs(x - a), Math.abs(y - b))),
    ) * (wide ? 2.4 : 1.21);
  const u = span / 53;
  const mapped = run.draft.source === "mirage" && radar;
  return (
    <div className="study review-case">
      <section className="panel pad">
        <div className="between">
          <h2>Observed movement</h2>
          <button type="button" onClick={() => zoom(!wide)}>
            {wide ? "Fit trace" : "Zoom out"}
          </button>
        </div>
        <figure>
          <svg
            viewBox={`${x - span} ${-y - span} ${2 * span} ${2 * span}`}
            role="img"
            aria-label="XY movement with observed positions and committed endpoints"
          >
            {mapped && (
              <image href={radar} x={-3230} y={-1713} width={5120} height={5120} opacity=".65" />
            )}
            <path
              d={`M${x - span} ${-y}h${2 * span} M${x} ${-y - span}v${2 * span}`}
              stroke="#99b4ca"
              strokeWidth={u * 0.2}
              opacity=".5"
            />
            <polyline
              points={history.map(([a, b]) => `${a},${-b}`).join(" ")}
              stroke="white"
              fill="none"
              strokeWidth={u * 0.7}
            />
            <circle
              cx={frame[0]}
              cy={-frame[1]}
              r={u * 2}
              fill="none"
              stroke="white"
              strokeWidth={u * 0.4}
            />
            {tips.map(([k, [a, b]]) => (
              <g key={k} stroke={colors[k]} strokeWidth={u * 0.45} fill={colors[k]}>
                <line x1={x} y1={-y} x2={a} y2={-b} strokeDasharray={`${u} ${u}`} />
                {actual && <line x1={a} y1={-b} x2={actual[0]} y2={-actual[1]} opacity=".8" />}
                <g
                  transform={`translate(${a} ${-b}) scale(${u})`}
                  stroke="#101417"
                  strokeWidth=".25"
                >
                  {k === "stationary" ? (
                    <circle r="1" />
                  ) : (
                    <path
                      d={
                        k === "model"
                          ? "M0 -2L2 1H-2Z"
                          : k === "velocity"
                            ? "M-1 -1H1V1H-1Z"
                            : "M0 -2L2 0L0 2L-2 0Z"
                      }
                    />
                  )}
                </g>
              </g>
            ))}
            {actual && (
              <circle
                cx={actual[0]}
                cy={-actual[1]}
                r={u * 2.5}
                fill="none"
                stroke="var(--healthy)"
                strokeWidth={u * 0.7}
              />
            )}
          </svg>
          {mapped && <Credit />}
        </figure>
        <p>
          White trace · {Math.round(span * 200) / 100} units across. Dashed lines show
          displacement.{" "}
          {actual && "Green ring marks the actual endpoint. Solid connectors show errors."}
        </p>
        <label>
          Observed frame {slot + 1} of 32
          <input
            type="range"
            min={0}
            max={31}
            value={slot}
            onChange={(e) => pick(Number(e.target.value))}
          />
        </label>
        <details>
          <summary>Raw inputs · {(slot - 31) / 16} s</summary>
          <div className="readings">
            {data.channels.map((c, j) => (
              <div key={c}>
                <small>{c}</small>
                <b>{frame[j]?.toFixed(2)}</b>
              </div>
            ))}
          </div>
        </details>
      </section>
      <section className="panel pad">
        <h2>Forecast · +0.5 s</h2>
        <p>
          {label(run)} · version {version.slice(0, 10)}
        </p>
        {other && (
          <p>
            {label(other)} · version {other.best?.id.slice(0, 10)}
          </p>
        )}
        <p>
          Current XY · {x.toFixed(2)}, {y.toFixed(2)}
        </p>
        {!forecast ? (
          <p>
            Commit the model and two baselines on the same observation. The endpoint stays hidden
            until reveal.
          </p>
        ) : (
          <>
            <p role="status">
              {actual
                ? `Actual XY · ${actual[0].toFixed(2)}, ${actual[1].toFixed(2)}`
                : truth
                  ? "No label available. Error cannot be scored."
                  : "Forecasts recorded. Future hidden."}
            </p>
            <table>
              <thead>
                <tr>
                  <th>Endpoint</th>
                  <th>X</th>
                  <th>Y</th>
                  <th>Error</th>
                </tr>
              </thead>
              <tbody>
                {tips.map(([k, [a, b]]) => (
                  <tr key={k}>
                    <td style={{ color: colors[k] }}>{names[k]}</td>
                    <td>{a.toFixed(2)}</td>
                    <td>{b.toFixed(2)}</td>
                    <td>{actual ? Math.hypot(a - actual[0], b - actual[1]).toFixed(2) : "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <p>
              Euclidean distance in world units. A single case cannot establish model quality.
            </p>
          </>
        )}
        {error && <p role="alert">{error}</p>}
        {!truth && (
          <button type="button" className="primary" disabled={service.disabled} onClick={advance}>
            {forecast ? "Reveal endpoint" : "Commit forecasts"}
          </button>
        )}
        {[run, ...(other ? [other] : [])].map((r) => (
          <details key={r.id}>
            <summary>
              {r.draft.model} · {r.review.parameters.toLocaleString("en-US")} parameters
            </summary>
            {r.layers.map((l, i) => (
              <p key={String(i) + l.kind}>
                {l.kind} → {l.output.join(" × ")} · {l.count} parameters
              </p>
            ))}
          </details>
        ))}
      </section>
    </div>
  );
}
