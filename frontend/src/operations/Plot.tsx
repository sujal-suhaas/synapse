import { memo, useEffect, useRef, useState } from "react";
import { when } from "../model";
import type { Frame } from "./data";
import { offset, pct, trace, type Series } from "./measure";

const height = 200;
function Lines({
  items,
  series,
  start,
  end,
  width,
}: {
  items: Frame[];
  series: Series;
  start: number;
  end: number;
  width: number;
}) {
  const cpu = series === "cpu_percent";
  return (
    <g className={cpu ? "cpu-line" : "gpu-line"}>
      {trace(items, series).map((group) => {
        const points = group.map(({ index, value }) => {
          const item = items[index];
          const x = item ? offset(item, start, end) * width : 0;
          return { x: Math.round(x * 10) / 10, y: height * (1 - value / 100) };
        });
        const first = points[0],
          last = points.at(-1);
        if (!first || !last) return null;
        if (points.length === 1)
          return <circle key={first.x} cx={first.x} cy={first.y} r={2.5} fill="currentColor" />;
        const line = points
          .map(({ x, y }, i) => `${i === 0 ? "M" : "L"}${x} ${y.toFixed(1)}`)
          .join(" ");
        return (
          <g key={first.x}>
            {cpu && (
              <path
                d={`${line} V${height} H${first.x} Z`}
                fill="currentColor"
                fillOpacity="0.065"
              />
            )}
            <path
              d={line}
              stroke="currentColor"
              strokeWidth="2"
              fill="none"
              vectorEffect="non-scaling-stroke"
              strokeLinejoin="round"
              strokeDasharray={cpu ? undefined : "6 4"}
            />
          </g>
        );
      })}
    </g>
  );
}
const Curves = memo(function Curves({
  items,
  width,
  start,
  end,
}: {
  items: Frame[];
  width: number;
  start: number;
  end: number;
}) {
  return (
    <>
      <Lines items={items} width={width} start={start} end={end} series="cpu_percent" />
      <Lines items={items} width={width} start={start} end={end} series="gpu_percent" />
    </>
  );
});

