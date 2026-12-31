import { useEffect, useState } from "react";
import {
  Pause,
  Play,
  RefreshCw,
  StepBack,
  StepForward,
  ArrowLeftRight,
  Trophy,
} from "lucide-react";
import { ask } from "../connection";
import { PageTitle } from "../components";
import "./arena.css";

type Pair = {
  a: string;
  b: string;
  wins: number;
  draws: number;
  losses: number;
  low: number;
  high: number;
  left: number;
  right: number;
};
type Study = {
  tag: string;
  decisions: string[];
  reasons: string[];
  matrix: Pair[];
  cycles: string[][];
  stats: { name: string; rating: number; entropy: number; lanes: number; captures: number }[];
  retention: Record<string, number[]>;
  training: { draws: Record<string, number>; steps: Record<string, number> }[];
};
type Archive = { studies: Study[]; incomplete: number };
type Runner = {
  x: number;
  y: number;
  angle: number;
  hp: number;
  ammo: number;
  hold: number;
  move: string;
  fired: boolean;
};
type Game = {
  frames: [Runner, Runner][];
  left: string;
  right: string;
  seed: number;
  outcome: number;
  cause: string;
  walls: [number, number, number, number][];
};
const pct = (value: number) => `${+(value * 100).toFixed(1)}%`;
const score = (r: Pair) => (r.wins + r.draws / 2) / 100;
const colors = ["#62d8f4", "#f4bf68"];

function Floor({ game, tick }: { game: Game; tick: number }) {
  const pair = game.frames[tick];
  if (!pair) return null;
  return (
    <>
      <div className="ar-teams">
        {pair.map((runner, i) => (
          <div key={i === 0 ? "west" : "east"}>
            <strong style={{ color: colors[i] }}>{i === 0 ? game.left : game.right}</strong>
            <span>
              {runner.hp} HP · {runner.ammo} pulses
            </span>
            <small>
              {runner.move} · Hold {runner.hold}/8
            </small>
          </div>
        ))}
      </div>
      <svg
        viewBox="3 1 21 14"
        className="ar-field"
        role="img"
        aria-label="Meridian duel, cyan starts left and amber starts right"
      >
        <title>Meridian · overhead replay</title>
        <defs>
          <pattern id="ar-grid" width="1" height="1" patternUnits="userSpaceOnUse">
            <path d="M 0 1 V0 H1" stroke="#283940" fill="none" strokeWidth=".033" />
          </pattern>
          <pattern
            id="ar-block"
            width=".35"
            height=".35"
            patternUnits="userSpaceOnUse"
            patternTransform="rotate(45)"
          >
            <rect width=".35" height=".35" fill="#22323a" />
            <path d="M0 0V.35" stroke="#475b65" strokeWidth=".08" />
          </pattern>
        </defs>
        <rect width="27" height="16" fill="url(#ar-grid)" />
        <path
          d="M13.5 1V15 M3 8H24"
          stroke="#5d757e"
          strokeWidth=".04"
          strokeDasharray=".15 .2"
        />
        {game.walls.map(([x, y, u, v]) => (
          <rect
            key={y}
            x={x}
            y={y}
            width={u - x}
            height={v - y}
            rx=".09"
            fill="url(#ar-block)"
            stroke="#78909a"
            strokeWidth=".05"
          />
        ))}
        <g fill="#74d6a3" stroke="#74d6a3">
          <circle cx="13.5" cy="8" r="1.15" fillOpacity=".12" strokeWidth=".06" />
          <circle cx="13.5" cy="8" r=".13" stroke="none" />
        </g>
        <text
          x="13.5"
          y="9.9"
          fill="#93cdb8"
          fontSize=".41"
          textAnchor="middle"
          letterSpacing=".09"
        >
          RELAY
        </text>
        {pair.map((actor, i) => (
          <g
            key={i === 0 ? "west" : "east"}
            fill={colors[i]}
            stroke={colors[i]}
            opacity={actor.hp ? 1 : 0.55}
          >
            <polyline
              points={game.frames
                .slice(0, tick + 1)
                .map((frame) => `${frame[i]?.x},${frame[i]?.y}`)
                .join(" ")}
              fill="none"
              strokeWidth=".08"
              opacity=".5"
            />
            <g
              transform={`translate(${actor.x} ${actor.y}) rotate(${(actor.angle * 180) / Math.PI})`}
            >
              <path d="M0 0 L2 -1.15 A2.31 2.31 0 0 1 2 1.15Z" opacity=".12" stroke="none" />
              {actor.fired && <path d="M.4 0H2.1" strokeWidth=".12" />}
              <circle r=".4" stroke="#101417" strokeWidth=".09" />
              {actor.hp ? (
                <path d="M.48 -.2L.78 0L.48 .2Z" stroke="none" />
              ) : (
                <path d="M-.2 -.2L.2 .2M-.2 .2L.2 -.2" stroke="#101417" strokeWidth=".12" />
              )}
            </g>
            <text
              x={actor.x}
              y={actor.y - 0.76}
              fontSize=".47"
              fontWeight="600"
              textAnchor="middle"
              stroke="none"
            >
              {i === 0 ? game.left : game.right}
            </text>
          </g>
        ))}
      </svg>
    </>
  );
}

