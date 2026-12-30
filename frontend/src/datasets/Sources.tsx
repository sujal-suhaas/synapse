import { useState } from "react";
import {
  CheckCircle2,
  ShieldCheck,
  ShieldAlert,
  FileSearch,
  ArrowRight,
  ShieldQuestion,
  Plus,
} from "lucide-react";
import { Dialog } from "../components";
import { sentence } from "../model";
import { clock, short } from "../operations/Jobs";
import type { ConsoleState } from "../connection";
import {
  allowed,
  bases,
  decisionFor,
  providers,
  stateLabel,
  type Decision,
  type Source,
  type Receipt,
  type Purpose,
} from "./model";
import { faultText } from "./useLibrary";

function ReviewDialog({
  source,
  service,
  close,
  done,
}: {
  source: Source;
  service: ConsoleState;
  close: () => void;
  done: () => void;
}) {
  const [decision, decide] = useState<Decision | "">("");
  const [purpose, setPurpose] = useState<Purpose>("intake");
  const [evidence, edit] = useState("");
  const [basis, select] = useState("");
  const [role, selectRole] = useState("local_owner");
  const [expiry, setExpiry] = useState("");
  const [confirmed, confirm] = useState(false);
  const [error, report] = useState("");
  const choices = bases[source.provider] ?? [];
  const fixture = source.provider === "test_fixture";
  const approving = decision === "allow";
  const expiryNeeded = approving && source.retention === "until_expiry";
  const validRef = /^[0-9a-f]{32}$/.test(evidence);
  const expiryInvalid = approving && !!expiry && !(Date.parse(expiry) > Date.now());
  const canSave =
    !!decision &&
    validRef &&
    confirmed &&
    (!approving || basis) &&
    (!expiryNeeded || expiry) &&
    !expiryInvalid;
  const submit = async () => {
    if (!canSave || service.disabled) return;
    report("");
    try {
      await service.mutate<Receipt>(
        `/sources/${source.id}/reviews`,
        {
          purpose,
          decision,
          basis: approving ? basis : decision === "deny" ? "insufficient" : "rescinded",
          evidence,
          reviewer: role,
          expires: approving && expiry ? new Date(expiry).toISOString() : null,
        },
        source.revision,
      );
      done();
    } catch (err) {
      report(faultText(err));
    }
  };
  return (
    <Dialog title="Review permission" close={close}>
      <form
        className="review-form"
        onSubmit={(e) => {
          e.preventDefault();
          void submit();
        }}
      >
        <div className="review-caption">
          <ShieldCheck aria-hidden size={21} />
          <div>
            <strong>
              {providers[source.provider]} · {short(source.id)}
            </strong>
            <p>
              {source.file_count} {source.file_count === 1 ? "file" : "files"} ·{" "}
              {sentence(source.retention)}
            </p>
          </div>
        </div>
        <label>
          Purpose
          <select
            value={purpose}
            disabled={fixture || service.pending}
            onChange={(e) => {
              setPurpose(e.target.value as Purpose);
              confirm(false);
              decide("");
            }}
          >
            {source.reviews.map((r) => (
              <option key={r.purpose} value={r.purpose}>
                {sentence(r.purpose)}
              </option>
            ))}
          </select>
        </label>
        {purpose === "intake" ? (
          <p className="hint">
            Intake covers private storage, checksums and a header check. No gameplay analysis or
            training.
          </p>
        ) : (
          <p className="warning">
            This review records permission only. Processing remains unavailable in this phase.
          </p>
        )}
        <label>
          Decision
          <select
            required
            value={decision}
            onChange={(e) => {
              decide(e.target.value as Decision);
              confirm(false);
            }}
            disabled={service.pending}
          >
            <option value="">Choose a decision</option>
            <option value="allow">Allow {purpose}</option>
            <option value="deny">Deny</option>
            <option value="withdraw">Withdraw permission</option>
          </select>
        </label>
        {approving && (
          <label>
            Evidence basis
            <select
              required
              value={basis}
              disabled={service.pending}
              onChange={(e) => select(e.target.value)}
            >
              <option value="">Choose evidence</option>
              {choices.map((v) => (
                <option key={v} value={v}>
                  {sentence(v)}
                </option>
              ))}
            </select>
          </label>
        )}
        <label>
          Evidence reference
          <input
            type="text"
            autoComplete="off"
            spellCheck={false}
            maxLength={32}
            value={evidence}
            required
            disabled={service.pending}
            onChange={(e) => edit(e.target.value.trim())}
            placeholder="32 characters, 0–9 and a–f"
            aria-describedby="reference-help"
          />
        </label>
        <p className={evidence && !validRef ? "warning" : "hint"} id="reference-help">
          Use the 32-character ID of your private record. Keep links, names and documents out of
          this form.
        </p>
        {approving && (
          <label>
            Expiry in local time{!expiryNeeded && " (optional)"}
            <input
              type="datetime-local"
              value={expiry}
              required={expiryNeeded}
              onChange={(e) => setExpiry(e.target.value)}
              disabled={service.pending}
            />
          </label>
        )}
        {expiryInvalid && <p className="warning">Choose a future date and time.</p>}
        <label>
          Reviewer
          <select
            value={role}
            disabled={service.pending}
            onChange={(e) => selectRole(e.target.value)}
          >
            <option value="local_owner">Local owner</option>
            <option value="project_agent">Project agent</option>
          </select>
        </label>
        {decision && (
          <label className="affirm">
            <input
              type="checkbox"
              checked={confirmed}
              disabled={service.pending}
              required
              onChange={(e) => confirm(e.target.checked)}
            />
            <span>
              {approving
                ? `I verified the private record covers ${purpose} for every selected file.${source.category === "professional" ? " I have written consent." : ""}`
                : "I verified the decision. Affected work must stop and retention needs review."}
            </span>
          </label>
        )}
        {error && (
          <p className="error" role="alert">
            {error}
          </p>
        )}
        <div className="actions end">
          <button type="button" onClick={close} disabled={service.pending}>
            Cancel
          </button>
          <button
            type="submit"
            className={decision === "withdraw" ? "danger" : "primary"}
            disabled={service.disabled || !canSave}
          >
            Save decision
          </button>
        </div>
      </form>
    </Dialog>
  );
}

