import { useState } from "react";
import { Database, Files, FileSearch, ListChecks, Plus, RefreshCw, Split, X } from "lucide-react";
import { Practice } from "./Practice";
import { Pilot } from "./Pilot";
import { PageTitle } from "../components";
import { ask } from "../connection";
import { when } from "../model";
import type { Workspace } from "../operations/Jobs";
import { Picker } from "./Picker";
import { Sources } from "./Sources";
import { Confirm } from "./Preview";
import { Queue } from "./Queue";
import { Registry } from "./Registry";
import { allowed, type Preview, type Section, type Source } from "./model";
import { useLibrary, faultText } from "./useLibrary";

type Check = { key: string; source: string; revision: number };
type Result = { data: Preview; revision: number; expires: number };
export function Datasets(workspace: Workspace) {
  const { service, info } = workspace;
  const { rows, now, updated, stale, fault, refresh, hasMore, loadMore } = useLibrary(workspace);
  const [section, go] = useState<Section | "Pilot" | "Vision">(
    info.active_imports ? "Intake queue" : "Sources",
  );
  const [mode, show] = useState<"choose" | "review" | null>(null);
  const [selected, select] = useState<string | null>(null);
  const [active, focusBatch] = useState<string | null>(null);
  const [demo, focusDemo] = useState<string | null>(null);
  const [pending, checking] = useState<Check | null>(null);
  const [preview, setPreview] = useState<Result | null>(null);
  const [error, report] = useState("");
  const busy = service.disabled || stale;
  const source = rows?.sources.find((row) => row.id === preview?.data.source);
  const choosing = mode === "choose" || (mode === null && rows?.sources.length === 0);
  const missing =
    rows &&
    ((section === "Sources" &&
      !choosing &&
      selected &&
      !rows.sources.some((s) => s.id === selected)) ||
      (section === "Registry" && demo && !rows.demos.some((d) => d.id === demo)));
  const navigate = (tab: Section | "Pilot" | "Vision") => {
    go(tab);
    show("review");
    setPreview(null);
    report("");
  };
  const inspectSource = (id: string) => {
    select(id);
    navigate("Sources");
  };
  const inspectDemo = (id: string) => {
    focusDemo(id);
    navigate("Registry");
  };
  const openPicker = () => {
    navigate("Sources");
    show("choose");
  };
  const check = async (s: Source) => {
    if (busy || pending) return;
    report("");
    const key = crypto.randomUUID();
    checking({ key, source: s.id, revision: s.revision });
    try {
      const data = await service.mutate<Preview>(
        "/imports/preview",
        { source: s.id },
        s.revision,
        key,
        55000,
      );
      setPreview({ data, revision: s.revision, expires: Date.now() + data.ttl_seconds * 1000 });
    } catch (err) {
      report(faultText(err));
      refresh();
    } finally {
      checking(null);
    }
  };
  const cancel = async () => {
    if (!pending || !service.session) return;
    try {
      await ask("/imports/preview/cancel", {
        method: "POST",
        body: JSON.stringify({ source: pending.source }),
        headers: {
          "Content-Type": "application/json",
          "Idempotency-Key": pending.key,
          "X-Synapse-CSRF": service.session.csrf,
        },
      });
    } catch (err) {
      report(faultText(err));
    }
  };
  const buttons = [
    { label: "Sources", icon: Files, count: rows?.sources.length },
    {
      label: "Intake queue",
      icon: ListChecks,
      count: rows?.batches.reduce((n, b) => n + b.items.length, 0),
    },
    { label: "Registry", icon: Database, count: rows?.demos.length },
  ] as const;
  return (
    <div className="intake">
      <PageTitle
        title="Datasets"
        description="Review local sources, import demo files and inspect verified copies."
      >
        <button
          type="button"
          className="light"
          onClick={refresh}
          disabled={service.pending || service.state !== "connected"}
        >
          <RefreshCw />
          Refresh
        </button>
        {section !== "Vision" && section !== "Pilot" && !(section === "Sources" && choosing) && (
          <button className="primary" type="button" onClick={openPicker} disabled={busy}>
            <Plus />
            Add source
          </button>
        )}
      </PageTitle>
      <div className="intake-bar">
        <nav aria-label="Dataset views">
          {buttons.map(({ label, icon: Icon, count }) => (
            <button
              type="button"
              key={label}
              aria-pressed={section === label}
              onClick={() => navigate(label)}
              disabled={!!pending}
            >
              <Icon aria-hidden />
              {label}
              {count !== undefined && (
                <span aria-hidden>
                  {count}
                  {hasMore[label] ? "+" : ""}
                </span>
              )}
            </button>
          ))}
          <button
            type="button"
            aria-pressed={section === "Pilot"}
            onClick={() => navigate("Pilot")}
            disabled={!!pending}
          >
            <Split aria-hidden />
            Pilot
          </button>
          <button
            type="button"
            disabled={!!pending}
            aria-pressed={section === "Vision"}
            onClick={() => navigate("Vision")}
          >
            Vision
          </button>
        </nav>
        {updated > 0 && !stale && <small>Checked {when(new Date(updated).toISOString())}</small>}
      </div>
      {section !== "Vision" &&
        section !== "Pilot" &&
        Object.values(hasMore).some(Boolean) &&
        rows && (
          <div className="notice">
            Showing a limited history. Load more to search older records.
            <button type="button" onClick={loadMore}>
              Load more
            </button>
          </div>
        )}
      {error && (
        <div role="alert" className="notice">
          {error}
          <button type="button" onClick={() => report("")}>
            <X />
            Dismiss
          </button>
        </div>
      )}
      {info.system.issue && (
        <p className="notice">The worker requires recovery. Changes are disabled.</p>
      )}
      {stale ? (
        <p role="alert" className="notice">
          {fault || "Waiting for a current connection. Private details are hidden."}
        </p>
      ) : !rows ? (
        <p role="status">Checking private source records…</p>
      ) : pending ? (
        <section className="panel intake-blank">
          <FileSearch size={38} aria-hidden />
          <h2>Checking selected files</h2>
          <p role="status">Verifying headers, file sizes and checksums. Nothing is queued yet.</p>
          <button type="button" onClick={cancel}>
            Cancel preview
          </button>
        </section>
      ) : section === "Vision" ? (
        <Practice online={!busy && service.state === "connected"} />
      ) : missing ? (
        <p className="notice" role="status">
          {hasMore[section]
            ? "This record is outside the loaded history. Load more records above to find it."
            : "The selected record is unavailable. Refresh to check its current state."}
          <button
            type="button"
            onClick={() => (section === "Sources" ? select(null) : focusDemo(null))}
          >
            Show available records
          </button>
        </p>
      ) : section === "Pilot" ? (
        <Pilot refreshed={updated} stale={stale || service.state !== "connected"} />
      ) : section === "Sources" ? (
        preview ? (
          source && allowed(source, now) && source.revision === preview.revision ? (
            <Confirm
              key={preview.data.id}
              preview={preview.data}
              source={source}
              expires={preview.expires}
              now={now}
              service={service}
              close={() => setPreview(null)}
              accepted={(batch) => {
                focusBatch(batch);
                navigate("Intake queue");
                refresh();
              }}
            />
          ) : (
            <p role="alert" className="notice">
              Source permission changed. Discard this preview and review the source again.
              <button type="button" onClick={() => setPreview(null)}>
                Return to sources
              </button>
            </p>
          )
        ) : choosing ? (
          <Picker
            service={service}
            added={(id) => {
              inspectSource(id);
              refresh();
            }}
            close={() => show("review")}
          />
        ) : (
          <Sources
            sources={rows.sources}
            service={service}
            selected={selected}
            select={select}
            refresh={refresh}
            check={check}
            now={now}
            add={openPicker}
          />
        )
      ) : section === "Intake queue" ? (
        <Queue
          service={service}
          batches={rows.batches}
          active={active}
          refresh={refresh}
          open={inspectDemo}
          source={inspectSource}
          now={now}
        />
      ) : (
        <Registry demos={rows.demos} target={demo} select={focusDemo} source={inspectSource} />
      )}
    </div>
  );
}
