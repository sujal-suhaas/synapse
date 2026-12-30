import { useMemo, useState } from "react";
import { ChartLine, ChevronLast, ListTree, Table2 } from "lucide-react";
import { Dialog, Go, PageTitle } from "../components";
import { when, type Snapshot } from "../model";
import type { Feed, Frame, Hardware } from "./data";
import { FeedStatus } from "./FeedStatus";
import { Activity, Current, type Workspace } from "./Jobs";
import { Details, Summary } from "./Metrics";
import { Plot, SampleTable } from "./Plot";
import { pct, recent, unknown } from "./measure";
import { Start } from "./Controls";

export type WithReadings = Workspace & { readings: Feed<Hardware> };

export function Alerts({ info, readings }: Pick<WithReadings, "info" | "readings">) {
  const data = readings.data;
  const frame = data?.items.at(-1);
  if (!data || !frame) return null;
  const warnings: string[] = [];
  const prefs = info.settings;
  if (data.dispatch_hold === "monitor_unavailable")
    warnings.push("The monitor could not verify available RAM. Wait for a fresh reading.");
  if (data.dispatch_hold === "thermal_throttle")
    warnings.push("The GPU has reported thermal slowdown. Wait for it to cool.");
  if (data.dispatch_hold === "power_brake")
    warnings.push("The GPU has reported a power limit. Check the power source.");
  if (data.dispatch_hold === "system_memory")
    warnings.push("Available RAM is below the headroom limit. Wait for memory to recover.");
  if (data.dispatch_hold)
    warnings.push("New jobs wait. A running check pauses at a saved block.");
  if (frame.gpu_temperature_c !== null && frame.gpu_temperature_c >= prefs.temperature_alert_c)
    warnings.push(
      `The GPU reached the ${prefs.temperature_alert_c} °C alert threshold. Reduce load and check airflow.`,
    );
  const low =
    frame.disk_free_bytes !== null && frame.disk_free_bytes < prefs.free_space_alert_gb * 1e9;
  if (low)
    warnings.push(
      `Free space fell below ${prefs.free_space_alert_gb} GB. Check outstanding reservations.`,
    );
  return warnings.length ? (
    <div role="alert" className="notice">
      {readings.fault || data.stale ? "Last reported warning. " : ""}
      {warnings.join(" ")}
      <Go href="/hardware">Hardware</Go>
      {low && <Go href="/storage">Storage</Go>}
      {info.active > 0 && <Go href="/jobs">Review jobs</Go>}
      {info.active_imports > 0 && <Go href="/datasets">Review imports</Go>}
    </div>
  ) : null;
}