function Replay({ url }: { url: string }) {
  const [game, load] = useState<Game>();
  const [issue, fail] = useState(false);
  const [tick, seek] = useState(0);
  const [playing, play] = useState(false);
  const [speed, rate] = useState(0.25);
  const end = (game?.frames.length ?? 1) - 1;
  useEffect(() => {
    const controller = new AbortController();
    ask<Game>(url, { signal: AbortSignal.any([controller.signal, AbortSignal.timeout(6500)]) })
      .then((g) => {
        if (!controller.signal.aborted) load(g);
      })
      .catch(() => {
        if (!controller.signal.aborted) fail(true);
      });
    return () => controller.abort();
  }, [url]);
  useEffect(() => {
    if (!playing) return;
    const id = window.setInterval(() => seek((v) => Math.min(end, v + 1)), 1000 / (16 * speed));
    return () => clearInterval(id);
  }, [playing, end, speed]);
  useEffect(() => {
    if (tick === end) play(false);
  }, [tick, end]);
  if (issue)
    return (
      <p className="pad" role="alert">
        Replay unavailable. Refresh the league to check its records.
      </p>
    );
  if (!game)
    return (
      <p className="pad" role="status">
        Checking replay…
      </p>
    );
  const winner =
    game.outcome === 0 ? "Draw" : `${game.outcome === 1 ? game.left : game.right} won`;
  return (
    <>
      <Floor game={game} tick={tick} />
      <div className="ar-transport">
        <div className="ar-row">
          <strong>{tick === end ? `${winner} · ${game.cause}` : `Frame ${tick} / ${end}`}</strong>
          <span>
            {(tick / 16).toFixed(2)} / {(end / 16).toFixed(2)} s
          </span>
        </div>
        <input
          type="range"
          min="0"
          max={end}
          value={tick}
          aria-label="Duel frame"
          onChange={(e) => {
            play(false);
            seek(Number(e.target.value));
          }}
        />
        <div className="ar-row">
          <div className="ar-buttons">
            <button
              type="button"
              aria-label="Previous frame"
              disabled={!tick}
              onClick={() => {
                play(false);
                seek(tick - 1);
              }}
            >
              <StepBack />
            </button>
            <button
              className="ar-play"
              type="button"
              onClick={() => {
                if (tick === end) seek(0);
                play(!playing);
              }}
            >
              {playing ? <Pause /> : <Play />}
              {playing ? "Pause" : tick === end ? "Replay" : "Play"}
            </button>
            <button
              type="button"
              aria-label="Next frame"
              disabled={tick === end}
              onClick={() => {
                play(false);
                seek(tick + 1);
              }}
            >
              <StepForward />
            </button>
          </div>
          <select
            aria-label="Duel playback speed"
            value={speed}
            onChange={(e) => rate(Number(e.target.value))}
          >
            {[0.25, 0.5, 1].map((s) => (
              <option key={s} value={s}>
                {s}×
              </option>
            ))}
          </select>
        </div>
      </div>
    </>
  );
}

