import { useEffect, useState } from "react";
import { ArrowLeftRight, LockKeyhole, Pause, Play, StepBack, StepForward } from "lucide-react";
import { PageTitle } from "../components";
import { ask } from "../connection";
import "./arena.css";
import "./teams.css";
import { RecordedTeams, type RecordedStudy } from "./RecordedTeams";

type Score = {
  name: string;
  baseline: string;
  wins: number;
  draws: number;
  captures: number;
  west: number;
  entries: number[];
  deaths: number[];
  credit: number[];
  together: number;
  delay: number | null;
  p95_us: number;
  delta: number;
  low: number;
  high: number;
  friendly: number;
  hits: number;
  sends: number;
};
type Study = {
  tag: string;
  rows: Score[];
  panels: { wins: number; damage: number; friendly: number; passed: boolean }[];
  blocked: number[];
  reasons: string[];
  seconds: number;
  peak_bytes: number;
};
type Runner = { x: number; y: number; heading: number; hp: number; ammo: number };
type Game = {
  seed: number;
  side: number;
  outcome: number;
  cause: string;
  walls: number[][];
  frames: { players: Runner[]; holds: number[] }[];
};
const labels: Record<string, string> = {
  independent: "Independent",
  shared: "Shared",
  roles: "Assigned roles",
  swap: "Swapped roles",
  signal: "One-bit signal",
  drop: "Dropped signal",
  late: "Delayed signal",
  partner: "New partner",
  "partner-signal": "New partner + signal",
};
const colors = ["#65dcf4", "#ffbe6e"];
const seats = ["W1", "W2", "E1", "E2"];
const seeds = Array.from({ length: 50 }, (_, i) => 913000 + (i >= 25 ? 100 : 0) + (i % 25));

function Fetch<T>({ url, show }: { url: string; show: (data: T) => React.ReactNode }) {
  const [retry, bump] = useState(0);
  const [data, set] = useState<T>();
  const [error, fail] = useState(false);
  useEffect(() => {
    const ctrl = new AbortController();
    ask<T>(url, {
      signal: AbortSignal.any([ctrl.signal, AbortSignal.timeout(retry ? 15000 : 10000)]),
    })
      .then((v) => {
        if (!ctrl.signal.aborted) set(v);
      })
      .catch(() => {
        if (!ctrl.signal.aborted) fail(true);
      });
    return () => ctrl.abort();
  }, [url, retry]);
  if (error)
    return (
      <div className="notice" role="alert">
        Could not verify the team study.
        <button
          type="button"
          onClick={() => {
            fail(false);
            bump(retry + 1);
          }}
        >
          Retry
        </button>
      </div>
    );
  return data === undefined ? <p className="pad">Checking team evidence…</p> : show(data);
}