function Chart({
  data,
  info,
  expanded,
  stale,
}: {
  data: Hardware;
  info: Snapshot;
  expanded: boolean;
  stale: boolean;
}) {
  const [duration, setDuration] = useState(180);
  const [pinned, pin] = useState<number | null>(null);
  const [hovered, hover] = useState<number | null>(null);
  const [table, setTable] = useState(false);
  const [drawer, openDrawer] = useState(false);
  const [width, setWidth] = useState(360);
  const items = useMemo(() => recent(data.items, duration), [data.items, duration]);
  const end = items.at(-1);
  const fixed = items.find((item) => item.sequence === pinned);
  const selected = fixed ?? items.find((item) => item.sequence === hovered) ?? end;
  if (!selected || !end)
    return (
      <p className="panel pad" role="status">
        Waiting for the first hardware reading…
      </p>
    );
  const choose = (item: Frame) => {
    hover(null);
    pin(item.sequence === end.sequence ? null : item.sequence);
  };
  const latest = selected === end;
  const live = () => choose(end);
  const details = <Details data={data} frame={selected} />;
  return (
    <>
      <div
        className={expanded ? "monitor-grid expanded" : "monitor-grid"}
        style={{ gridTemplateColumns: expanded ? `minmax(0,1fr) ${width}px` : undefined }}
      >
        <div className="chart-stack">
          <section className="panel resources">
            <div className="between res-head">
              <div className="row">
                <h2>System activity</h2>
                <span className={`fresh ${stale ? "stale" : ""}`}>
                  {stale ? "Stale" : latest ? "Live" : "Inspecting"}
                </span>
              </div>
              <div className="chart-tools">
                <fieldset className="period" aria-label="History length">
                  {[60, 180, 300].map((n) => (
                    <button
                      type="button"
                      key={n}
                      aria-pressed={duration === n}
                      onClick={() => {
                        setDuration(n);
                        live();
                      }}
                    >
                      {n / 60} min
                    </button>
                  ))}
                </fieldset>
                <button
                  type="button"
                  className="tool"
                  onClick={() => {
                    setTable(!table);
                    hover(null);
                  }}
                >
                  {table ? <ChartLine /> : <Table2 />}
                  {table ? "Chart" : "Table"}
                </button>
                {expanded && (
                  <button
                    type="button"
                    className="tool details-toggle"
                    onClick={() => openDrawer(true)}
                  >
                    <ListTree />
                    Details
                  </button>
                )}
              </div>
            </div>
            <div className="resource-body">
              <div className="graph">
                <div className="legend">
                  <span>
                    <i className="trace cpu-line" />
                    CPU <strong>{pct(selected.cpu_percent)}</strong>
                  </span>
                  <span>
                    <i className="trace gpu-line" />
                    GPU <strong>{pct(selected.gpu_percent)}</strong>
                  </span>
                  <time title={selected.recorded_at} dateTime={selected.recorded_at}>
                    {when(selected.recorded_at)}
                  </time>
                </div>
                {table ? (
                  <SampleTable items={items} selected={selected} choose={choose} />
                ) : (
                  <Plot
                    items={items}
                    selected={selected}
                    choose={choose}
                    hover={hover}
                    fixed={!!fixed}
                  />
                )}
                {selected.cpu_percent === null && (
                  <p className="hint">CPU · {unknown(data, selected, "cpu_percent")}</p>
                )}
                {selected.gpu_percent === null && (
                  <p className="hint">GPU · {unknown(data, selected, "gpu_percent")}</p>
                )}
                <div className="source">
                  <small>
                    {items.length} {items.length === 1 ? "sample" : "samples"} ·{" "}
                    {items.some((item) => item.interval_s !== data.sample_seconds)
                      ? "Mixed intervals"
                      : `${data.sample_seconds} s interval`}{" "}
                    · Local time · psutil{data.adapter ? " / NVML" : ""}
                  </small>
                  {fixed ? (
                    <button type="button" className="light" onClick={live}>
                      <ChevronLast />
                      Latest
                    </button>
                  ) : !expanded ? (
                    <Go href="/hardware">Hardware</Go>
                  ) : (
                    <small>Newest {when(end.recorded_at)}</small>
                  )}
                </div>
              </div>
              {!expanded && <Summary data={data} frame={selected} />}
            </div>
          </section>
          {expanded && info.settings.educational && (
            <section className="panel pad explainer">
              <h2>Read the timeline</h2>
              <p>
                CPU is the share of available host CPU time in use between samples. GPU is the
                share of the driver’s sampling window when an engine was busy. Other applications
                also contribute to both readings.
              </p>
              <p>
                Use left and right arrows to compare readings. Home selects the oldest visible
                point. End or Escape returns to live data. A gap means readings were unavailable
                or arrived late.
              </p>
              <p>
                Check available memory and temperatures at the same time before attributing a
                slowdown to a job. One high reading alone cannot identify the cause.
              </p>
              <Go href="/jobs">Check the worker</Go>
            </section>
          )}
        </div>
        {expanded && (
          <aside className="panel pad inspector" aria-label="Selected sample">
            {details}
            <label className="width-control">
              Detail width · {width} px
              <input
                type="range"
                min={300}
                max={480}
                step={20}
                value={width}
                onChange={(e) => setWidth(e.target.valueAsNumber)}
              />
            </label>
          </aside>
        )}
      </div>
      {drawer && (
        <Dialog drawer title="Selected reading" close={() => openDrawer(false)}>
          {details}
        </Dialog>
      )}
    </>
  );
}

function Resources({
  feed,
  info,
  expanded = false,
}: {
  feed: Feed<Hardware>;
  info: Snapshot;
  expanded?: boolean;
}) {
  const stale = !!feed.data?.stale && !!feed.data?.items.length;
  return (
    <>
      <FeedStatus feed={feed} title="Hardware history" stale={stale} />
      {feed.data && (
        <Chart data={feed.data} expanded={expanded} info={info} stale={!!feed.fault || stale} />
      )}
    </>
  );
}

export function Overview({ info, service, readings }: WithReadings) {
  return (
    <>
      <PageTitle
        title="Overview"
        description={`Phase 3 · ${info.registered_demos} registered ${info.registered_demos === 1 ? "demo" : "demos"} · Snapshot at ${when(info.system.observed_at)}`}
      >
        <Go href="/datasets">{info.active_imports ? "Review imports" : "Import demos"}</Go>
        <Start service={service} />
      </PageTitle>
      <Resources feed={readings} info={info} />
      <div className="overview-grid">
        <Current info={info} service={service} />
        <Activity info={info} />
      </div>
    </>
  );
}
export function HardwareView({ info, readings }: WithReadings) {
  return (
    <>
      <PageTitle
        title="Hardware"
        description="Host and device readings share a local timeline. Select a point to inspect its counters."
      >
        <Go href="/settings">Alert settings</Go>
      </PageTitle>
      <Resources feed={readings} info={info} expanded />
    </>
  );
}