function Decision({ study }: { study: Study }) {
  const row = study.matrix[0];
  if (!row) return null;
  const promoted = study.decisions.at(-1) === "promote";
  return (
    <aside className="panel pad ar-decision">
      <h2>
        <Trophy aria-hidden /> {promoted ? "G2" : "G1"} · League champion
      </h2>
      <p>
        {promoted
          ? "G2 passed all three gates."
          : study.decisions.includes("rollback")
            ? "G1 restored by rollback."
            : `G1 retained. Held by ${study.reasons.join(", ")}.`}
      </p>
      <h3>G2 against G1</h3>
      <strong className="ar-big">
        {pct(1 - score(row))} <small>score</small>
      </strong>
      <div className="ar-band" aria-hidden>
        {[row.losses, row.draws, row.wins].map((n, i) => (
          <span key={["wins", "draws", "losses"][i]} style={{ width: `${n}%` }} />
        ))}
      </div>
      <p>
        {row.losses} {row.losses === 1 ? "win" : "wins"} · {row.draws}{" "}
        {row.draws === 1 ? "draw" : "draws"} · {row.wins} {row.wins === 1 ? "loss" : "losses"}
      </p>
      {study.stats.slice(0, 2).every((r) => r.captures === 0) && (
        <p>Neither generation won by relay capture.</p>
      )}
      <h3>95% paired interval</h3>
      <p>
        {pct(1 - row.high)}–{pct(1 - row.low)} · Lower bound must exceed 50%.
      </p>
      <h3>Score change by opponent</h3>
      {study.stats.slice(2).map((o) => {
        const series = study.matrix.filter((r) => r.b === o.name);
        const a = series[0],
          b = series[1];
        if (!a || !b) return null;
        const delta = 100 * (score(b) - score(a));
        return (
          <div className="ar-row" key={o.name}>
            <span>{o.name}</span>
            <strong>
              {delta > 0 ? "+" : ""}
              {delta.toFixed(1)} pp
            </strong>
          </div>
        );
      })}
      <p>A drop over 10 points blocks promotion.</p>
      <h3>Destination retention</h3>
      {Object.entries(study.retention).map(([k, v]) => (
        <div className="ar-row" key={k}>
          <span>{k}</span>
          <strong>{v.join("/50 · ")}/50</strong>
        </div>
      ))}
      <p>G2 needs 45 on both panels and at most 10 fewer successes overall.</p>
    </aside>
  );
}