export function Sources({
  service,
  sources,
  selected,
  select,
  refresh,
  check,
  add,
  now,
}: {
  service: ConsoleState;
  sources: Source[];
  selected: string | null;
  select: (id: string) => void;
  refresh: () => void;
  check: (source: Source) => void;
  add: () => void;
  now: number;
}) {
  const [review, setReview] = useState<Source | null>(null);
  const source = sources.find((s) => s.id === selected) ?? sources[0];
  if (!source)
    return (
      <section className="panel intake-blank">
        <ShieldQuestion size={36} aria-hidden />
        <h2>No registered sources</h2>
        <p>Select approved local files and review permission before importing.</p>
        <button type="button" onClick={add} disabled={service.disabled}>
          <Plus />
          Choose a source
        </button>
      </section>
    );
  const current = decisionFor(source);
  const canCheck = allowed(source, now);
  return (
    <div className="intake-layout source-layout">
      <section className="panel source-browser">
        <div className="between pick-head">
          <h2>Registered sources</h2>
          <small>Newest first</small>
        </div>
        <div className="source-scroll">
          {sources.map((s) => (
            <button
              type="button"
              className="source-option"
              key={s.id}
              aria-pressed={s.id === source.id}
              onClick={() => select(s.id)}
            >
              {allowed(s, now) ? (
                <ShieldCheck size={20} aria-hidden />
              ) : (
                <ShieldAlert size={20} aria-hidden />
              )}
              <span>
                <strong>{providers[s.provider]}</strong>
                <small>
                  {sentence(s.category)} · {s.file_count} {s.file_count === 1 ? "file" : "files"}{" "}
                  · {clock(s.created)}
                </small>
              </span>
              <code>{short(s.id)}</code>
            </button>
          ))}
        </div>
      </section>
      <section className="panel intake-side source-detail">
        <div className="between">
          <h2>Source permissions</h2>
          <code>{short(source.id)}</code>
        </div>
        <p>
          {providers[source.provider]} · {sentence(source.retention)}
        </p>
        <dl className="permission-list">
          {source.reviews.map((r) => {
            const status =
              r.status === "allowed" && r.expires && Date.parse(r.expires) <= now
                ? "expired"
                : r.status;
            return (
              <div key={r.purpose}>
                <dt>{sentence(r.purpose)}</dt>
                <dd data-state={status}>
                  {status === "allowed" ? (
                    <CheckCircle2 size={15} aria-hidden />
                  ) : (
                    <ShieldQuestion size={15} aria-hidden />
                  )}{" "}
                  {status === "unknown" ? "No grant" : stateLabel(status)}
                </dd>
              </div>
            );
          })}
        </dl>
        {current?.id ? (
          <div className="scope-note">
            <strong>Intake review · {sentence(current.basis ?? "")}</strong>
            <p>
              {sentence(current.reviewer ?? "")} · {current.reviewed && clock(current.reviewed)}
            </p>
            <p>
              {current.expires
                ? `Expires ${new Date(current.expires).toLocaleString()}`
                : "No fixed expiry recorded"}
            </p>
            <details>
              <summary>Private reference</summary>
              <code>{current.evidence}</code>
            </details>
          </div>
        ) : (
          <p className="scope-note">
            Review the private permission record. A file in the inbox has no automatic grant.
          </p>
        )}
        <div className="actions">
          <button
            type="button"
            disabled={service.disabled}
            onClick={() => setReview(source)}
            className={!canCheck ? "primary" : ""}
          >
            <ShieldCheck />
            Review permission
          </button>
          <button
            type="button"
            disabled={!canCheck || service.disabled}
            onClick={() => check(source)}
            className={canCheck ? "primary" : ""}
          >
            <FileSearch />
            Preview files
            <ArrowRight />
          </button>
        </div>
      </section>
      {review && (
        <ReviewDialog
          source={review}
          service={service}
          close={() => setReview(null)}
          done={() => {
            setReview(null);
            refresh();
          }}
        />
      )}
    </div>
  );
}
