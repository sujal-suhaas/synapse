import { useEffect, useRef, useState } from "react";
import {
  File,
  Folder,
  FolderOpen,
  Inbox,
  RefreshCw,
  ArrowRight,
  ShieldCheck,
  HardDrive,
  AlertCircle,
} from "lucide-react";
import { ask, type ConsoleState } from "../connection";
import { bytes, sentence } from "../model";
import {
  matchedFiles,
  options,
  providers,
  reason,
  type Category,
  type Listing,
  type Receipt,
} from "./model";
import { faultText } from "./useLibrary";

export function Picker({
  service,
  added,
  close,
}: {
  service: ConsoleState;
  added: (id: string) => void;
  close: () => void;
}) {
  const [catalog, setCatalog] = useState<Listing | null>(null);
  const [attempt, retry] = useState(0);
  const [filter, setFilter] = useState("");
  const [handles, choose] = useState<string[]>([]);
  const [category, pickCategory] = useState<Category>("personal");
  const [provider, pickProvider] = useState("recording");
  const [retention, retain] = useState("until_review");
  const [error, report] = useState("");
  const [over, drag] = useState(false);
  const input = useRef<HTMLInputElement>(null);
  const pending = service.disabled;
  useEffect(() => {
    let live = true;
    if (attempt > 0) setFilter("");
    setCatalog(null);
    choose([]);
    report("");
    ask<Listing>("/inbox")
      .then((data) => {
        if (live) setCatalog(data);
      })
      .catch((err) => {
        if (live) report(faultText(err));
      });
    return () => {
      live = false;
    };
  }, [attempt]);
  const items = catalog?.choices ?? [];
  const selected = items.filter((c) => handles.includes(c.handle));
  const count = selected.reduce((n, c) => n + c.count, 0);
  const total = selected.reduce((n, c) => n + c.bytes, 0);
  const filtered = items.filter((c) =>
    c.label.toLowerCase().includes(filter.trim().toLowerCase()),
  );
  function match(files: FileList | null) {
    if (!files?.length) return;
    const keys = matchedFiles(items, [...files]);
    if (keys.length === 0) {
      choose([]);
      report(
        "Choose files already in demos/inbox. If two names match, use the inbox list below.",
      );
      return;
    }
    choose(keys);
    setFilter("");
    report("");
  }
  function toggle(handle: string, isFolder: boolean) {
    report("");
    if (handles.includes(handle)) choose(handles.filter((h) => h !== handle));
    else if (isFolder || selected.some((x) => x.folder)) choose([handle]);
    else choose([...handles, handle]);
  }
  async function register() {
    if (!catalog || pending || !count) return;
    report("");
    try {
      const res = await service.mutate<Receipt>("/sources", {
        listing: catalog.listing,
        handles,
        provider,
        category,
        retention,
      });
      added(res.id);
    } catch (err) {
      report(faultText(err));
    }
  }
  return (
    <div className="intake-layout">
      <section className="panel pick-area">
        <div className="between pick-head">
          <h2>
            <Inbox size={19} aria-hidden /> Local inbox
          </h2>
          <button
            className="light"
            type="button"
            onClick={() => retry((n) => n + 1)}
            disabled={pending}
          >
            <RefreshCw />
            Refresh inbox
          </button>
        </div>
        <div className="pick-body">
          <fieldset
            className="dropzone"
            aria-label="Choose inbox files"
            data-over={over}
            onDragOver={(e) => {
              e.preventDefault();
              if (!pending) drag(true);
            }}
            onDragLeave={() => drag(false)}
            onDrop={(e) => {
              e.preventDefault();
              drag(false);
              if (!pending) match(e.dataTransfer.files);
            }}
          >
            <FolderOpen size={36} aria-hidden />
            <div>
              <h3>
                Choose files from <code>demos/inbox</code>
              </h3>
              <p>
                Place approved copies there first. Drop DEM or ZIP files here or select a folder
                below.
              </p>
            </div>
            <input
              ref={input}
              hidden
              type="file"
              multiple
              accept=".dem,.zip"
              aria-label="Match local files"
              onChange={(e) => {
                match(e.target.files);
                e.target.value = "";
              }}
            />
            <button
              type="button"
              disabled={!catalog || pending}
              onClick={() => input.current?.click()}
            >
              Choose files
            </button>
          </fieldset>
          {!catalog && !error && <p role="status">Checking the inbox…</p>}
          {catalog &&
            Object.entries(catalog.warnings).map(([code, num]) => (
              <p key={code} className="warning">
                {num} skipped · {reason(code)}
              </p>
            ))}
          {catalog && !items.length && (
            <div className="picker-empty">
              <strong>Inbox is empty</strong>
              <p>
                Use the project folder on this computer. Refresh the inbox after adding a copy.
              </p>
            </div>
          )}
          {!!items.length && (
            <>
              <div className="between">
                <span className="hint">
                  Choose one folder or up to {catalog?.file_limit} files
                </span>
                <input
                  type="search"
                  placeholder="Find a file or folder"
                  aria-label="Find a file or folder"
                  value={filter}
                  onChange={(e) => setFilter(e.target.value)}
                />
              </div>
              <div className="pick-list">
                {filtered.map((c) => (
                  <label key={c.handle} data-checked={handles.includes(c.handle)}>
                    <input
                      type="checkbox"
                      disabled={pending}
                      checked={handles.includes(c.handle)}
                      onChange={() => toggle(c.handle, c.folder)}
                    />
                    {c.folder ? <Folder size={17} aria-hidden /> : <File size={17} aria-hidden />}
                    <span>
                      {c.label}
                      {c.folder && (
                        <small>
                          {" "}
                          · {c.count} {c.count === 1 ? "file" : "files"}
                        </small>
                      )}
                    </span>
                    <code>{bytes(c.bytes)}</code>
                  </label>
                ))}
                {!filtered.length && <p className="hint">No matching inbox entries.</p>}
              </div>
            </>
          )}
          <p className="hint">
            <HardDrive size={15} aria-hidden /> The browser matches local file details. No file is
            uploaded.
          </p>
        </div>
      </section>
      <section className="panel intake-side">
        <h2>
          <ShieldCheck size={19} aria-hidden /> Source details
        </h2>
        <div className="selection-tally">
          <strong>
            {count} {count === 1 ? "file" : "files"} selected
          </strong>
          <code>{bytes(total)}</code>
        </div>
        <label>
          Category
          <select
            value={category}
            disabled={pending}
            onChange={(e) => {
              const next = e.target.value as Category;
              pickCategory(next);
              pickProvider(options[next][0] ?? "");
            }}
          >
            {Object.keys(options).map((v) => (
              <option key={v} value={v}>
                {sentence(v)}
              </option>
            ))}
          </select>
        </label>
        <label>
          Provider
          <select
            value={provider}
            disabled={pending}
            onChange={(e) => pickProvider(e.target.value)}
          >
            {options[category].map((v) => (
              <option key={v} value={v}>
                {providers[v]}
              </option>
            ))}
          </select>
        </label>
        <label>
          Retention
          <select value={retention} disabled={pending} onChange={(e) => retain(e.target.value)}>
            <option value="until_review">Until next review</option>
            <option value="until_expiry">Until permission expires</option>
          </select>
        </label>
        {category === "professional" ? (
          <p className="warning">
            Written consent is required. Keep the approval record private.
          </p>
        ) : (
          <p className="hint">
            Registration records this selection. Permission is reviewed separately before reading
            the files.
          </p>
        )}
        {error && (
          <p role="alert" className="error">
            <AlertCircle size={15} aria-hidden /> {error}
          </p>
        )}
        <button
          type="button"
          className="primary"
          onClick={register}
          disabled={!catalog || !count || pending || count > catalog.file_limit}
        >
          Register source <ArrowRight />
        </button>
        {catalog && count > catalog.file_limit && (
          <p role="alert" className="warning">
            Choose a smaller folder or fewer files.
          </p>
        )}
        <button type="button" className="light" disabled={pending} onClick={close}>
          Back to sources
        </button>
      </section>
    </div>
  );
}