function League({ study }: { study: Study }) {
  const [pair, choose] = useState(0);
  const [seed, select] = useState(0);
  const [swap, flip] = useState(false);
  const url = `/arena/${study.tag}/${100 * pair + 2 * seed + Number(swap)}`;
  const match = study.matrix[pair];
  if (!match) return null;
  return (
    <>
      <div className="ar-grid">
        <section className="panel ar-player">
          <div className="ar-pick">
            <select
              aria-label="Matchup"
              value={pair}
              onChange={(e) => choose(Number(e.target.value))}
            >
              {study.matrix.map((p, i) => (
                <option key={p.a + p.b} value={i}>
                  {p.a} vs {p.b}
                </option>
              ))}
            </select>
            <select
              aria-label="Paired seed"
              value={seed}
              onChange={(e) => select(Number(e.target.value))}
            >
              {Array.from({ length: 50 }, (_, i) => 700000 + i).map((seedValue) => (
                <option key={seedValue} value={seedValue - 700000}>
                  Seed {seedValue}
                </option>
              ))}
            </select>
            <button type="button" aria-pressed={swap} onClick={() => flip(!swap)}>
              <ArrowLeftRight /> Swap sides
            </button>
          </div>
          <Replay key={url} url={url} />
        </section>
        <Decision study={study} />
      </div>
      <section className="panel pad ar-comparison">
        <h2>Head to head</h2>
        <p>
          Each row shows the first policy’s results over 50 side-swapped pairs. A draw earns half
          a point. Select a matchup to replay it.
        </p>
        <section className="ar-scroll" aria-label="Paired results">
          <table>
            <thead>
              <tr>
                {["Matchup", "W / D / L", "Score", "95% interval", "Left", "Right"].map((h) => (
                  <th key={h}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {study.matrix.map((r, i) => (
                <tr key={r.a + r.b}>
                  <td>
                    <button
                      type="button"
                      aria-pressed={i === pair}
                      onClick={() => {
                        choose(i);
                        document.querySelector(".ar-player")?.scrollIntoView({ block: "center" });
                      }}
                    >
                      {r.a} vs {r.b}
                    </button>
                  </td>
                  <td>
                    {r.wins} / {r.draws} / {r.losses}
                  </td>
                  <td>{pct(score(r))}</td>
                  <td>
                    {pct(r.low)}–{pct(r.high)}
                  </td>
                  <td>{pct(r.left)}</td>
                  <td>{pct(r.right)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
        <p>
          {study.cycles.length
            ? study.cycles.map((c) => c.join(" → ")).join(" · ")
            : "No three-way win cycle detected."}
        </p>
        <h2>Behavior across opponents</h2>
        <p>
          400 duels per policy. Elo updates in fixture order. Higher entropy means a wider mix of
          tactics. Lanes count occupied two-metre strips.
        </p>
        <section className="ar-scroll" aria-label="Behavior">
          <table>
            <thead>
              <tr>
                {["Policy", "Elo", "Entropy · bits", "Lanes", "Relay wins"].map((h) => (
                  <th key={h}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {study.stats.map((r) => (
                <tr key={r.name}>
                  <td>{r.name}</td>
                  <td>{r.rating.toFixed(1)}</td>
                  <td>{r.entropy.toFixed(2)}</td>
                  <td>{r.lanes}</td>
                  <td>{r.captures}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
        <details>
          <summary>Training opponents by generation</summary>
          <p>
            Episodes and decisions for each frozen group. G0 starts from scratch. Each later
            generation continues its parent’s table.
          </p>
          {study.training.map((t, i) => (
            <div className="ar-row" key={`G${study.training.indexOf(t)}`}>
              <strong>G{i}</strong>
              {Object.entries(t.draws).map(([k, v]) => (
                <span key={k}>
                  {k} · {v} / {t.steps[k]}
                </span>
              ))}
            </div>
          ))}
        </details>
      </section>
    </>
  );
}

export function Arena() {
  const [archive, set] = useState<Archive>();
  const [error, fail] = useState(false);
  const [attempt, retry] = useState(0);
  const [tag, pick] = useState("");
  useEffect(() => {
    const controller = new AbortController();
    ask<Archive>("/arena", {
      cache: attempt ? "reload" : "no-store",
      signal: AbortSignal.any([controller.signal, AbortSignal.timeout(6500)]),
    })
      .then((a) => {
        if (!controller.signal.aborted) set(a);
      })
      .catch(() => {
        if (!controller.signal.aborted) fail(true);
      });
    return () => controller.abort();
  }, [attempt]);
  const study = archive?.studies.find((s) => s.tag === tag) ?? archive?.studies[0];
  return (
    <div className="arena">
      <PageTitle title="Self-play" description="Meridian · Frozen opponent league">
        {archive && archive.studies.length > 1 && (
          <select aria-label="League" value={study?.tag} onChange={(e) => pick(e.target.value)}>
            {archive.studies.map((s) => (
              <option key={s.tag} value={s.tag}>
                {s.tag.slice(0, 8)}
              </option>
            ))}
          </select>
        )}
        <button
          type="button"
          onClick={() => {
            fail(false);
            set(undefined);
            retry(attempt + 1);
          }}
        >
          <RefreshCw /> Refresh
        </button>
      </PageTitle>
      {archive?.incomplete ? (
        <p role="status">{archive.incomplete} incomplete or unverified studies excluded.</p>
      ) : null}
      {error ? (
        <p role="alert">
          League unavailable. Restart the current console when idle, pair and refresh.
        </p>
      ) : !archive ? (
        <p role="status">Reading the league…</p>
      ) : study ? (
        <League key={study.tag} study={study} />
      ) : (
        <section className="panel pad">
          <h2>No verified league yet</h2>
          <p>Run the bounded league from the project terminal and refresh after evaluation.</p>
        </section>
      )}
    </div>
  );
}