function Board({ game, name }: { game: Game; name: string }) {
  const [tick, seek] = useState(0);
  const [playing, run] = useState(false);
  const [speed, rate] = useState(0.5);
  const end = game.frames.length - 1;
  const frame = game.frames[tick];
  useEffect(() => {
    if (!playing) return;
    if (tick === end) {
      run(false);
      return;
    }
    const id = setTimeout(() => seek(tick + 1), 62.5 / speed);
    return () => clearTimeout(id);
  }, [playing, tick, speed, end]);
  function jump(t: number) {
    run(false);
    seek(t);
  }
  if (!frame) return null;
  const result = game.outcome === 0 ? "Draw" : game.outcome > 0 ? "Win" : "Loss";
  return (
    <>
      <div className="ar-teams">
        {["West", "East"].map((side, i) => (
          <div key={side}>
            <strong style={{ color: colors[i] }}>
              {side} · {game.side === i ? name : "Scripts"}
            </strong>
            <small>Relay hold {frame.holds[i]}/8</small>
          </div>
        ))}
      </div>
      <svg
        className="ar-field"
        viewBox="3 1 21 14"
        role="img"
        aria-label="Spectator view of four relay runners"
      >
        <title>Crosswind · spectator view</title>
        <defs>
          <pattern id="team-grid" width="1" height="1" patternUnits="userSpaceOnUse">
            <path d="M 1 0 H 0 V 1" fill="none" stroke="#20323b" strokeWidth=".045" />
          </pattern>
        </defs>
        <rect x="3" y="1" width="21" height="14" fill="url(#team-grid)" />
        <path d="M13.5 1V15" stroke="#53727d" strokeWidth=".04" strokeDasharray=".2 .14" />
        {game.walls.map(([x, y, r, b]) => (
          <rect
            key={y}
            x={x}
            y={y}
            width={(r ?? 0) - (x ?? 0)}
            height={(b ?? 0) - (y ?? 0)}
            rx=".12"
            fill="#344953"
            stroke="#526b76"
            strokeWidth=".06"
          />
        ))}
        <circle
          cx="13.5"
          cy="8"
          r="1.15"
          fill="#24433f"
          stroke="#74d9b2"
          strokeDasharray=".23 .12"
          strokeWidth=".07"
        />
        <circle cx="13.5" cy="8" r=".16" fill="#74d9b2" />
        {frame.players.map((p, i) => {
          const color = colors[i < 2 ? 0 : 1];
          const previous = game.frames[tick - 1]?.players[i];
          const trail = game.frames
            .slice(Math.max(0, tick - 10), tick + 1)
            .map((f) => f.players[i])
            .map((r) => `${r?.x},${r?.y}`)
            .join(" ");
          return (
            <g key={seats[i]} opacity={p.hp ? 1 : 0.36}>
              <polyline
                points={trail}
                stroke={color}
                strokeWidth=".10"
                opacity=".5"
                fill="none"
              />
              <g transform={`translate(${p.x} ${p.y})`}>
                <g transform={`rotate(${(p.heading * 180) / Math.PI})`}>
                  {p.hp > 0 && <path d="M.52 -.22L.87 0L.52 .22Z" fill={color} />}
                  {previous && previous.ammo > p.ammo && (
                    <path d="M.9 0H2.2" stroke={color} strokeWidth=".09" />
                  )}
                </g>
                <circle r=".4" fill={p.hp ? color : "#0f191e"} stroke={color} strokeWidth=".06" />
                <text
                  textAnchor="middle"
                  y=".13"
                  fill={p.hp ? "#081a26" : color}
                  fontSize=".36"
                  fontWeight="bold"
                >
                  {seats[i]}
                </text>
                {[1, 2, 3].map((h) => (
                  <rect
                    key={h}
                    x={-0.43 + (h - 1) * 0.3}
                    y="-.68"
                    width=".26"
                    height=".1"
                    fill={p.hp >= h ? color : "#45545c"}
                  />
                ))}
              </g>
            </g>
          );
        })}
      </svg>
      <div className="ar-transport">
        <div className="ar-row">
          <span>
            {tick} / {end} ticks · {(tick / 16).toFixed(2)} s
          </span>
          <strong>{tick === end ? `${result} · ${game.cause}` : "Spectator view"}</strong>
        </div>
        <input
          type="range"
          min="0"
          max={end}
          value={tick}
          aria-label="Team frame"
          onChange={(e) => jump(Number(e.target.value))}
        />
        <div className="ar-buttons">
          <button
            type="button"
            aria-label="Previous frame"
            disabled={!tick}
            onClick={() => jump(tick - 1)}
          >
            <StepBack />
          </button>
          <button
            type="button"
            className="ar-play"
            onClick={() => {
              if (tick === end) seek(0);
              run(!playing);
            }}
          >
            {playing ? <Pause /> : <Play />}
            {playing ? "Pause" : tick === end ? "Replay" : "Play"}
          </button>
          <button
            type="button"
            aria-label="Next frame"
            disabled={tick === end}
            onClick={() => jump(tick + 1)}
          >
            <StepForward />
          </button>
          <select
            aria-label="Team playback speed"
            value={speed}
            onChange={(e) => rate(Number(e.target.value))}
          >
            {[0.25, 0.5, 1].map((v) => (
              <option key={v} value={v}>
                {v}×
              </option>
            ))}
          </select>
        </div>
      </div>
    </>
  );
}

