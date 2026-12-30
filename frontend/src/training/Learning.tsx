import { useEffect, useRef, useState } from "react";
import { ask, message, type ConsoleState } from "../connection";
import { PageTitle } from "../components";
import { bytes } from "../model";
import { Inspection } from "../inspector/Inspection";
import { Explorer } from "../predictions/Explorer";
import { Registry } from "../models/Registry";
import { Compare, Curve } from "../experiments/Compare";
import "./learning.css";
import { SpeedStudy } from "../experiments/SpeedStudy";

export type Draft = {
  name: string;
  source: string;
  model: string;
  seed: number;
  epochs: number;
  batch: number;
  learning_rate: number;
  dropout: number;
  weight_decay: number;
  sample: boolean;
  slots: number;
  channels: number;
  parent?: string | null;
};
type Plan = {
  token: string;
  dataset: string;
  code: string;
  device: string;
  rows: number;
  parameters: number;
  ram: number;
  disk: number;
};
type Artifact = { id: string; digest: string; bytes: number };
export type Layer = {
  input: (string | number)[];
  output: (string | number)[];
  count: number;
  kind: string;
  sample: null | { min: number; max: number; mean: number; count: number };
};
export type Run = {
  id: string;
  revision: number;
  created: string;
  draft: Draft;
  review: Plan;
  state: string;
  latest?: Artifact;
  best?: Artifact;
  archived: boolean;
  promoted: boolean;
  everPromoted?: boolean;
  exported?: boolean;
  layers: Layer[];
  channels: string[];
  inspectionMs?: number;
  curve: { step: number; distance: number; mse: number; training: number }[];
  step: number;
  cursor: number;
  epoch: number;
  bestEpoch?: number;
  attempts: number;
  loss?: number;
  norm?: number;
  rss?: number;
  seconds: number;
  rate?: number;
  error?: string;
  savedStep?: number;
  saves: number;
  evaluation?: { distance: number; version: string; count: number };
};
const initial: Draft = {
  name: "Motion study",
  source: "generated",
  model: "feedforward",
  epochs: 3,
  seed: 17,
  batch: 32,
  learning_rate: 0.0003,
  weight_decay: 0.0001,
  dropout: 0.1,
  sample: false,
  slots: 32,
  channels: 16,
};
export const label = (r: Run) => `${r.draft.name} · ${r.id.slice(0, 6)}`;
type Props = { service: ConsoleState; page: string };
const active = ["Preparing", "Running", "Saving", "Pausing", "Stopping", "Evaluating"];
export function Learning({ service, page }: Props) {
  const [items, set] = useState<Run[]>([]);
  const [id, pick] = useState("");
  const [speed, toggleSpeed] = useState(false);
  const [_sync, again] = useState(0);
  const [ready, mark] = useState(false);
  const [fault, report] = useState("");
  const [problem, warn] = useState("");
  const [draft, edit] = useState(initial);
  const [advanced, more] = useState(false);
  const [plan, review] = useState<Plan>();
  const [confirm, request] = useState("");
  const key = useRef(crypto.randomUUID());
  const live = service.state === "connected";
  useEffect(() => {
    if (!live) {
      mark(false);
      set([]);
      return;
    }
    let current = true;
    let timer: number;
    const controller = new AbortController();
    function load() {
      ask<{ items: Run[] }>("/runs", {
        signal: AbortSignal.any([controller.signal, AbortSignal.timeout(6000)]),
      })
        .then((out) => {
          if (!current) return;
          set(out.items);
          mark(true);
          report("");
          timer = window.setTimeout(
            load,
            out.items.some((i) => active.includes(i.state)) ? 650 : 4500,
          );
        })
        .catch((e) => {
          if (current) {
            mark(false);
            report(message(e));
            timer = window.setTimeout(load, 3500);
          }
        });
    }
    load();
    return () => {
      current = false;
      controller.abort();
      window.clearTimeout(timer);
    };
  }, [live]);
  const choices =
    page === "Predictions"
      ? items.filter((i) => i.state === "Completed" && !i.archived && i.best)
      : items;
  const run = choices.find((i) => i.id === id) ?? choices[0];
  const busy = items.some((i) => active.includes(i.state));
  const disabled = !ready || service.disabled;
  function duplicate(r: Run) {
    edit({ ...r.draft, parent: r.id });
    key.current = crypto.randomUUID();
    review(undefined);
    warn("");
    request("");
  }
  async function command(action: string, target = run) {
    if (!target || disabled) return;
    const previous = items.find((i) => i.review.dataset === target.review.dataset && i.promoted);
    warn("");
    try {
      await service.mutate(
        `/runs/${target.id}/commands`,
        { action, previous: previous?.id ?? null },
        target.revision,
      );
      request("");
      again((n) => n + 1);
    } catch (e) {
      warn(message(e));
      again((n) => n + 1);
    }
  }
  function update(fields: Partial<Draft>) {
    edit({ ...draft, ...fields });
    review(undefined);
    warn("");
    key.current = crypto.randomUUID();
  }
  async function submit() {
    warn("");
    try {
      if (!plan) {
        const result = await service.mutate<Plan>("/training/validate", draft);
        review(result);
      } else {
        const receipt = await service.mutate<{ id: string }>(
          "/runs",
          { draft, token: plan.token },
          undefined,
          key.current,
        );
        pick(receipt.id);
        review(undefined);
        key.current = crypto.randomUUID();
        again((n) => n + 1);
      }
    } catch (e) {
      warn(message(e));
    }
  }
  const baseline = items.find((i) => i.id === draft.parent)?.draft ?? initial;
  const diff = (Object.keys(draft) as (keyof Draft)[]).filter(
    (k) => k !== "parent" && draft[k] !== baseline[k],
  );
  const descriptions: Record<string, string> = {
    Training: "Train a small movement model on the local CPU.",
    Inspector: "Follow one history through the measured network.",
    Experiments: "Compare validation errors on the same windows.",
    Models: "Verify checkpoints and choose the active version.",
    Predictions: "Commit a forecast before revealing the next half second.",
  };
  return (
    <div className="learning">
      <PageTitle title={page} description={descriptions[page]}>
        {!speed && choices.length > 0 && (
          <select
            aria-label="Selected run"
            value={run?.id}
            onChange={(e) => {
              pick(e.target.value);
              request("");
              warn("");
            }}
          >
            {choices.map((i) => (
              <option key={i.id} value={i.id}>
                {label(i)}
              </option>
            ))}
          </select>
        )}
      </PageTitle>
      {busy && run && !active.includes(run.state) && page === "Training" && (
        <p className="notice">
          Worker in use by{" "}
          {items
            .filter((r) => active.includes(r.state))
            .map(label)
            .join(", ")}
          . Select that run to view progress.
        </p>
      )}
      {page === "Experiments" && (
        <div className="actions study-switch">
          <button type="button" aria-pressed={!speed} onClick={() => toggleSpeed(false)}>
            Run history
          </button>
          <button type="button" aria-pressed={speed} onClick={() => toggleSpeed(true)}>
            Speed study
          </button>
        </div>
      )}
      {problem && (
        <p className="notice" role="alert">
          {problem}
        </p>
      )}
      {!ready || !live ? (
        <p role="status">{fault || "Waiting for a current training record…"}</p>
      ) : page === "Training" ? (
        <div className="study">
          <form
            className="panel pad"
            onSubmit={(e) => {
              e.preventDefault();
              void submit();
            }}
          >
            <h2>{draft.parent ? "Linked experiment" : "New experiment"}</h2>
            <fieldset disabled={service.pending}>
              <label>
                Name
                <input
                  required
                  maxLength={48}
                  pattern="[A-Za-z0-9][A-Za-z0-9 _.\-]*"
                  value={draft.name}
                  onChange={(e) => update({ name: e.target.value })}
                />
              </label>
              <label>
                Dataset
                <select value={draft.source} onChange={(e) => update({ source: e.target.value })}>
                  <option value="generated">Generated motion</option>
                  <option value="mirage">Mirage · private pilot</option>
                </select>
              </label>
              <label>
                Architecture
                <select value={draft.model} onChange={(e) => update({ model: e.target.value })}>
                  <option value="feedforward">Feedforward · 128</option>
                  <option value="gru">GRU · 128</option>
                </select>
              </label>
              <label>
                Epoch limit
                <input
                  type="number"
                  required
                  min={1}
                  max={6}
                  value={draft.epochs || ""}
                  onChange={(e) => update({ epochs: Number(e.target.value) })}
                />
              </label>
              <button type="button" aria-expanded={advanced} onClick={() => more(!advanced)}>
                {advanced ? "Hide advanced" : "Advanced settings"}
              </button>
              {advanced && (
                <>
                  <div className="pair">
                    {(
                      [
                        ["seed", "Seed", 1, 99999, 1],
                        ["learning_rate", "Learning rate", 0.00001, 0.01, 0.00001],
                        ["weight_decay", "Weight decay", 0, 0.01, 0.00001],
                        ["dropout", "Dropout", 0, 0.5, 0.01],
                      ] as const
                    ).map(([k, text, min, max, step]) => (
                      <label key={k}>
                        {text}
                        <input
                          type="number"
                          required
                          min={min}
                          max={max}
                          step={step}
                          value={draft[k]}
                          onChange={(e) => update({ [k]: Number(e.target.value) })}
                        />
                      </label>
                    ))}
                  </div>
                  <label>
                    Batch size
                    <select
                      value={draft.batch}
                      onChange={(e) => update({ batch: Number(e.target.value) })}
                    >
                      {[16, 32, 64].map((n) => (
                        <option key={n}>{n}</option>
                      ))}
                    </select>
                  </label>
                  <label className="opt">
                    <input
                      type="checkbox"
                      checked={draft.sample}
                      onChange={(e) => update({ sample: e.target.checked })}
                    />
                    Sample layer outputs
                  </label>
                  <p>
                    FP32 · AdamW · coordinate MSE · clip 1.0 · no accumulation · patience 5. Save
                    each epoch.
                  </p>
                </>
              )}
              <p>32 frames × 16 channels → XY displacement. CPU only. No test data.</p>
              {plan && (
                <div className="plan">
                  <h3>Review settings</h3>
                  <p>
                    {draft.model} · seed {draft.seed} · {draft.epochs} epochs · AdamW{" "}
                    {draft.learning_rate} · decay {draft.weight_decay} · dropout {draft.dropout} ·
                    samples {draft.sample ? "on" : "off"}
                  </p>
                  <p>
                    Dataset {plan.dataset} · {plan.parameters.toLocaleString("en-US")} parameters
                  </p>
                  <p>
                    {plan.rows} windows per epoch · effective batch {draft.batch}
                  </p>
                  <p>
                    Admission allowances · {bytes(plan.ram)} RAM and {bytes(plan.disk)} disk. No
                    GPU requested. Runtime unknown.
                  </p>
                  {diff.length
                    ? diff.map((k) => (
                        <div key={k}>
                          {k.replaceAll("_", " ")} · {String(baseline[k])} → {String(draft[k])}
                        </div>
                      ))
                    : "Default settings"}
                  <p>Start reserves disk and writes private checkpoints.</p>
                </div>
              )}
              <button type="submit" className="primary" disabled={disabled || !!(plan && busy)}>
                {plan ? "Start training" : "Review settings"}
              </button>
            </fieldset>
          </form>
          {run ? (
            <section className="panel pad monitor">
              <div className="between">
                <h2>{label(run)}</h2>
                <strong role="status">{run.state}</strong>
              </div>
              <p>
                {run.draft.model} · {run.draft.source} · seed {run.draft.seed} · attempt{" "}
                {run.attempts}
              </p>
              {run.error && (
                <p role="alert" className="notice">
                  {run.error}
                </p>
              )}
              <progress
                aria-label="Training progress"
                max={run.draft.epochs * run.review.rows}
                value={run.epoch * run.review.rows + run.cursor}
              />
              <div className="readings">
                {[
                  ["Epoch", `${run.epoch} / ${run.draft.epochs}`],
                  ["Update", run.step],
                  ["Loss · MSE", run.loss?.toFixed(2)],
                  ["Clipped norm", run.norm?.toFixed(3)],
                  ["Windows/s", run.rate?.toFixed(1)],
                  ["Peak RAM", run.rss ? bytes(run.rss) : null],
                  ["Active time", `${run.seconds.toFixed(1)} s`],
                  ["Learning rate", run.draft.learning_rate],
                ].map(([k, v]) => (
                  <div key={k}>
                    <small>{k}</small>
                    <b>{v ?? "—"}</b>
                  </div>
                ))}
              </div>
              <div className="actions">
                {run.state === "Running" && (
                  <>
                    <button type="button" disabled={disabled} onClick={() => command("pause")}>
                      Pause
                    </button>
                    <button type="button" disabled={disabled} onClick={() => command("save")}>
                      Save checkpoint
                    </button>
                  </>
                )}
                {["Paused", "Interrupted"].includes(run.state) && run.latest && (
                  <button
                    type="button"
                    className="primary"
                    disabled={disabled || busy}
                    onClick={() => command("resume")}
                  >
                    Resume
                  </button>
                )}
                {["Running", "Paused", "Preparing", "Interrupted"].includes(run.state) && (
                  <button type="button" disabled={disabled} onClick={() => request("stop")}>
                    Stop
                  </button>
                )}
                {["Paused", "Completed", "Stopped"].includes(run.state) &&
                  run.latest &&
                  !run.archived && (
                    <button
                      type="button"
                      disabled={disabled || busy}
                      onClick={() => command("evaluate")}
                    >
                      Evaluate validation
                    </button>
                  )}
                <button type="button" disabled={service.pending} onClick={() => duplicate(run)}>
                  Duplicate experiment
                </button>
              </div>
              {confirm === "stop" && (
                <div className="plan">
                  <p>
                    Stop {label(run)} at the next safe boundary. This ends the run. Pause instead
                    to resume later.
                  </p>
                  <button type="button" disabled={disabled} onClick={() => command("stop")}>
                    Confirm stop
                  </button>{" "}
                  <button type="button" onClick={() => request("")}>
                    Cancel
                  </button>
                </div>
              )}
              <p>
                {run.latest
                  ? `Saved update ${run.savedStep} · ${run.latest.id.slice(0, 10)} · ${run.saves} saves`
                  : "No checkpoint yet."}
              </p>
              {run.evaluation && (
                <p>
                  Evaluated {run.evaluation.version.slice(0, 8)} on {run.evaluation.count} windows
                  · {run.evaluation.distance.toFixed(3)} units
                </p>
              )}
              <Curve runs={[run]} />
            </section>
          ) : (
            <div className="panel pad">
              <h2>No training runs yet</h2>
              <p>
                Review the settings to check the local CPU runtime, permissions and available
                storage. Curves appear after validation.
              </p>
            </div>
          )}
        </div>
      ) : speed ? (
        <SpeedStudy />
      ) : !run ? (
        <div className="panel pad">
          <h2>No eligible run</h2>
          <p>
            Start and complete a run in <a href="/training">Training</a> to inspect saved
            measurements.
          </p>
        </div>
      ) : page === "Inspector" ? (
        <Inspection run={run} />
      ) : page === "Models" ? (
        <Registry items={items} run={run} disabled={disabled} command={command} key={run.id} />
      ) : page === "Experiments" ? (
        <Compare run={run} items={items} pick={pick} />
      ) : (
        <Explorer key={run.id} service={service} run={run} items={choices} />
      )}
    </div>
  );
}
