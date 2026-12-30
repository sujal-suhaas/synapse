type Point = [number, number];
type Entity = { pos: Point; heading: number; hp: number; ammo: number };
export type Frame = Entity & {
  sentry: Entity | null;
  velocity: Point;
  progress: number;
  cooldown: number;
  rays: number[];
  goal: [number, number, number];
  contact: [number, number, number];
  events: { id: string; kind: string; reward: number }[];
};
export type Setup = {
  layout: string;
  seed: number;
  mirrored: boolean;
  mode: string;
  cap: number;
};
export type Trace = Setup & {
  version: string;
  actions: [number, number, number, number][];
  hashes: string[];
  binding: string;
};
export type View = "runner" | "spectator" | "headless";
export type Episode = {
  course: {
    width: number;
    height: number;
    walls: [number, number, number, number][];
    goal: Point | null;
    dt: number;
    radius: number;
    sight: number;
    half_fov: number;
    hold: number;
    goal_radius: number;
    timeout: number;
  };
  frames: Frame[];
  steps: number;
  trace: Trace;
  view: View;
  outcome: string;
  reward: number;
};

function marker({ pos: [x, y], heading, hp }: Entity, runner: boolean) {
  const color = runner ? "#66e8fa" : "#ffad76";
  return (
    <g transform={`translate(${x} ${y})`}>
      {hp ? (
        <>
          <circle fill={color} opacity=".14" r=".85" />
          <circle r=".45" fill={color} stroke="#0b171d" strokeWidth=".09" />
          <path
            transform={`rotate(${(heading * 180) / Math.PI})`}
            d="M.97 0 .48 -.29 .53 0 .48 .29Z"
            fill={color}
          />
          <circle r=".13" fill="#10303b" />
        </>
      ) : (
        <path d="M-.22 -.22L.22 .22M-.22 .22L.22 -.22" stroke={color} strokeWidth=".09" />
      )}
    </g>
  );
}

export function Course({
  run,
  at,
  frame,
  rays,
  trail,
}: {
  run: Episode;
  at: number;
  frame: Frame;
  rays: boolean;
  trail: boolean;
}) {
  const c = run.course;
  const [x, y] = frame.pos;
  function locate([known, along, across]: [number, number, number]): Point | null {
    const cs = Math.cos(frame.heading) * c.sight,
      sn = Math.sin(frame.heading) * c.sight;
    return known ? [x + cs * along - sn * across, y + sn * along + cs * across] : null;
  }
  const contact = locate(frame.contact);
  const goal = c.goal ?? locate(frame.goal);
  const view = frame.rays.map((d, i) => {
    const a = frame.heading + c.half_fov * ((2 * i) / (frame.rays.length - 1) - 1);
    return [x + Math.cos(a) * d * c.sight, y + Math.sin(a) * d * c.sight].join(",");
  });
  const path = run.frames
    .slice(0, at + 1)
    .map((f) => f.pos.join(","))
    .join(" ");
  return (
    <svg
      className="relay-map"
      role="img"
      aria-label={`${run.trace.layout} course, ${run.view} view. Runner at ${x.toFixed(1)}, ${y.toFixed(1)} metres.`}
      viewBox="-.7 -.7 28.4 17.4"
    >
      <defs>
        <pattern id="relay-grid" width="1" height="1" patternUnits="userSpaceOnUse">
          <path d="M0 1V0H1" stroke="#24404c" strokeWidth=".033" fill="none" />
          <circle r=".046" fill="#4c707d" />
        </pattern>
        <pattern
          id="relay-hatch"
          width=".38"
          height=".38"
          patternUnits="userSpaceOnUse"
          patternTransform="rotate(45)"
        >
          <rect width=".38" height=".38" fill="#293e4b" />
          <path stroke="#395360" strokeWidth=".08" d="M0 0V.38" />
        </pattern>
        <radialGradient id="relay-range" cx=".5" cy=".5" r=".55">
          <stop stopColor="#4ee7f9" stopOpacity=".23" />
          <stop offset="1" stopColor="#4ee7f9" stopOpacity=".06" />
        </radialGradient>
      </defs>
      <rect
        width={c.width}
        height={c.height}
        fill="url(#relay-grid)"
        stroke="#507181"
        strokeWidth=".065"
      />
      {rays && (
        <g>
          <polygon
            points={`${x},${y} ${view.join(" ")}`}
            fill="url(#relay-range)"
            stroke="#52e2f7"
            strokeOpacity=".55"
            strokeWidth=".035"
          />
          {view.map((p, i) => (
            <polyline
              key={p + String(i)}
              points={`${x},${y} ${p}`}
              stroke="#51c8db"
              strokeWidth=".025"
              opacity=".55"
            />
          ))}
        </g>
      )}
      {c.walls.map(([a, b, d, e]) => (
        <g key={[a, b].join(",")}>
          <rect x={a + 0.12} y={b + 0.18} width={d - a} height={e - b} rx=".05" fill="#070e13" />
          <rect
            x={a}
            y={b}
            width={d - a}
            height={e - b}
            rx=".05"
            fill="url(#relay-hatch)"
            stroke="#618090"
            strokeWidth=".055"
          />
          <path d={`M${a} ${b}H${d}`} stroke="#8aa5af" strokeWidth=".085" />
        </g>
      ))}
      {goal && (
        <g transform={`translate(${goal[0]} ${goal[1]})`}>
          <circle
            r={c.goal_radius}
            fill="#60daa3"
            fillOpacity=".15"
            stroke="#7fe6ab"
            strokeWidth=".08"
            strokeDasharray=".18 .12"
          />
          <circle
            r=".91"
            pathLength="1"
            fill="none"
            stroke="#7fe6ab"
            strokeWidth=".14"
            transform="rotate(-90)"
            strokeDasharray={`${frame.progress / c.hold} 1`}
          />
          <path d="M-.38 0 0 -.38 .38 0 0 .38Z" stroke="#7fe6ab" strokeWidth=".09" fill="none" />
        </g>
      )}
      {trail && (
        <polyline
          points={path}
          fill="none"
          stroke="#63e4f9"
          strokeWidth=".09"
          strokeLinejoin="round"
          strokeLinecap="round"
        />
      )}
      {frame.sentry
        ? marker(frame.sentry, false)
        : contact && (
            <g transform={`translate(${contact[0]} ${contact[1]})`}>
              <circle r=".43" fill="#ffad76" />
              <circle r=".66" stroke="#ffad76" strokeWidth=".05" fill="none" />
            </g>
          )}
      {marker(frame, true)}
      <path d="M.4 15v.35h2V15" stroke="#a7c1cb" strokeWidth=".055" fill="none" />
      <text x="1.4" y="14.78" fontSize=".48" textAnchor="middle" fill="#bbd0d8">
        2 m
      </text>
    </svg>
  );
}
