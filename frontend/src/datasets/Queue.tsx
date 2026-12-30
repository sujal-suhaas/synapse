import { useState } from "react";
import {
  ArrowUpRight,
  CheckCircle2,
  Copy,
  ListChecks,
  RotateCcw,
  ShieldAlert,
  Square,
} from "lucide-react";
import { bytes, sentence } from "../model";
import type { ConsoleState } from "../connection";
import { clock, short } from "../operations/Jobs";
import {
  busy,
  mapName,
  progress,
  reason,
  stateLabel,
  type Item,
  type Batch,
  type Receipt,
} from "./model";
import { faultText } from "./useLibrary";

export function Queue({
  batches,
  active,
  service,
  refresh,
  open,
  source,
  now,
}: {
  batches: Batch[];
  active: string | null;
  service: ConsoleState;
  refresh: () => void;
  open: (id: string) => void;
  source: (id: string) => void;
  now: number;
}) {
  const [error, report] = useState("");
  const [filter, setFilter] = useState("");
  const [query, search] = useState("");
  const control = async (item: Item, action: string) => {
    report("");
    try {
      await service.mutate<Receipt>(
        `/imports/items/${item.id}/commands`,
        { action },
        item.revision,
      );
      refresh();
    } catch (err) {
      report(faultText(err));
      refresh();
    }
  };
  const rows = batches.flatMap((b) => b.items.map((item) => ({ batch: b, item })));
  const term = query.trim().toLowerCase();
  const visible = rows.filter(
    ({ batch, item }) =>
      (!term ||
        [batch.id, batch.source, item.id, item.map_name, item.reason, item.demo].some((s) =>
          s?.toLowerCase().includes(term),
        )) &&
      (!filter || (filter === "active" ? busy(item) : item.state === filter)),
  );
  if (!rows.length)
    return (
      <section className="panel intake-blank">
        <ListChecks size={34} aria-hidden />
        <h2>No imports yet</h2>
        <p>Confirm a source preview to see per-file progress and results.</p>
      </section>
    );
  return (
    <section className="panel">
      <div className="pick-head between">
        <h2>Import history</h2>
        <div className="actions">
          <input
            type="search"
            aria-label="Search imports"
            placeholder="Find map, ID or issue"
            value={query}
            onChange={(e) => search(e.target.value)}
          />
          <select
            aria-label="Filter imports"
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
          >
            <option value="">All states</option>
            <option value="active">In progress</option>
            {[...new Set(rows.map((x) => x.item.state))].map((s) => (
              <option value={s} key={s}>
                {stateLabel(s)}
              </option>
            ))}
          </select>
        </div>
      </div>
      {error && (
        <p className="error queue-message" role="alert">
          {error}
        </p>
      )}
      {active && batches.some((b) => b.id === active) && (
        <p className="queue-message" role="status">
          Batch {short(active)} accepted. Confirmed work continues if you close the tab.
        </p>
      )}
      {!visible.length && <p className="queue-message">No matching imports.</p>}
      {batches.map((b) => {
        const matches = visible.filter((x) => x.batch.id === b.id);
        if (!matches.length) return null;
        return (
          <section className="batch" key={b.id}>
            <div className="batch-heading between">
              <h3>
                Batch {short(b.id)} <small>· {clock(b.created)}</small>
              </h3>
              <button type="button" className="light" onClick={() => source(b.source)}>
                Source {short(b.source)} <ArrowUpRight />
              </button>
            </div>
            {!b.allowed && (
              <p className="warning">Intake permission is unavailable. Details are restricted.</p>
            )}
            {matches.map(({ item }) => {
              const complete = item.state === "imported" || item.state === "duplicate";
              const Icon =
                item.state === "duplicate"
                  ? Copy
                  : complete
                    ? CheckCircle2
                    : busy(item)
                      ? ListChecks
                      : ShieldAlert;
              const stale =
                (item.state === "copying" || item.state === "cancelling") &&
                now - Date.parse(item.updated) > 15000;
              return (
                <article key={item.id} className="import-line" data-step={item.state}>
                  <div>
                    <strong>
                      #{item.ordinal} · {b.allowed ? mapName(item.map_name) : "Restricted"}
                    </strong>
                    <small>
                      {bytes(item.bytes)} ·{" "}
                      {item.generation ? `Attempt ${item.generation}` : "No attempt"}
                    </small>
                  </div>
                  <div className="step">
                    <strong>
                      <Icon size={16} aria-hidden /> {stateLabel(item.state)}
                    </strong>
                    {item.reason && item.reason !== "cancelled" && (
                      <small>{reason(item.reason)}</small>
                    )}
                    {stale && (
                      <small className="warning">Stale since {clock(item.updated)}</small>
                    )}
                  </div>
                  <div>
                    {item.state !== "quarantined" && (
                      <>
                        <progress
                          value={item.progress}
                          max={item.bytes || 1}
                          aria-label={`Entry ${item.ordinal} bytes copied`}
                        />
                        <small>
                          {bytes(item.progress)} of {bytes(item.bytes)} · {progress(item) ?? "–"}%
                        </small>
                      </>
                    )}
                  </div>
                  <div className="actions end">
                    {item.demo && (
                      <button type="button" onClick={() => open(item.demo as string)}>
                        Inspect <ArrowUpRight />
                      </button>
                    )}
                    {item.actions.map((action) => (
                      <button
                        type="button"
                        key={action}
                        disabled={service.disabled}
                        onClick={() => control(item, action)}
                      >
                        {action === "retry" ? <RotateCcw /> : <Square />}
                        {sentence(action)}
                      </button>
                    ))}
                  </div>
                </article>
              );
            })}
          </section>
        );
      })}
    </section>
  );
}
