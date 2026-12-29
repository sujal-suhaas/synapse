import { renderToStaticMarkup as render } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { bytes } from "../model";
import { append, type Frame, type Hardware, type Space } from "./data";
import { difference, offset, pct, recent, separated, share, trace, unknown } from "./measure";
import { Details } from "./Metrics";
import { Plot, SampleTable } from "./Plot";
import { projection } from "./Storage";

function frame(id: number): Frame {
  return {
    sequence: id,
    recorded_at: new Date(Date.UTC(2000, 0, 1, 0, 0, id)).toISOString(),
    interval_s: 1,
    cpu_percent: 0,
    cpu_temperature_c: null,
    ram_available_bytes: 512,
    ram_total_bytes: 1024,
    plugged: true,
    gpu_percent: 20,
    gpu_temperature_c: 56,
    gpu_power_w: null,
    vram_total_bytes: 512,
    vram_free_bytes: 128,
    vram_used_bytes: 384,
    read_bytes_s: 0,
    write_bytes_s: 1,
    disk_free_bytes: 300e9,
    disk_total_bytes: 600e9,
    thermal_throttle: false,
    power_brake: false,
    missing: { cpu_temperature_c: "no_cpu_thermometer", gpu_power_w: "sensor_unavailable" },
  };
}
function readings(items: Frame[], reset = false): Hardware {
  return {
    items,
    reset,
    schema: 1,
    dispatch_hold: null,
    adapter: "gpu-0",
    observed_at: frame(5).recorded_at,
    capacity: 300,
    sequence: items.at(-1)?.sequence ?? 0,
    sample_seconds: 1,
    age_s: 0.4,
    stale: false,
    last_valid_at: {},
  };
}
describe("measured time", () => {
  it("keeps the most recent 300 frames without double counting", () => {
    const initial = readings(Array.from({ length: 300 }, (_, i) => frame(i + 1)));
    const next = append(initial, readings([frame(300), frame(301)]));
    expect(next.items).toHaveLength(300);
    expect(next.items[0]?.sequence).toBe(2);
    expect(next.items.at(-1)?.sequence).toBe(301);
    expect(append(next, { ...next, items: [] }).items).toBe(next.items);
    const reset = readings([frame(1)], true);
    expect(append(next, reset)).toBe(reset);
    expect(append(next, readings([frame(310)])).items).toHaveLength(1);
  });
  it("uses real sample times and excludes history across clock rollbacks", () => {
    const items = [frame(1), frame(3), frame(5)];
    expect(recent(items, 2)).toEqual(items.slice(1));
    expect(recent([...items, frame(0)], 300)).toEqual([frame(0)]);
    expect(recent([], 60)).toEqual([]);
    expect(
      offset(frame(3), Date.parse(frame(1).recorded_at), Date.parse(frame(5).recorded_at)),
    ).toBe(0.5);
  });
  it("keeps measured zeros and breaks paths at gaps and missing readings", () => {
    const items = [frame(1), frame(2), { ...frame(3), gpu_percent: null }, frame(4), frame(6)];
    expect(trace(items, "cpu_percent").map((g) => g.length)).toEqual([4, 1]);
    expect(trace(items, "gpu_percent").map((g) => g.length)).toEqual([2, 1, 1]);
    expect(separated(frame(1), { ...frame(20), sequence: 2 })).toBe(true);
    expect(separated(frame(1), { ...frame(6), sequence: 2, interval_s: 5 })).toBe(false);
    expect(pct(null)).toBe("Unavailable");
    expect(pct(0)).toBe("0%");
  });
  it("gives every selected point a text alternative and explains missing sensors", () => {
    const items = [frame(1), frame(2)],
      data = readings(items),
      selected = frame(2);
    const output = render(<Details data={data} frame={selected} />);
    expect(output).toContain("CPU temperature sensor");
    expect(output).toContain("No valid reading since launch");
    expect(output).not.toContain("0 W");
    const history = { ...data, last_valid_at: { gpu_power_w: frame(1).recorded_at } };
    expect(unknown(history, selected, "gpu_power_w")).toContain("Last valid reading");
    const table = render(<SampleTable items={items} selected={selected} choose={() => {}} />);
    expect(table.match(/<tr/g)).toHaveLength(3);
  });
  it("never plots data when there is no pair of timestamps or valid series", () => {
    const empty = { ...frame(1), cpu_percent: null, gpu_percent: null };
    for (const items of [
      [],
      [frame(1)],
      [empty, { ...empty, sequence: 2, recorded_at: frame(2).recorded_at }],
    ]) {
      const output = render(
        <Plot items={items} selected={empty} choose={() => {}} hover={() => {}} fixed={false} />,
      );
      expect(output).not.toContain("<svg");
      expect(output).toContain("status");
    }
  });
});

const inventory: Space = {
  schema: 1,
  observed_at: frame(4).recorded_at,
  volume: "project",
  total_bytes: 600e9,
  free_bytes: 300e9,
  held_bytes: 1024,
  projected_free_bytes: 300e9 - 1024,
  reserve_bytes: 75e9,
  floor_bytes: 50e9,
  envelope_bytes: 300e9,
  measured_at: frame(1).recorded_at,
  scanning: false,
  stale: false,
  categories: [
    { category: "temporary", used_bytes: 0, held_bytes: 0, limit_bytes: 10e9, issue: null },
  ],
};
describe("read-only projection", () => {
  it("never treats unknown counters as empty storage", () => {
    expect(difference(null, 200)).toBeNull();
    expect(difference(5, 7)).toBeNull();
    expect(share(null, 100)).toBeNull();
    expect(share(0, 0)).toBeNull();
    expect(share(0, 100)).toBe(0);
    expect(bytes(-2_500_000_000)).toBe("-2.5 GB");
    for (const update of [{ stale: true }, { projected_free_bytes: null }, { categories: [] }])
      expect(projection({ ...inventory, ...update })).toBeNull();
  });
  it("charges outstanding and proposed holds separately and protects the reserve", () => {
    expect(projection(inventory)).toEqual({
      after: 300e9 - 1024 - 2 * 1024 ** 2,
      space: true,
      quota: true,
      busy: false,
    });
    expect(projection({ ...inventory, projected_free_bytes: 75e9 })?.space).toBe(false);
    const full = {
      ...inventory,
      categories: [
        {
          category: "temporary",
          held_bytes: 123,
          used_bytes: 300,
          limit_bytes: 500,
          issue: null,
        },
      ],
    };
    expect(projection(full)).toMatchObject({ busy: true, quota: false });
  });
});