function Comparison({ study }: { study: Study }) {
  const [arm, select] = useState(1);
  const [pair, choose] = useState(0);
  const [side, swap] = useState(0);
  const row = study.rows[arm];
  if (!row) return null;
  const url = `/teams/${study.tag}/${arm}/${pair * 2 + side}`;
  return (
    <>
      <div className="ar-grid">
        <section className="panel ar-player">
          <div className="ar-pick">
            <select
              aria-label="Team strategy"
              value={arm}
              onChange={(e) => select(Number(e.target.value))}
            >
              {study.rows.map((r, i) => (
                <option key={r.name} value={i}>
                  {labels[r.name]}
                </option>
              ))}
            </select>
            <select
              aria-label="Team seed"
              value={pair}
              onChange={(e) => choose(Number(e.target.value))}
            >
              {seeds.map((n, i) => (
                <option key={n} value={i}>
                  Seed {n}
                </option>
              ))}
            </select>
            <button type="button" onClick={() => swap(1 - side)}>
              <ArrowLeftRight />
              Swap sides
            </button>
          </div>
          <Fetch<Game>
            key={url}
            url={url}
            show={(game) => <Board game={game} name={labels[row.name] ?? row.name} />}
          />
        </section>
        <aside className="panel pad ar-decision">
          <h2>
            <LockKeyhole />
            Level 9 · Shared
          </h2>
          <p>Each panel needs 28 wins from 50 games and at most 5% friendly damage.</p>
          {study.panels.map((p, i) => (
            <div key={i === 0 ? "first" : "second"} className="team-panel">
              <div className="ar-row">
                <strong>Panel {i + 1}</strong>
                <span>{p.passed ? "Passed" : "Held"}</span>
              </div>
              <div className="ar-big">
                {p.wins}
                <small> / 50 wins</small>
              </div>
              <div className="team-bar">
                <span
                  style={{
                    width: `${p.wins * 2}%`,
                    background: p.passed ? "var(--healthy)" : "var(--warn)",
                  }}
                />
              </div>
              <small>
                {p.friendly} / {p.damage} friendly hits
              </small>
            </div>
          ))}
          <h3>5v5 and history locked</h3>
          {study.reasons.map((reason) => (
            <p key={reason}>{reason}.</p>
          ))}
        </aside>
      </div>
      <section className="panel pad ar-comparison">
        <h2>Strategy comparison</h2>
        <p>
          100 matches per lineup against independent scripts. Select a strategy to change the
          replay while keeping the seed and side.
        </p>
        <div className="team-list">
          {study.rows.map((r, i) => (
            <button key={r.name} type="button" aria-pressed={arm === i} onClick={() => select(i)}>
              <strong>{labels[r.name]}</strong>
              <span className="ar-band">
                <span style={{ width: `${r.wins}%` }} />
                <span style={{ width: `${r.draws}%` }} />
                <span style={{ width: `${100 - r.draws - r.wins}%` }} />
              </span>
              <span>
                {r.wins} W · {r.draws} D · {100 - r.draws - r.wins} L
              </span>
            </button>
          ))}
        </div>
        <div className="team-detail" aria-live="polite">
          <h3>{labels[row.name]}</h3>
          <p>
            {row.name === "shared"
              ? "Reference lineup"
              : `${row.delta > 0 ? "+" : ""}${row.delta} percentage points versus ${labels[row.baseline]} · paired 95% interval ${row.low} to ${row.high}`}
          </p>
          <p>
            {row.captures} capture wins · {row.friendly} friendly hits · {row.sends} signals sent
            · {row.p95_us} µs per decision at p95
          </p>
          <p>
            Top and bottom starters entered the relay in {row.entries.join(" and ")} matches.{" "}
            {row.delay === null
              ? "No joint entries."
              : `Both entered in ${row.together} matches, ${row.delay} ticks apart on average.`}
          </p>
        </div>
      </section>
    </>
  );
}

export function Teams() {
  const [archive, open] = useState(false);
  return (
    <div className="arena team-view">
      <PageTitle
        title="Teams"
        description={archive ? "Crosswind · Generated 2v2 relay" : "Private HLTV demos · Mirage"}
      >
        <div className="ar-buttons">
          <button type="button" aria-pressed={!archive} onClick={() => open(false)}>
            HLTV demos
          </button>
          <button type="button" aria-pressed={archive} onClick={() => open(true)}>
            Simulation archive
          </button>
        </div>
      </PageTitle>
      {!archive ? (
        <Fetch<RecordedStudy | null>
          key="recorded"
          url="/teams/recorded"
          show={(study) =>
            study ? (
              <RecordedTeams study={study} />
            ) : (
              <section className="panel pad">
                <h2>No recorded study yet</h2>
                <p>Run the private team comparison on the approved Mirage dataset.</p>
              </section>
            )
          }
        />
      ) : (
        <Fetch<Study | null>
          url="/teams"
          show={(study) =>
            study ? (
              <Comparison study={study} />
            ) : (
              <section className="panel pad">
                <h2>No team study yet</h2>
                <p>Run the local Crosswind benchmark to unlock paired replays.</p>
              </section>
            )
          }
        />
      )}
    </div>
  );
}
