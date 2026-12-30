export type Level = "lower" | "upper" | "unknown";
export type Floor = Level | "all";
export type Profile = {
  map_id: string;
  version: number;
  build: number;
  xmin: number;
  ymin: number;
  xmax: number;
  ymax: number;
  cell: number;
  split_z: number;
};
export type Point = {
  us: number;
  x: number;
  y: number;
  z: number | null;
  yaw: number;
  life: number;
  round_no: number;
  alive: boolean;
};
export type Span = {
  us: number;
  column: number;
  row: number;
  level: Level;
  reason: string | null;
};
export type Track = { name: string; points: Point[]; spans: Span[] };
export type Fixture = {
  schema: 1;
  kind: "generated" | "training";
  deaths_us?: number[];
  profile: Profile;
  tracks: Track[];
  step_us: number;
};
export type XY = { x: number; y: number };
export type Camera = XY & { k: number };
export const initial: Camera = { x: 0, y: 0, k: 1 };
export function project(p: XY, g: Profile, c: Camera): XY {
  return { x: (p.x - g.xmin) * c.k + c.x, y: (g.ymax - p.y) * c.k + c.y };
}
export function invert(p: XY, g: Profile, c: Camera): XY {
  return { x: (p.x - c.x) / c.k + g.xmin, y: g.ymax - (p.y - c.y) / c.k };
}
export function bound(c: Camera, g: Profile) {
  return {
    ...c,
    x: Math.min(0, Math.max(c.x, (1 - c.k) * (g.xmax - g.xmin))),
    y: Math.min(0, Math.max(c.y, (1 - c.k) * (g.ymax - g.ymin))),
  };
}
export function zoom(c: Camera, p: XY, factor: number, g: Profile) {
  const k = Math.min(8, Math.max(1, c.k * factor));
  return bound({ x: p.x - ((p.x - c.x) * k) / c.k, y: p.y - ((p.y - c.y) * k) / c.k, k }, g);
}
export function visible(p: Point, g: Profile, level: Floor) {
  return (
    level === "all" || level === (p.z === null ? "unknown" : p.z < g.split_z ? "lower" : "upper")
  );
}
export function arrow(yaw: number) {
  const angle = (yaw * Math.PI) / 180;
  return { x: Math.cos(angle), y: -Math.sin(angle) };
}
export function summarize(track: Track, level: Floor, end: number, g: Profile) {
  const bins = new Map<string, { x: number; y: number; us: number }>();
  let dwell = 0,
    excluded = 0,
    filtered = 0,
    peak = 0,
    path = "";
  let connected = false;
  for (const [index, s] of track.spans.slice(0, end).entries()) {
    const a = track.points[index],
      b = track.points[index + 1];
    if (!a || !b) throw Error("Incomplete calibration track");
    if (s.reason) {
      excluded += s.us;
      connected = false;
      continue;
    }
    if (level !== "all" && s.level !== level) {
      filtered += s.us;
      connected = false;
      continue;
    }
    dwell += s.us;
    const key = `${s.column}/${s.row}`;
    const bin = bins.get(key) ?? {
      x: s.column * g.cell,
      y: g.ymax - g.ymin - (s.row + 1) * g.cell,
      us: 0,
    };
    bin.us += s.us;
    bins.set(key, bin);
    peak = Math.max(peak, bin.us);
    if (!visible(b, g, level)) {
      connected = false;
      continue;
    }
    const start = project(a, g, initial),
      stop = project(b, g, initial);
    if (!connected) path += `M${start.x} ${start.y}`;
    path += `L${stop.x} ${stop.y}`;
    connected = true;
  }
  return { dwell, excluded, filtered, peak, bins: [...bins.values()], path };
}
export const seconds = (us: number) => `${(us / 1e6).toFixed(1)} s`;
