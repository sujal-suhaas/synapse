import { useEffect, useRef, useState } from "react";
import { ask, message } from "../connection";
import { delay } from "../model";

export type Meters = {
  cpu_percent: number;
  cpu_temperature_c: number;
  gpu_percent: number;
  gpu_temperature_c: number;
  gpu_power_w: number;
  ram_total_bytes: number;
  ram_available_bytes: number;
  vram_total_bytes: number;
  vram_free_bytes: number;
  vram_used_bytes: number;
  disk_free_bytes: number;
  disk_total_bytes: number;
  read_bytes_s: number;
  write_bytes_s: number;
  plugged: boolean;
  thermal_throttle: boolean;
  power_brake: boolean;
};
export type Counter = keyof Meters;
export type Frame = { [K in Counter]: Meters[K] | null } & {
  sequence: number;
  recorded_at: string;
  interval_s: number;
  missing: Partial<Record<Counter, string>>;
};
export type Hardware = {
  schema: 1;
  dispatch_hold:
    | "monitor_starting"
    | "monitor_unavailable"
    | "thermal_throttle"
    | "power_brake"
    | "system_memory"
    | null;
  sequence: number;
  adapter: string | null;
  observed_at: string;
  sample_seconds: number;
  capacity: number;
  age_s: number | null;
  stale: boolean;
  reset: boolean;
  last_valid_at: Partial<Record<Counter, string>>;
  items: Frame[];
};
export type Category = {
  category: string;
  limit_bytes: number;
  used_bytes: number | null;
  held_bytes: number | null;
  issue: "scan_limit" | "unavailable" | "pending" | null;
};
export type Space = {
  schema: 1;
  observed_at: string;
  volume: "project";
  total_bytes: number | null;
  free_bytes: number | null;
  held_bytes: number | null;
  projected_free_bytes: number | null;
  reserve_bytes: number;
  floor_bytes: number;
  envelope_bytes: number;
  measured_at: string | null;
  scanning: boolean;
  stale: boolean;
  categories: Category[];
};
export type Task = {
  id: string;
  title: string;
  status:
    | "NOT_STARTED"
    | "READY"
    | "IN_PROGRESS"
    | "PAUSED"
    | "BLOCKED"
    | "COMPLETED"
    | "DEFERRED"
    | "TESTING";
};
export type Tracker = {
  schema: 1;
  observed_at: string;
  revisions: string[];
  last_verified: string;
  source: "matched" | "local_edits" | "unavailable";
  tasks: Task[];
  issues: ("K01" | "K05" | "K07" | "K14")[];
  ledger_complete: boolean;
};
export type Feed<T> = { data: T | null; fault: string; refresh: () => void };
type Load<T> = (prev: T | null) => Promise<[T, number]>;

function useFeed<T>(online: boolean, load: Load<T>): Feed<T> {
  const [data, setData] = useState<T | null>(null);
  const [fault, setFault] = useState("");
  const [retry, setRetry] = useState(0);
  const last = useRef<T | null>(null);
  useEffect(() => {
    if (!online) return;
    let live = true;
    let timer: number | undefined;
    let failures = 0;
    // Request a complete window on manual retry. Keep the visible fault until a read succeeds.
    if (retry > 0) last.current = null;
    const tick = async () => {
      try {
        const [next, wait] = await load(last.current);
        if (!live) return;
        last.current = next;
        setData(next);
        setFault("");
        failures = 0;
        timer = window.setTimeout(tick, wait);
      } catch (e) {
        if (!live) return;
        setFault(message(e));
        timer = window.setTimeout(tick, delay(failures++));
      }
    };
    void tick();
    return () => {
      live = false;
      window.clearTimeout(timer);
    };
  }, [online, load, retry]);
  return {
    data,
    fault: online ? fault : "Waiting for the local service.",
    refresh: () => setRetry((n) => n + 1),
  };
}

export function append(previous: Hardware | null, page: Hardware): Hardware {
  if (!previous || page.reset) return page;
  const frames = page.items.filter((item) => item.sequence > previous.sequence);
  if (
    (frames[0] && frames[0].sequence !== previous.sequence + 1) ||
    page.sequence < previous.sequence
  )
    return page;
  return {
    ...page,
    items: frames.length ? [...previous.items, ...frames].slice(-page.capacity) : previous.items,
  };
}
const hardware: Load<Hardware> = async (previous) => {
  const page = await ask<Hardware>(`/hardware?after=${previous?.sequence ?? 0}`);
  return [
    append(previous, page),
    page.sequence === 0 ? 500 : Math.min(page.sample_seconds * 1000, 2000),
  ];
};
const storage: Load<Space> = async () => {
  const page = await ask<Space>("/storage");
  return [page, page.scanning ? 900 : 4000];
};
const project: Load<Tracker> = async () => [await ask<Tracker>("/project"), 30000];
export const useHardware = (online: boolean) => useFeed(online, hardware);
export const useStorage = (online: boolean) => useFeed(online, storage);
export const useProject = (online: boolean) => useFeed(online, project);
