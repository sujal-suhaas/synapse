import { Cpu, HardDrive, MemoryStick, Thermometer } from "lucide-react";
import { bytes, when } from "../model";
import type { Counter, Frame, Hardware } from "./data";
import { amount, difference, number, pct, rate, share, unknown } from "./measure";

export type Sample = { data: Hardware; frame: Frame };
export function Meter({ value, label }: { value: number | null; label: string }) {
  return value !== null ? (
    <meter aria-label={label} min={0} max={100} value={Math.min(100, value)}>
      {pct(value)}
    </meter>
  ) : null;
}

export function Summary({ data, frame }: Sample) {
  const ram = difference(frame.ram_total_bytes, frame.ram_available_bytes);
  const volume = difference(frame.disk_total_bytes, frame.disk_free_bytes);
  const rows = [
    {
      name: "System RAM",
      key: "ram_available_bytes",
      icon: MemoryStick,
      used: ram,
      total: frame.ram_total_bytes,
      base: 1024,
    },
    {
      name: "GPU memory",
      key: "vram_used_bytes",
      icon: Cpu,
      used: frame.vram_used_bytes,
      total: frame.vram_total_bytes,
      base: 1024,
    },
    {
      name: "Project volume",
      key: "disk_free_bytes",
      icon: HardDrive,
      used: volume,
      total: frame.disk_total_bytes,
      base: 1000,
    },
  ] as const;
  return (
    <div className="summary">
      {rows.map(({ name, key, icon: Icon, used, total, base }) => (
        <div key={key} className="stat-row">
          <div>
            <span>
              <Icon size={17} aria-hidden />
              {name}
            </span>
            <strong>
              {key === "disk_free_bytes" && frame.disk_free_bytes !== null
                ? `${bytes(frame.disk_free_bytes)} free`
                : pct(share(used, total))}
            </strong>
          </div>
          {used === null || total === null ? (
            <small>{unknown(data, frame, key)}</small>
          ) : (
            <>
              <Meter label={`${name} used`} value={share(used, total)} />
              <small>
                {bytes(used, base)} used of {bytes(total, base)}
              </small>
            </>
          )}
        </div>
      ))}
      <div className="stat-row">
        <div>
          <span>
            <Thermometer size={17} aria-hidden />
            GPU temperature
          </span>
          <strong>{amount(frame.gpu_temperature_c, "°C")}</strong>
        </div>
        {frame.gpu_temperature_c === null ? (
          <small>{unknown(data, frame, "gpu_temperature_c")}</small>
        ) : null}
      </div>
    </div>
  );
}

const names: Record<Counter, string> = {
  cpu_percent: "Host CPU load",
  cpu_temperature_c: "CPU temperature",
  gpu_percent: "GPU engine load",
  gpu_temperature_c: "GPU temperature",
  gpu_power_w: "GPU power",
  ram_total_bytes: "Usable RAM",
  ram_available_bytes: "Available RAM",
  vram_total_bytes: "Dedicated memory",
  vram_used_bytes: "Device-wide use",
  vram_free_bytes: "Device-wide free",
  disk_total_bytes: "Volume size",
  disk_free_bytes: "Volume free",
  read_bytes_s: "All disks read",
  write_bytes_s: "All disks written",
  plugged: "Power source",
  thermal_throttle: "Thermal slowdown",
  power_brake: "Power brake",
};
const groups: { label: string; source: string; keys: Counter[] }[] = [
  {
    label: "Host",
    source: "psutil",
    keys: [
      "cpu_percent",
      "cpu_temperature_c",
      "ram_total_bytes",
      "ram_available_bytes",
      "plugged",
    ],
  },
  {
    label: "Graphics",
    source: "NVML",
    keys: [
      "gpu_percent",
      "gpu_temperature_c",
      "gpu_power_w",
      "vram_total_bytes",
      "vram_used_bytes",
      "vram_free_bytes",
      "thermal_throttle",
      "power_brake",
    ],
  },
  {
    label: "Storage",
    source: "OS and psutil",
    keys: ["disk_total_bytes", "disk_free_bytes", "read_bytes_s", "write_bytes_s"],
  },
];
function show(key: Counter, value: number | boolean | null) {
  if (value === null) return "Unavailable";
  if (typeof value === "boolean")
    return key === "plugged"
      ? value
        ? "External power"
        : "Battery"
      : value
        ? "Active"
        : "Inactive";
  if (key.endsWith("percent")) return pct(value);
  if (key.endsWith("_c")) return amount(value, "°C");
  if (key.endsWith("_w")) return amount(value, "W", 3);
  if (key.endsWith("_bytes_s")) return rate(value);
  if (key.endsWith("_bytes")) return bytes(value, key.startsWith("disk") ? 1000 : 1024);
  return number(value);
}

export function Details({ data, frame }: Sample) {
  return (
    <div className="sensor-list">
      <div className="between">
        <h2>Sensor details</h2>
        <time dateTime={frame.recorded_at}>{when(frame.recorded_at)}</time>
      </div>
      {groups.map(({ label, source, keys }) => (
        <section key={label}>
          <div className="between">
            <h3>{label}</h3>
            <small>
              {source}
              {label === "Graphics" && data.adapter ? ` · ${data.adapter}` : ""}
            </small>
          </div>
          <dl>
            {keys.map((key) => (
              <div key={key}>
                <dt>{names[key]}</dt>
                <dd>{show(key, frame[key])}</dd>
                {frame[key] === null && <dd className="why">{unknown(data, frame, key)}</dd>}
              </div>
            ))}
          </dl>
        </section>
      ))}
      <section>
        <h3>Workload measurements</h3>
        <p className="hint">
          No tensor worker is attached. Allocated and reserved tensor memory, training throughput
          and inference latency are unavailable.
        </p>
      </section>
    </div>
  );
}
