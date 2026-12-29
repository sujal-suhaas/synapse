import { useState } from "react";
import { Check, Save } from "lucide-react";
import { Dialog, PageTitle } from "../components";
import { message } from "../connection";
import { type Preferences, type Preset, type Settings as Values, sentence } from "../model";
import { presets } from "./Controls";
import type { Workspace } from "./Jobs";

const labels = {
  default_preset: "Default preset",
  sample_seconds: "Sampling interval (s)",
  temperature_alert_c: "GPU temperature alert (°C)",
  free_space_alert_gb: "Free space alert (GB)",
  compact: "Compact layout",
  educational: "Educational mode",
};
type Field = keyof Preferences;
const fields = Object.keys(labels) as Field[];
type Changes = Partial<Preferences>;
function format(v: string | number | boolean) {
  return typeof v === "boolean" ? (v ? "On" : "Off") : sentence(String(v));
}
export function changedValues(values: Values, changes: Changes): Changes {
  return Object.fromEntries(
    fields
      .filter((key) => changes[key] !== undefined && values[key] !== changes[key])
      .map((key) => [key, changes[key]]),
  );
}
export function validLimit(value: number, low: number, high: number) {
  return Number.isInteger(value) && value >= low && value <= high;
}
function ChangesList({ values, changes }: { values: Values; changes: Changes }) {
  return (
    <dl className="facts changes">
      {fields.map((key) => {
        const v = changes[key];
        return v === undefined ? null : (
          <div key={key}>
            <dt>{labels[key]}</dt>
            <dd>
              {format(values[key])} → <strong>{format(v)}</strong>
            </dd>
          </div>
        );
      })}
    </dl>
  );
}

