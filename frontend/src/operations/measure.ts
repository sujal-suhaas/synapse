import { bytes } from "../model";
import type { Counter, Frame, Hardware } from "./data";

const reasons: Record<string, string> = {
  selection_missing: "No reviewed GPU selection. Check local setup.",
  cpu_selected: "The CPU profile is selected.",
  device_mismatch: "The reviewed adapter no longer matches a unique GPU. Check the inventory.",
  driver_unavailable: "The local GPU driver did not supply readings.",
  first_sample: "Waiting for the next sample.",
  counter_reset: "The device counter reset. Waiting for a new interval.",
  no_cpu_thermometer: "The host provider has no verified CPU temperature sensor.",
  sensor_unavailable: "The provider did not report this counter.",
};

export function unknown(data: Hardware, frame: Frame, key: Counter) {
  const last = data.last_valid_at[key];
  return `${reasons[frame.missing[key] ?? "sensor_unavailable"] ?? reasons.sensor_unavailable} ${last ? `Last valid reading ${new Date(last).toLocaleString("en-GB")}.` : "No valid reading since launch."}`;
}
export function number(value: number | null, digits = 1) {
  return value === null
    ? "Unavailable"
    : Number(value.toFixed(digits)).toLocaleString("en-US", { maximumFractionDigits: digits });
}
export const pct = (n: number | null) => (n === null ? "Unavailable" : `${number(n)}%`);
export function amount(n: number | null, unit: string, digits = 1) {
  return n === null ? "Unavailable" : `${number(n, digits)} ${unit}`;
}
export const rate = (n: number | null) => (n === null ? "Unavailable" : `${bytes(n)}/s`);
export function difference(total: number | null, free: number | null) {
  if (total === null || free === null || total <= 0 || total < free) return null;
  return total - free;
}
export function share(used: number | null, total: number | null) {
  if (used === null || total === null || total <= 0 || used < 0) return null;
  return (used / total) * 100;
}
export function recent(frames: Frame[], seconds: number): Frame[] {
  const end = frames.at(-1);
  if (!end) return [];
  const cut = Date.parse(end.recorded_at) - seconds * 1000;
  let first = frames.length - 1;
  for (let i = frames.length - 2; i >= 0; i--) {
    const current = frames[i],
      next = frames[i + 1];
    if (
      !current ||
      !next ||
      Date.parse(current.recorded_at) < cut ||
      Date.parse(current.recorded_at) >= Date.parse(next.recorded_at)
    )
      break;
    first = i;
  }
  return frames.slice(first);
}
export function separated(a: Frame, b: Frame) {
  return (
    b.sequence !== a.sequence + 1 ||
    Date.parse(b.recorded_at) - Date.parse(a.recorded_at) >
      1800 * Math.max(a.interval_s, b.interval_s)
  );
}
export type Series = "cpu_percent" | "gpu_percent";
export function trace(items: Frame[], key: Series) {
  const groups: { index: number; value: number }[][] = [];
  let prev: Frame | undefined;
  for (const [index, item] of items.entries()) {
    const value = item[key];
    if (value === null) {
      prev = undefined;
      continue;
    }
    if (!prev || separated(prev, item)) groups.push([]);
    groups.at(-1)?.push({ index, value });
    prev = item;
  }
  return groups;
}
export function offset(item: Frame, start: number, end: number) {
  if (end <= start) return 0;
  return (Date.parse(item.recorded_at) - start) / (end - start);
}
