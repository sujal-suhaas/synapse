import { useState } from "react";
import {
  CheckCircle2,
  Copy,
  FileArchive,
  FileCheck2,
  HardDrive,
  Inbox,
  ShieldAlert,
} from "lucide-react";
import { bytes } from "../model";
import type { ConsoleState } from "../connection";
import { short } from "../operations/Jobs";
import {
  mapName,
  reason,
  selectionBytes,
  type Preview,
  type Receipt,
  type Source,
} from "./model";
import { faultText } from "./useLibrary";

export function Confirm({
  preview,
  source,
  now,
  expires,
  service,
  close,
  accepted,
}: {
  preview: Preview;
  source: Source;
  now: number;
  expires: number;
  service: ConsoleState;
  close: () => void;
  accepted: (batch: string) => void;
}) {
  const valid = preview.items.filter((i) => !i.reason);
  const [picks, select] = useState(() => valid.map((i) => i.ordinal));
  const [error, report] = useState("");
  const projection = selectionBytes(preview, picks);
  const deadline = Math.ceil((expires - now) / 1000);
  const expired = deadline <= 0;
  const pressure =
    projection.remaining < preview.reserve ||
    (preview.issue === "storage_pressure" && picks.length === valid.length);
  const duplicate = valid.filter((i) => i.existing || i.same_as).length;
  const disabled = service.disabled || !picks.length || expired || pressure;
  const begin = async () => {
    if (disabled) return;
    report("");
    try {
      const response = await service.mutate<Receipt>(
        "/imports",
        { preview: preview.id, source: source.id, ordinals: picks },
        source.revision,
      );
      accepted(response.id);
    } catch (err) {
      report(faultText(err));
    }
  };
  return (
    <div className="intake-layout">
      <section className="panel candidates">
        <div className="pick-head between">
          <h2>
            <FileCheck2 size={20} aria-hidden />
            Import preview
          </h2>
          <small>Source {short(source.id)}</small>
        </div>
        <div className="preview-tools between">
          <label>
            <input
              type="checkbox"
              disabled={!valid.length || service.pending}
              checked={!!valid.length && picks.length === valid.length}
              onChange={(e) => select(e.target.checked ? valid.map((v) => v.ordinal) : [])}
            />{" "}
            Select eligible entries
          </label>
          <small>
            {duplicate} duplicate · {preview.items.length - valid.length} excluded
          </small>
        </div>
        <div className="candidate-list">
          {preview.items.map((c) => (
            <label className="candidate" key={c.ordinal} data-rejected={!!c.reason}>
              <input
                type="checkbox"
                aria-label={`Include entry ${c.ordinal}`}
                disabled={!!c.reason || service.pending}
                checked={picks.includes(c.ordinal)}
                onChange={(e) =>
                  select(
                    e.target.checked
                      ? [...picks, c.ordinal]
                      : picks.filter((n) => n !== c.ordinal),
                  )
                }
              />
              {c.reason ? (
                <ShieldAlert size={19} aria-hidden />
              ) : c.existing || c.same_as ? (
                <Copy size={19} aria-hidden />
              ) : c.member === null ? (
                <CheckCircle2 size={19} aria-hidden />
              ) : (
                <FileArchive size={19} aria-hidden />
              )}
              <span>
                <strong>
                  #{c.ordinal} · {c.reason ? "Excluded" : mapName(c.map_name)}
                </strong>
                <small>
                  {c.member === null ? "DEM or container" : `ZIP entry ${c.member + 1}`}
                  {c.build && ` · Build ${c.build}`}
                </small>
                {c.reason ? (
                  <small className="warning">{reason(c.reason)}</small>
                ) : c.existing ? (
                  <small className="dedup">Matches registered demo {short(c.existing)}</small>
                ) : c.same_as ? (
                  <small className="dedup">Same content as entry {c.same_as}</small>
                ) : null}
              </span>
              <code>{bytes(c.bytes)}</code>
            </label>
          ))}
        </div>
      </section>
      <section className="panel intake-side">
        <h2>
          <HardDrive size={19} aria-hidden />
          Space estimate
        </h2>
        <dl className="permission-list">
          <div>
            <dt>Selected</dt>
            <dd>
              {picks.length} of {valid.length}
            </dd>
          </div>
          <div>
            <dt>Input size</dt>
            <dd>{bytes(projection.total)}</dd>
          </div>
          <div>
            <dt>Peak extra space</dt>
            <dd>{bytes(projection.peak)}</dd>
          </div>
          <div>
            <dt>Free after holds</dt>
            <dd>{bytes(projection.remaining)}</dd>
          </div>
          <div>
            <dt>Recovery reserve</dt>
            <dd>{bytes(preview.reserve)}</dd>
          </div>
        </dl>
        <p className="hint">
          Includes staging space. A matching digest is checked again before the existing copy is
          reused.
        </p>
        {expired ? (
          <p role="alert" className="warning">
            Preview expired. Return to the source and preview again.
          </p>
        ) : (
          <p className="hint">Preview valid until {new Date(expires).toLocaleTimeString()}.</p>
        )}
        {preview.issue === "no_candidates" && <p className="warning">{reason(preview.issue)}</p>}
        {pressure && <p className="warning">{reason("storage_pressure")}</p>}
        {error && (
          <p className="error" role="alert">
            {error}
          </p>
        )}
        <button type="button" className="primary" disabled={disabled} onClick={begin}>
          <Inbox />
          Import selected ({picks.length})
        </button>
        <button type="button" disabled={service.pending} className="light" onClick={close}>
          Back to sources
        </button>
      </section>
    </div>
  );
}