type Props = {
  items: Frame[];
  selected: Frame;
  choose: (item: Frame) => void;
  hover: (id: number | null) => void;
  fixed: boolean;
};
export function Plot({ items, selected, choose, hover, fixed }: Props) {
  const box = useRef<HTMLDivElement>(null);
  const [width, setWidth] = useState(160);
  const ready =
    items.length > 1 && items.some((f) => f.cpu_percent !== null || f.gpu_percent !== null);
  useEffect(() => {
    const target = box.current;
    if (!ready || !target) return;
    const observer = new ResizeObserver(() => setWidth(Math.max(1, target.clientWidth)));
    observer.observe(target);
    return () => observer.disconnect();
  }, [ready]);
  const first = items[0],
    last = items.at(-1);
  if (!first || !last || !ready)
    return (
      <div className="no-plot" role="status">
        {items.length < 2
          ? "Waiting for a second timestamped reading…"
          : "No utilization readings in this window. Check the sensor details."}
      </div>
    );
  const start = Date.parse(first.recorded_at),
    end = Date.parse(last.recorded_at);
  const point = offset(selected, start, end) * width;
  const ticks = Math.max(
    1,
    Math.min(5, Math.floor(width / 118), Math.floor((end - start) / 1000)),
  );
  function nearest(fraction: number) {
    const time = start + (end - start) * fraction;
    return items.reduce((best, f) =>
      Math.abs(Date.parse(f.recorded_at) - time) < Math.abs(Date.parse(best.recorded_at) - time)
        ? f
        : best,
    );
  }
  const markX = point;
  return (
    <div className="plot-area">
      <div className="y-axis" aria-hidden>
        {[100, 75, 50, 25, 0].map((n) => (
          <span key={n}>{n}%</span>
        ))}
      </div>
      <div className="plot-frame" ref={box}>
        <svg
          className="plot"
          viewBox={`0 0 ${width} ${height}`}
          preserveAspectRatio="none"
          aria-hidden="true"
        >
          <title>Host CPU and selected GPU utilization over local time</title>
          {[0, 50, 100, 150, 200].map((y) => (
            <line
              key={y}
              x1={0}
              y1={y}
              x2={width}
              y2={y}
              className="grid-line"
              strokeDasharray={y === 200 ? undefined : "3 4"}
            />
          ))}
          <Curves items={items} start={start} end={end} width={width} />
          <line className="cursor" x1={point} y1={0} x2={point} y2={height} />
          {selected.cpu_percent !== null && (
            <circle
              className="cpu-line marker"
              cx={markX}
              cy={height * (1 - selected.cpu_percent / 100)}
              r={4.6}
            />
          )}
          {selected.gpu_percent !== null && (
            <rect
              className="gpu-line marker"
              x={markX - 4.25}
              y={height * (1 - selected.gpu_percent / 100) - 4.25}
              width={8.5}
              height={8.5}
              rx={1}
            />
          )}
        </svg>
        <input
          className="scrubber"
          type="range"
          aria-label="Inspect sample"
          min={0}
          max={items.length - 1}
          step={1}
          value={items.indexOf(selected)}
          aria-valuetext={`${when(selected.recorded_at)}, CPU ${pct(selected.cpu_percent)}, GPU ${pct(selected.gpu_percent)}`}
          onChange={(e) => {
            const frame = items[e.target.valueAsNumber];
            if (frame) choose(frame);
          }}
          onPointerDown={(e) => {
            const bounds = e.currentTarget.getBoundingClientRect();
            e.preventDefault();
            e.currentTarget.focus();
            e.currentTarget.setPointerCapture(e.pointerId);
            choose(nearest((e.clientX - bounds.left) / bounds.width));
          }}
          onPointerMove={(e) => {
            if (fixed && !e.buttons) return;
            const bounds = e.currentTarget.getBoundingClientRect();
            const sample = nearest((e.clientX - bounds.left) / bounds.width);
            if (e.buttons) choose(sample);
            else hover(sample.sequence);
          }}
          onPointerLeave={() => hover(null)}
          onKeyDown={(e) => {
            if (e.key === "Escape") choose(last);
          }}
          onFocus={() => hover(null)}
        />
        <div className="x-axis" aria-hidden>
          {Array.from({ length: ticks + 1 }, (_, index) =>
            Math.round(start + (index * (end - start)) / ticks),
          ).map((time, index) => (
            <span key={time} style={{ left: `${(index / ticks) * 100}%` }}>
              {when(new Date(time).toISOString())}
            </span>
          ))}
        </div>
      </div>
    </div>
  );
}

export function SampleTable({
  items,
  choose,
  selected,
}: {
  items: Frame[];
  choose: (f: Frame) => void;
  selected: Frame;
}) {
  return (
    <div className="sample-table">
      <table>
        <caption className="sr-only">
          System utilization. Select a time to inspect all counters for the same sample.
        </caption>
        <thead>
          <tr>
            <th scope="col">Local time</th>
            <th scope="col">CPU (%)</th>
            <th scope="col">GPU (%)</th>
            <th scope="col">GPU (°C)</th>
          </tr>
        </thead>
        <tbody>
          {[...items].reverse().map((item) => (
            <tr key={item.sequence} data-picked={item === selected}>
              <th scope="row">
                <button
                  type="button"
                  className="light"
                  aria-pressed={item === selected}
                  onClick={() => choose(item)}
                >
                  {when(item.recorded_at)}
                </button>
              </th>
              <td>{item.cpu_percent ?? "Unavailable"}</td>
              <td>{item.gpu_percent ?? "Unavailable"}</td>
              <td>{item.gpu_temperature_c ?? "Unavailable"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
