import { useEffect, useRef, useState } from "react";
import {
  ChevronFirst,
  ChevronLast,
  Minus,
  Pause,
  Play,
  Plus,
  Scan,
  StepBack,
  StepForward,
  Move,
  MapPin,
} from "lucide-react";
import { PageTitle } from "../components";
import { ask, message, pilotError } from "../connection";
import {
  arrow,
  bound,
  initial,
  invert,
  project,
  seconds,
  summarize,
  visible,
  zoom,
  type Fixture,
  type Floor,
  type XY,
} from "./geometry";
import { radar, Radar, Credit } from "./Radar";
import "./maps.css";

export function Maps({ online }: { online: boolean }) {
  const [training, choose] = useState(false);
  if (!online) return <p role="status">Waiting for a current connection.</p>;
  return (
    <>
      <PageTitle
        title="Maps"
        description={
          training
            ? "Mirage · Training match · First live round"
            : "Coordinate calibration · Generated tracks only"
        }
      >
        <button type="button" className="light" onClick={() => choose(!training)}>
          {training ? "Show calibration" : "Review training round"}
        </button>
      </PageTitle>
      <MapSource key={String(training)} training={training} />
    </>
  );
}

function MapSource({ training }: { training: boolean }) {
  const [fixture, set] = useState<Fixture | null>(null);
  const [attempt, retry] = useState(0);
  const [fault, report] = useState("");
  useEffect(() => {
    let timer: number | undefined;
    let live = true;
    if (attempt > 0) report("");
    const load = () =>
      ask<Fixture | null>(training ? "/pilot/replay" : "/maps/calibration", {
        signal: AbortSignal.timeout(7000),
      })
        .then((data) => {
          if (!live) return;
          if (!data) {
            set(null);
            report(
              "No training preview is available. Check the pilot selection and source review.",
            );
            return;
          }
          if (
            data.kind !== (training ? "training" : "generated") ||
            data.schema !== 1 ||
            data.tracks.length !== 2
          )
            throw Error();
          set(data);
          if (training) timer = window.setTimeout(load, 12000);
        })
        .catch((error) => {
          if (live) {
            set(null);
            report(training ? pilotError(error) : message(error));
          }
        });
    void load();
    return () => {
      window.clearTimeout(timer);
      live = false;
    };
  }, [training, attempt]);
  return (
    <>
      {fault ? (
        <p role="alert" className="notice">
          {fault}
          <button type="button" onClick={() => retry((n) => n + 1)}>
            Retry
          </button>
        </p>
      ) : fixture ? (
        <Workbench data={fixture} />
      ) : (
        <p role="status">Loading coordinate grid…</p>
      )}
    </>
  );
}
const colors = ["#62d8f4", "#f6b873"];
const rates = [0.25, 0.5, 1, 2];
function Workbench({ data }: { data: Fixture }) {
  const { profile: g, tracks, step_us: step } = data;
  const real = data.kind === "training";
  const available =
    real && !!radar && g.map_id === "de_mirage" && [10680, 10752].includes(g.build);
  const [art, showArt] = useState(true);
  const mapped = available && art;
  const display = (us: number) => (real ? `${(us / 1e6).toFixed(4)} s` : seconds(us));
  const unit = real ? 3 : 1;
  const width = g.xmax - g.xmin,
    height = g.ymax - g.ymin;
  const last = (tracks[0]?.points.length ?? 1) - 1;
  const [frame, setFrame] = useState(real ? 0 : last);
  const [playing, play] = useState(false);
  const anchor = useRef(0);
  const [rate, speed] = useState(1);
  const [level, floor] = useState<Floor>("all");
  const [paths, trace] = useState(true);
  const [heat, density] = useState(!real);
  const [focus, select] = useState("Both");
  const [cam, move] = useState(initial);
  const drag = useRef<{ point: XY; origin: typeof initial } | null>(null);
  const [cursor, probe] = useState<XY | null>(null);
  const center = { x: width / 2, y: height / 2 };
  const seek = (n: number) => {
    play(false);
    setFrame(Math.max(0, Math.min(last, n)));
  };
  useEffect(() => {
    if (!playing) return;
    const start = performance.now();
    const from = anchor.current;
    const period = step / (rate * 1000);
    let timer: number;
    const update = () => {
      const elapsed = performance.now() - start;
      const passed = Math.floor(elapsed / period);
      setFrame(Math.min(last, from + passed));
      if (from + passed >= last) play(false);
      else timer = window.setTimeout(update, Math.ceil((passed + 1) * period - elapsed));
    };
    update();
    return () => window.clearTimeout(timer);
  }, [playing, last, step, rate]);
  const rows = tracks
    .map((t, i) => ({
      ...t,
      color: colors[i] ?? "white",
      p: t.points[frame],
      stats: summarize(t, level, frame, g),
    }))
    .filter((row) => focus === "Both" || row.name === focus);
  function local(e: React.PointerEvent<SVGSVGElement>) {
    const matrix = e.currentTarget.getScreenCTM();
    if (!matrix) return null;
    const { x, y } = new DOMPoint(e.clientX, e.clientY).matrixTransform(matrix.inverse());
    return { x, y };
  }
  const total = rows.reduce((n, t) => n + t.stats.dwell, 0);
  const tiles = new Map<string, { x: number; y: number; us: number }>();
  for (const row of rows)
    for (const cell of row.stats.bins) {
      const key = `${cell.x}/${cell.y}`;
      tiles.set(key, { ...cell, us: (tiles.get(key)?.us ?? 0) + cell.us });
    }
  const peak = Math.max(0, ...[...tiles.values()].map((c) => c.us));
  return (
    <div className="atlas">
      <section className="panel atlas-chart" aria-label="Grid and playback">
        <header className="between">
          <div className="actions">
            <select
              aria-label="Height band"
              value={level}
              onChange={(e) => floor(e.target.value as Floor)}
            >
              <option value="all">All heights</option>
              <option value="lower">Lower · Z &lt; {g.split_z}</option>
              <option value="upper">Upper · Z ≥ {g.split_z}</option>
              <option value="unknown">Unknown Z</option>
            </select>
            <select
              aria-label="Track filter"
              value={focus}
              onChange={(e) => select(e.target.value)}
            >
              <option value="Both">Both tracks</option>
              {tracks.map((t) => (
                <option key={t.name} value={t.name}>
                  Track {t.name}
                </option>
              ))}
            </select>
          </div>
          <div className="actions">
            {available && (
              <label>
                <input
                  type="checkbox"
                  checked={art}
                  onChange={(e) => showArt(e.target.checked)}
                />{" "}
                Map
              </label>
            )}
            <label>
              <input type="checkbox" checked={paths} onChange={(e) => trace(e.target.checked)} />
              Paths
            </label>
            <label>
              <input type="checkbox" checked={heat} onChange={(e) => density(e.target.checked)} />
              Dwell
            </label>
          </div>
        </header>
        <div className={mapped ? "atlas-field mapped" : "atlas-field"}>
          <svg
            className="world"
            viewBox={
              mapped
                ? "0 0 5000 4000"
                : `${-90 * unit} ${-62 * unit} ${width + 180 * unit} ${height + 150 * unit}`
            }
            role="img"
            aria-label={
              real
                ? "Recorded Mirage world grid, positive X right and positive Y up"
                : "Generated world grid, positive X right and positive Y up"
            }
            onPointerDown={(e) => {
              const point = local(e);
              if (!point || e.button !== 0) return;
              e.currentTarget.setPointerCapture(e.pointerId);
              drag.current = { point, origin: cam };
            }}
            onPointerUp={() => {
              drag.current = null;
            }}
            onLostPointerCapture={() => {
              drag.current = null;
            }}
            onPointerLeave={() => probe(null)}
            onPointerMove={(e) => {
              const p = local(e);
              if (!p) return;
              const d = drag.current;
              if (d)
                move(
                  bound(
                    { ...cam, x: d.origin.x + p.x - d.point.x, y: d.origin.y + p.y - d.point.y },
                    g,
                  ),
                );
              probe(
                p.x >= 0 && p.y >= 0 && p.x <= width && p.y <= height ? invert(p, g, cam) : null,
              );
            }}
          >
            <title>World positions in native units</title>
            <defs>
              <pattern
                id="cal-minor"
                width={g.cell}
                height={g.cell}
                patternUnits="userSpaceOnUse"
              >
                <path
                  d={`M${g.cell} 0H0V${g.cell}`}
                  fill="none"
                  stroke="#33434d"
                  strokeWidth="2"
                  vectorEffect="non-scaling-stroke"
                />
              </pattern>
              <clipPath id="cal-clip">
                <rect width={width} height={mapped ? 4000 : height} />
              </clipPath>
            </defs>
            <g clipPath="url(#cal-clip)">
              <rect width={width} height={height} fill="#10191f" />
              <g transform={`translate(${cam.x} ${cam.y}) scale(${cam.k})`}>
                {mapped ? (
                  <Radar grid={g} />
                ) : (
                  <rect width={width} height={height} fill="url(#cal-minor)" />
                )}
                {heat &&
                  [...tiles.values()].map((t) => (
                    <rect
                      key={`${t.x}-${t.y}`}
                      className="dwell-bin"
                      x={t.x + 1}
                      y={t.y + 1}
                      width={g.cell - 2}
                      height={g.cell - 2}
                      fill="#74d6a3"
                      opacity={0.09 + (0.55 * t.us) / peak}
                    >
                      <title>
                        {seconds(t.us)} · {((100 * t.us) / total).toFixed(1)}%
                      </title>
                    </rect>
                  ))}
                <path
                  d={`M0 ${g.ymax}H${width}M${-g.xmin} 0V${height}`}
                  stroke={mapped ? "none" : "#52656e"}
                  strokeDasharray="6 5"
                  vectorEffect="non-scaling-stroke"
                />
                {paths &&
                  rows.map((t) => (
                    <path
                      className="route-line"
                      key={t.name}
                      d={t.stats.path}
                      fill="none"
                      stroke={t.color}
                      strokeWidth="2.6"
                      strokeLinejoin="round"
                      strokeLinecap="round"
                      vectorEffect="non-scaling-stroke"
                    />
                  ))}
              </g>
              {rows.map(({ p, name, color }) => {
                if (!p || !visible(p, g, level)) return null;
                const q = project(p, g, cam),
                  v = arrow(p.yaw);
                return (
                  <g
                    className="track-marker"
                    key={name}
                    transform={`translate(${q.x} ${q.y}) scale(${mapped ? 4 : unit})`}
                  >
                    <circle r="33" fill={color} opacity=".14" />
                    <path d={`M0 0L${v.x * 47} ${v.y * 47}`} strokeWidth="7" stroke={color} />
                    <circle r="21" fill={color} stroke="#101417" strokeWidth="4" />
                    <text
                      y="10"
                      textAnchor="middle"
                      fontSize="28"
                      fontWeight="700"
                      fill="#101417"
                    >
                      {name}
                    </text>
                  </g>
                );
              })}
            </g>
            {!mapped && (
              <>
                <rect
                  width={width}
                  height={height}
                  fill="none"
                  stroke="#52656e"
                  strokeWidth="2"
                />
                <g fill="#b3c6cf" fontSize={26 * unit} fontFamily="monospace">
                  {[0, 1, 2, 3, 4, 5, 6, 7, 8].map((i) => (
                    <text key={i} x={(i * width) / 8} y={height + 42 * unit} textAnchor="middle">
                      {Math.round(invert({ x: (i * width) / 8, y: 0 }, g, cam).x)}
                    </text>
                  ))}
                  {[0, 1, 2, 3, 4, 5, 6].map((i) => (
                    <text key={i} x={-14 * unit} y={(i * height) / 6 + 8 * unit} textAnchor="end">
                      {Math.round(invert({ x: 0, y: (i * height) / 6 }, g, cam).y)}
                    </text>
                  ))}
                  <text x="0" y={-20 * unit}>
                    +Y ↑
                  </text>
                  <text x={width} y={-20 * unit} textAnchor="end">
                    +X →
                  </text>
                </g>
              </>
            )}
          </svg>
          {mapped && <Credit />}
        </div>
        <div className="atlas-zoom between">
          <div className="actions">
            <button
              type="button"
              aria-label="Zoom out"
              disabled={cam.k === 1}
              onClick={() => move(zoom(cam, center, 0.5, g))}
            >
              <Minus />
            </button>
            <code>{cam.k}×</code>
            <button
              type="button"
              aria-label="Zoom in"
              disabled={cam.k === 8}
              onClick={() => move(zoom(cam, center, 2, g))}
            >
              <Plus />
            </button>
            <button type="button" aria-label="Reset view" onClick={() => move(initial)}>
              <Scan />
            </button>
            <button
              type="button"
              disabled={cam.k === 1}
              aria-label="Pan with arrow keys"
              title="Pan with arrow keys"
              onKeyDown={(e) => {
                const delta: Record<string, number[]> = {
                  ArrowUp: [0, 100],
                  ArrowDown: [0, -100],
                  ArrowLeft: [100, 0],
                  ArrowRight: [-100, 0],
                };
                const shift = delta[e.key];
                if (!shift) return;
                e.preventDefault();
                move(
                  bound({ ...cam, x: cam.x + (shift[0] ?? 0), y: cam.y + (shift[1] ?? 0) }, g),
                );
              }}
              onClick={() =>
                move({ ...cam, x: (1 - cam.k) * center.x, y: (1 - cam.k) * center.y })
              }
            >
              <Move />
            </button>
          </div>
          <small>
            {cursor
              ? `X ${cursor.x.toFixed(1)} · Y ${cursor.y.toFixed(1)}`
              : `${g.cell} × ${g.cell} world units per cell`}
          </small>
        </div>
        <div className="transport">
          <input
            type="range"
            aria-label={real ? "Replay timeline" : "Calibration timeline"}
            min={0}
            max={last}
            value={frame}
            aria-valuetext={display(frame * step)}
            onChange={(e) => seek(e.target.valueAsNumber)}
          />
          <div className="between">
            <div className="actions">
              <button
                type="button"
                aria-label="First sample"
                disabled={!frame}
                onClick={() => seek(0)}
              >
                <ChevronFirst />
              </button>
              <button
                type="button"
                aria-label="Previous sample"
                disabled={!frame}
                onClick={() => seek(frame - 1)}
              >
                <StepBack />
              </button>
              <button
                type="button"
                className="primary"
                aria-label={playing ? "Pause playback" : "Play tracks"}
                onClick={() => {
                  anchor.current = frame === last ? 0 : frame;
                  play(!playing);
                }}
              >
                {playing ? <Pause /> : <Play />}
              </button>
              <button
                type="button"
                aria-label="Next sample"
                disabled={frame === last}
                onClick={() => seek(frame + 1)}
              >
                <StepForward />
              </button>
              <button
                type="button"
                aria-label="Last sample"
                disabled={frame === last}
                onClick={() => seek(last)}
              >
                <ChevronLast />
              </button>
            </div>
            <code>
              {display(frame * step)} / {display(last * step)}
            </code>
            <select
              aria-label="Playback speed"
              value={rate}
              onChange={(e) => {
                anchor.current = frame;
                speed(Number(e.target.value));
              }}
            >
              {rates.map((n) => (
                <option key={n} value={n}>
                  {n}×
                </option>
              ))}
            </select>
          </div>
        </div>
      </section>
      <aside className="panel atlas-detail">
        <h2>
          <MapPin size={18} aria-hidden />
          Sample {frame + 1} of {last + 1}
        </h2>
        <p>
          {real ? "Recorded" : "Generated"} · {1e6 / step} Hz · Grid v{g.version}
        </p>
        {rows.map(
          ({ name, p, color, stats }) =>
            p && (
              <section key={name}>
                <div className="between">
                  <h3 style={{ color }}>Track {name}</h3>
                  <small>Life {p.life}</small>
                </div>
                {visible(p, g, level) ? (
                  <dl className="pose">
                    {Object.entries({ X: p.x, Y: p.y, Z: p.z, Yaw: p.yaw }).map(([k, v]) => (
                      <div key={k}>
                        <dt>{k}</dt>
                        <dd>
                          {v === null ? "Unknown" : v.toFixed(1) + (k === "Yaw" ? "°" : "")}
                        </dd>
                      </div>
                    ))}
                  </dl>
                ) : (
                  <p>Outside selected height band</p>
                )}
                <div className="between">
                  <span>Valid dwell</span>
                  <strong>{seconds(stats.dwell)}</strong>
                </div>
                <div className="between">
                  <span>Filtered / excluded</span>
                  <span>
                    {seconds(stats.filtered)} / {seconds(stats.excluded)}
                  </span>
                </div>
              </section>
            ),
        )}
        {real && data.deaths_us && (
          <section>
            <h3>
              Round deaths · {data.deaths_us.filter((t) => t <= frame * step).length} of{" "}
              {data.deaths_us.length}
            </h3>
            <div className="actions" style={{ flexWrap: "wrap", gap: "6px" }}>
              {data.deaths_us.map((t, i) => (
                <button
                  key={`${t}-${data.deaths_us?.slice(0, i).filter((x) => x === t).length}`}
                  type="button"
                  aria-label={`Death ${i + 1} at ${display(t)}`}
                  onClick={() => seek(Math.min(last, Math.ceil(t / step)))}
                >
                  {display(t)}
                </button>
              ))}
            </div>
            <p>All players. Jump to the first displayed sample at or after a death.</p>
          </section>
        )}
        <section className="dwell-summary">
          <h3>Occupancy</h3>
          <p>
            {total
              ? `${tiles.size} cells · ${(total / 1e6).toFixed(1)} player-seconds`
              : "No valid intervals at this selection."}
          </p>
          {heat && total > 0 && (
            <>
              <div className="scale">
                {[1, 2, 3, 4, 5, 6, 7, 8].map((n) => (
                  <i key={n} style={{ opacity: 0.09 + (0.55 * n) / 8 }} />
                ))}
              </div>
              <div className="between">
                <small>Low dwell</small>
                <small>Peak {((100 * peak) / total).toFixed(1)}%</small>
              </div>
            </>
          )}
        </section>
        <details>
          <summary>How to read the grid</summary>
          <p>
            Each valid interval adds time to its starting cell up to the cursor. Both tracks share
            the same time and height filters. Unknown height has its own band.{" "}
            {real
              ? "A and B are two players with uninterrupted histories through this round. This selection favors survivors. Height bands use a numeric threshold. Actual floor boundaries are unknown."
              : "Track B changes life at 8.7 s. Paths break there."}
          </p>
          <p>
            Drag a zoomed grid or focus Pan and use the arrow keys. Select Pan to center. The
            timeline steps by {step / 1000} ms.{" "}
            {real
              ? "Positions and yaw are recorded. Dwell is derived. The map is a reference drawing. Visibility is unknown."
              : "No recording or map image is loaded."}
          </p>
        </details>
      </aside>
    </div>
  );
}
