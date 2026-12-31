import { useEffect, useState } from "react";
import { Play, Pause } from "lucide-react";
import { Credit, radar } from "../maps/Radar";

const labels = {
  velocity: "Constant velocity",
  independent: "Separate T and CT models",
  shared: "Self only",
  team: "With teammates",
  delayed: "Teammates delayed 250 ms",
  dropped: "Teammates masked",
};
type Position = { x: number; y: number; dx: number; dy: number; tx: number; ty: number };
type Slice = {
  windows: number;
  rounds: number;
  improved: number;
  mean: Record<keyof typeof labels, number> | null;
  round_delta: number | null;
};
export type RecordedStudy = {
  train_windows: number;
  train_pairs: number;
  candidates: number;
  overall: Slice;
  pairs: Slice;
  specialist: Slice;
  folds: Slice[];
  sides: Slice[];
  frames: Position[][];
};
const names = ["T1", "T2", "CT1", "CT2"];

function Replay({ frames }: { frames: Position[][] }) {
  const [index, seek] = useState(0);
  const [playing, play] = useState(false);
  const [zoom, focus] = useState(true);
  const end = frames.length - 1;
  useEffect(() => {
    if (!playing) return;
    const timer = window.setTimeout(() => {
      if (index >= end) play(false);
      else seek(index + 1);
    }, 125);
    return () => window.clearTimeout(timer);
  }, [playing, index, end]);
  const points = frames.flat();
  const xs = points.map((p) => p.x);
  const ys = points.map((p) => -p.y);
  const left = Math.min(...xs),
    top = Math.min(...ys);
  const width = Math.max(...xs) - left,
    height = Math.max(...ys) - top;
  const span = zoom ? Math.max(width, height) + 600 : 5120;
  const box = zoom
    ? [left + (width - span) / 2, top + (height - span) / 2, span, span]
    : [-3230, -1713, 5120, 5120];
  const size = span / 450;
  return (
    <section className="panel ar-player">
      <div className="ar-pick">
        <strong>Mirage · 2v2</strong>
        <button type="button" onClick={() => focus(!zoom)}>
          {zoom ? "Full map" : "Follow players"}
        </button>
      </div>
      <svg
        viewBox={box.join(" ")}
        className="ar-field recorded-map"
        role="img"
        aria-label="Four recorded players in a training round on Mirage"
      >
        <title>Training positions with half-second targets and forecasts</title>
        {radar && (
          <image href={radar} x={-3230} y={-1713} width={5120} height={5120} opacity=".72" />
        )}
        {frames[index]?.map((p, i) => {
          const color = i < 2 ? "#ffbe6e" : "#65dcf4";
          const name = names[i];
          return (
            <g key={name} transform={`translate(${p.x} ${-p.y})`}>
              <polyline
                fill="none"
                stroke={color}
                strokeWidth={size * 2.8}
                points={frames
                  .slice(0, index + 1)
                  .map((f) => `${(f[i]?.x ?? p.x) - p.x},${p.y - (f[i]?.y ?? p.y)}`)
                  .join(" ")}
              />
              <line x2={p.tx} y2={-p.ty} stroke="white" strokeWidth={size * 2} />
              <circle
                cx={p.tx}
                cy={-p.ty}
                r={size * 4.5}
                fill="none"
                stroke="white"
                strokeWidth={size * 1.8}
              />
              <path
                d={`M${p.dx - size * 5},${-p.dy - size * 5}l${size * 10},${size * 10}m0,${-size * 10}l${-size * 10},${size * 10}`}
                stroke="#ff8abc"
                strokeWidth={size * 2.5}
              />
              <circle r={size * 4} fill={color} stroke="#091217" strokeWidth={size} />
              <text
                y={-size * 13}
                textAnchor="middle"
                fontSize={size * 13}
                fontWeight="700"
                fill={color}
                stroke="#091217"
                paintOrder="stroke"
                strokeWidth={size * 3}
              >
                {name}
              </text>
            </g>
          );
        })}
      </svg>
      <div className="ar-transport">
        <div className="ar-row">
          <small>Training clip · 8 Hz</small>
          {radar && <Credit />}
        </div>
        <input
          type="range"
          min={0}
          max={end}
          value={index}
          aria-label="Recorded frame"
          onChange={(e) => {
            play(false);
            seek(+e.target.value);
          }}
        />
        <div className="ar-row">
          <button
            className="ar-play"
            type="button"
            onClick={() => {
              if (index === end) seek(0);
              play(!playing);
            }}
          >
            {playing ? <Pause /> : <Play />}
            {playing ? "Pause" : index === end ? "Replay" : "Play"}
          </button>
          <span>
            {(index / 8).toFixed(2)} / {(end / 8).toFixed(2)} s
          </span>
        </div>
        <p>
          At +0.5 s, ○ marks the recorded position and <b className="team-cross">×</b> the 2v2
          model’s forecast.
        </p>
      </div>
    </section>
  );
}

