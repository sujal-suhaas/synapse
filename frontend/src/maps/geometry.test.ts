import { expect, it } from "vitest";
import {
  arrow,
  initial,
  invert,
  project,
  zoom,
  summarize,
  visible,
  type Point,
  type Track,
} from "./geometry";
const grid = {
  map_id: "grid",
  version: 1,
  build: 1,
  xmin: -100,
  ymin: -100,
  xmax: 100,
  ymax: 100,
  split_z: 1,
  cell: 10,
};
it("keeps the selected world location fixed when zooming", () => {
  const p = { x: 75, y: 50 };
  const view = zoom(initial, p, 3, grid);
  expect(project(invert(p, grid, initial), grid, view)).toEqual(p);
  expect(zoom(view, p, 1 / 3, grid)).toEqual(initial);
  expect(zoom(view, p, 10, grid).k).toBe(8);
  expect(project({ x: -100, y: 100 }, grid, initial)).toEqual({ x: 0, y: 0 });
});
it("uses positive Y up and the four cardinal headings", () => {
  for (const [i, [x, y]] of (
    [
      [1, 0],
      [0, -1],
      [-1, 0],
      [0, 1],
    ] as const
  ).entries()) {
    const v = arrow(90 * i);
    expect(v.x).toBeCloseTo(x);
    expect(v.y).toBeCloseTo(y);
  }
});
const a: Point = { us: 0, x: 0, y: 0, z: 0, yaw: 0, life: 1, alive: true, round_no: 1 };
const track: Track = {
  name: "A",
  points: [
    a,
    { ...a, x: 1, us: 50 },
    { ...a, x: 2, z: null, us: 80 },
    { ...a, x: 3, z: null, us: 90 },
  ],
  spans: [
    { column: 10, row: 10, level: "lower", us: 50, reason: null },
    { column: 10, row: 10, level: "lower", us: 30, reason: "life" },
    { column: 10, row: 10, level: "unknown", us: 10, reason: null },
  ],
};
it("breaks at a new life and conserves player time", () => {
  const total = summarize(track, "all", 3, grid);
  expect(total.path.match(/M/g)).toHaveLength(2);
  expect(total.dwell).toBe(60);
  expect(total.bins[0]?.us).toBe(60);
  expect(total.excluded).toBe(30);
  expect(summarize(track, "unknown", 3, grid).filtered).toBe(50);
  expect(summarize(track, "upper", 3, grid).bins).toEqual([]);
  expect(summarize(track, "all", 0, grid).dwell).toBe(0);
  expect(visible({ ...a, z: null }, grid, "upper")).toBe(false);
});

it("aligns the Mirage origin and a second site under pan and zoom", async () => {
  const { radarBox } = await import("./Radar");
  const g = { ...grid, xmin: -3000, xmax: 2000, ymin: -2400, ymax: 1200 };
  const box = radarBox(g);
  for (const [x, y, u, v] of [
    [0, 0, 646, 342.6],
    [-2050, 258, 236, 291],
  ] as const) {
    const c = { x: -30, y: -70, k: 2 };
    const p = project({ x, y }, g, c);
    expect((p.x - c.x) / c.k).toBeCloseTo(box.x + u * 5);
    expect((p.y - c.y) / c.k).toBeCloseTo(box.y + v * 5);
  }
});
