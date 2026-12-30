import { useState } from "react";
import { type Run, label } from "../training/Learning";
import { bytes } from "../model";

export function Curve({ runs }: { runs: Run[] }) {
  const points = runs.flatMap((r) => r.curve);
  if (!points.length) return <p>No validation completed yet.</p>;
  const maxY = Math.max(1, ...points.map((p) => p.distance)),
    maxX = Math.max(1, ...points.map((p) => p.step));
  const x = (n: number) => 55 + (510 * n) / maxX,
    y = (v: number) => 170 - (144 * v) / maxY;
  return (
    <section className="curve">
      <h3>Mean endpoint error</h3>
      <p>World units by optimizer update · lower is better</p>
      <svg
        viewBox="0 0 600 206"
        role="img"
        aria-label="Mean endpoint error. Exact values follow."
      >
        {[0, 0.5, 1].map((n) => (
          <g key={n}>
            <path stroke="var(--line)" d={`M55 ${y(n * maxY)} H580`} />
            <text x={46} y={y(n * maxY) + 5} textAnchor="end">
              {(n * maxY).toFixed(1)}
            </text>
            <text x={x(n * maxX)} y="195" textAnchor="middle">
              {Math.round(n * maxX)}
            </text>
          </g>
        ))}
        {runs.map((r, i) => (
          <g key={r.id} stroke={i ? "#ffb65a" : "#62d8f4"}>
            <polyline
              strokeWidth="3"
              strokeDasharray={i ? "6 4" : undefined}
              fill="none"
              points={r.curve.map((p) => [x(p.step), y(p.distance)].join(",")).join(" ")}
            />
            {r.curve.map((p) => (
              <circle
                key={p.step}
                cx={x(p.step)}
                cy={y(p.distance)}
                fill="var(--surface)"
                strokeWidth="3"
                r={4}
              />
            ))}
          </g>
        ))}
      </svg>
      {runs.map((r, i) => (
        <div key={r.id}>
          <h4 style={{ color: i ? "#ffb65a" : "#62d8f4" }}>{label(r)}</h4>
          <table>
            <thead>
              <tr>
                <th>Step</th>
                <th>Train MSE</th>
                <th>Valid MSE</th>
                <th>Distance</th>
              </tr>
            </thead>
            <tbody>
              {r.curve.map((v) => (
                <tr key={v.step}>
                  <td>{v.step}</td>
                  <td>{v.training.toFixed(2)}</td>
                  <td>{v.mse.toFixed(2)}</td>
                  <td>{v.distance.toFixed(2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ))}
    </section>
  );
}

export function Compare({
  run,
  items,
  pick,
}: {
  run: Run;
  items: Run[];
  pick: (id: string) => void;
}) {
  const [query, search] = useState("");
  const [id, select] = useState("");
  const others = items.filter((r) => r.id !== run.id);
  const other = others.find((r) => r.id === id) ?? others[0];
  const compatible = other?.review.dataset === run.review.dataset;
  return (
    <div className="study">
      <section className="panel pad">
        <h2>Run history</h2>
        <input
          type="search"
          aria-label="Search history"
          placeholder="Name, state, model or seed"
          value={query}
          onChange={(e) => search(e.target.value)}
        />
        {items
          .filter((r) =>
            [label(r), r.state, r.draft.model, r.draft.source, r.draft.seed, r.review.code]
              .join(" ")
              .toLowerCase()
              .includes(query.toLowerCase()),
          )
          .map((r) => (
            <button
              type="button"
              className="run-row"
              key={r.id}
              aria-pressed={run.id === r.id}
              onClick={() => pick(r.id)}
            >
              {label(r)}
              <small>
                {r.draft.model} · {r.state} · {r.seconds.toFixed(1)} s ·{" "}
                {r.rss ? bytes(r.rss) : "RAM unknown"}
              </small>
            </button>
          ))}
      </section>
      <section className="panel pad">
        <h2>{label(run)}</h2>
        {other && (
          <>
            <label>
              Compare with
              <select value={other.id} onChange={(e) => select(e.target.value)}>
                {others.map((r) => (
                  <option key={r.id} value={r.id}>
                    {label(r)}
                  </option>
                ))}
              </select>
            </label>
            <h3>Setting differences</h3>
            {Object.entries(run.draft)
              .filter(
                ([k, v]) => k !== "parent" && v !== other.draft[k as keyof typeof other.draft],
              )
              .map(([k, v]) => (
                <p key={k}>
                  {k} · {String(v)} → {String(other.draft[k as keyof typeof other.draft])}
                </p>
              ))}
            {!compatible && (
              <p className="notice">
                Different datasets or permissions. Curves cannot be aligned.
              </p>
            )}
          </>
        )}
        <Curve runs={other && compatible ? [run, other] : [run]} />
      </section>
    </div>
  );
}