export function RecordedTeams({ study }: { study: RecordedStudy }) {
  const [slice, select] = useState("pairs");
  const choices: Record<string, Slice | undefined> = {
    pairs: study.pairs,
    specialist: study.specialist,
    overall: study.overall,
    t: study.sides[0],
    ct: study.sides[1],
  };
  const row = choices[slice];
  const mean = row?.mean;
  const delta = mean ? mean.team - mean.shared : 0;
  return (
    <div className="recorded-grid">
      {study.frames.length ? (
        <Replay frames={study.frames} />
      ) : (
        <p>No continuous training clip available.</p>
      )}
      <section className="panel pad recorded-results">
        <h2>Validation match</h2>
        <p>Mean position error after 0.5 s, in world units. Lower is better.</p>
        <select
          aria-label="Recorded comparison"
          value={slice}
          onChange={(e) => select(e.target.value)}
        >
          <option value="pairs">2v2 · All training situations</option>
          <option value="specialist">2v2 · Trained on 2v2 only</option>
          <option value="overall">All team situations</option>
          <option value="t">T side · All situations</option>
          <option value="ct">CT side · All situations</option>
        </select>
        {mean && row ? (
          <>
            <p>
              {row.windows.toLocaleString()} player windows across {row.rounds} rounds
            </p>
            <table>
              <thead>
                <tr>
                  <th>Model</th>
                  <th>Error</th>
                </tr>
              </thead>
              <tbody>
                {(Object.keys(labels) as (keyof typeof labels)[]).map((key) => (
                  <tr key={key}>
                    <td>{labels[key]}</td>
                    <td>{mean[key].toFixed(3)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <p>
              Teammate data{" "}
              {delta === 0
                ? "left error unchanged"
                : `${delta < 0 ? "reduced" : "increased"} error by ${Math.abs(delta).toFixed(3)} units`}{" "}
              versus self only. It helped in {row.improved} of {row.rounds} rounds.
            </p>
            <small>Equal weight per round · {row.round_delta?.toFixed(3)} units difference</small>
          </>
        ) : (
          <p>No eligible windows for this comparison.</p>
        )}
        <details>
          <summary>Training and limits</summary>
          <p>
            Three private HLTV matches supplied {study.train_windows.toLocaleString()} windows,
            including {study.train_pairs.toLocaleString()} with two players alive per side. The
            2v2-only fit was added after validation and is exploratory.
          </p>
          <p>
            {study.overall.windows.toLocaleString()} of {study.candidates.toLocaleString()}{" "}
            validation windows had continuous targets. The fifth match stayed reserved.
          </p>
          <p>
            Round-weighted differences when each training match was left out in turn were{" "}
            {study.folds.map((s) => s.round_delta?.toFixed(3)).join(", ")} units.
          </p>
          <p>
            Observer tracks can reveal teammates outside a player’s view. This study measures
            prediction only. It cannot establish cooperation or qualify 5v5 play.
          </p>
        </details>
      </section>
    </div>
  );
}