export function Settings({ info, service }: Workspace) {
  const current = info.settings;
  const [base, setBase] = useState<Values | null>(null);
  const [draft, setDraft] = useState<Changes>({});
  const [review, setReview] = useState(false);
  const [alert, setAlert] = useState("");
  const [accepted, setAccepted] = useState<number | null>(null);
  const original = base ?? current;
  const values = { ...original, ...draft };
  const changes = changedValues(original, draft);
  const modified = Object.keys(changes).length > 0;
  const conflict = modified && original.revision !== current.revision;
  const waiting = accepted !== null && accepted > current.revision;
  const validHeat = validLimit(values.temperature_alert_c, 60, 80);
  const validDisk = validLimit(values.free_space_alert_gb, 75, 500);
  const disabled =
    service.disabled || waiting || !modified || conflict || !validHeat || !validDisk;
  function edit(patch: Changes) {
    const next = changedValues(original, { ...draft, ...patch });
    setBase(Object.keys(next).length ? original : null);
    setDraft(next);
    setAccepted(null);
    setAlert("");
  }
  function reset() {
    setBase(null);
    setDraft({});
    setAlert("");
    setAccepted(null);
    setReview(false);
  }
  async function save() {
    if (disabled) return;
    setAlert("");
    try {
      const receipt = await service.mutate("/settings", changes, original.revision);
      reset();
      setAccepted(receipt.accepted_revision);
    } catch (err) {
      setAlert(message(err));
      setReview(false);
    }
  }
  return (
    <>
      <PageTitle
        title="Settings"
        description={`Local preferences · revision ${current.revision}`}
      />
      <form
        className="settings panel pad"
        onSubmit={(e) => {
          e.preventDefault();
          if (!disabled) setReview(true);
        }}
      >
        <fieldset disabled={service.pending || waiting}>
          <legend>Worker &amp; monitoring</legend>
          <label className="field">
            <span>
              {labels.default_preset}
              <small>Preselect a duration for future motion checks.</small>
            </span>
            <select
              value={values.default_preset}
              onChange={(e) => edit({ default_preset: e.target.value as Preset })}
            >
              {presets.map((p) => (
                <option key={p} value={p}>
                  {sentence(p)}
                </option>
              ))}
            </select>
          </label>
          <label className="field">
            <span>
              {labels.sample_seconds}
              <small>Applies to the next sensor cycle.</small>
            </span>
            <select
              value={values.sample_seconds}
              onChange={(e) => edit({ sample_seconds: Number(e.target.value) as 1 | 2 | 5 })}
            >
              {[1, 2, 5].map((n) => (
                <option key={n} value={n}>
                  {n} s
                </option>
              ))}
            </select>
          </label>
          <label className="field">
            <span>
              {labels.temperature_alert_c}
              <small className={validHeat ? "" : "error"}>
                Use a whole number from 60 to 80. Alerts leave cooling and power controls
                untouched.
              </small>
            </span>
            <input
              type="number"
              min={60}
              max={80}
              required
              aria-invalid={!validHeat}
              value={Number.isNaN(values.temperature_alert_c) ? "" : values.temperature_alert_c}
              onChange={(e) => edit({ temperature_alert_c: e.target.valueAsNumber })}
            />
          </label>
          <label className="field">
            <span>
              {labels.free_space_alert_gb}
              <small className={validDisk ? "" : "error"}>
                Use a whole number from 75 to 500. The protected storage floor remains in force.
              </small>
            </span>
            <input
              type="number"
              min={75}
              max={500}
              required
              aria-invalid={!validDisk}
              value={Number.isNaN(values.free_space_alert_gb) ? "" : values.free_space_alert_gb}
              onChange={(e) => edit({ free_space_alert_gb: e.target.valueAsNumber })}
            />
          </label>
        </fieldset>
        <fieldset disabled={service.pending || waiting}>
          <legend>Workspace</legend>
          <label className="field">
            <span>
              {labels.compact}
              <small>Reduce spacing immediately after saving.</small>
            </span>
            <input
              type="checkbox"
              checked={values.compact}
              onChange={(e) => edit({ compact: e.target.checked })}
            />
          </label>
          <label className="field">
            <span>
              {labels.educational}
              <small>
                Show explanations with results and hardware readings. The guide is always
                available.
              </small>
            </span>
            <input
              type="checkbox"
              checked={values.educational}
              onChange={(e) => edit({ educational: e.target.checked })}
            />
          </label>
        </fieldset>
        {conflict && (
          <div className="conflict" role="alert">
            <h3>Preferences changed in another tab</h3>
            <p>
              Review the latest saved values on the left and your edits on the right. Keeping your
              edits also keeps unrelated updates.
            </p>
            <ChangesList values={current} changes={changes} />
            <button
              type="button"
              onClick={() => {
                const next = changedValues(current, changes);
                setDraft(next);
                setBase(Object.keys(next).length ? current : null);
                setAlert("");
              }}
            >
              Keep my edits
            </button>
          </div>
        )}
        {alert && (
          <p role="alert" className="error">
            {alert}
          </p>
        )}
        <div className="between settings-actions">
          <span role="status">
            {accepted !== null ? (
              waiting ? (
                "Waiting for confirmation…"
              ) : (
                <span className="saved">
                  <Check size={16} /> Saved revision {accepted}
                </span>
              )
            ) : modified ? (
              "Unsaved changes"
            ) : (
              "Up to date"
            )}
          </span>
          <div className="actions">
            <button type="button" disabled={!modified || service.pending} onClick={reset}>
              Discard
            </button>
            <button type="submit" disabled={disabled} className="primary">
              <Save />
              Review changes
            </button>
          </div>
        </div>
      </form>
      {review && (
        <Dialog title="Review preferences" close={() => setReview(false)}>
          <p>
            The default preset applies to new jobs. Display and alert changes apply across this
            workspace after saving. Running jobs are unaffected.
          </p>
          <ChangesList values={original} changes={changes} />
          {conflict && (
            <p role="alert" className="warning">
              Settings changed. Return to your draft to review the latest revision.
            </p>
          )}
          <div className="actions end">
            <button type="button" onClick={() => setReview(false)}>
              Back
            </button>
            <button
              type="button"
              className="primary"
              disabled={disabled}
              onClick={() => void save()}
            >
              {service.pending ? "Saving…" : "Save preferences"}
            </button>
          </div>
        </Dialog>
      )}
    </>
  );
}
