import { useState } from "react";
import { ask, message } from "../connection";
import { bytes } from "../model";
import { type Run, label } from "../training/Learning";
export function Registry({
  run,
  items,
  disabled,
  command,
}: {
  run: Run;
  items: Run[];
  disabled: boolean;
  command: (action: string) => Promise<void>;
}) {
  const [verify, set] = useState<{
    revision: number;
    events: { action: string; at: string }[];
  }>();
  const [error, report] = useState("");
  const [action, choose] = useState("");
  const current = items.find((r) => r.promoted && r.review.dataset === run.review.dataset);
  const best = run.best;
  return (
    <section className="panel pad registry">
      <div className="between">
        <h2>{label(run)}</h2>
        <strong>{run.archived ? "Archived" : run.promoted ? "Promoted" : run.state}</strong>
      </div>
      <p>
        {run.created} · {run.draft.model} · {run.review.parameters.toLocaleString("en-US")}{" "}
        parameters
      </p>
      <p>
        Dataset {run.review.dataset} · CPU FP32 · code {run.review.code}
      </p>
      {run.draft.parent && <p>Derived from {run.draft.parent.slice(0, 8)}</p>}
      {(["latest", "best"] as const).map((k) => {
        const ref = run[k];
        return ref ? (
          <section key={k} className="version">
            <h3>
              {k === "best"
                ? `Best validation · epoch ${run.bestEpoch}`
                : `Latest · update ${run.savedStep}`}
            </h3>
            <p>
              {ref.id.slice(0, 10)} · {bytes(ref.bytes)}
            </p>
            <code>SHA-256 {ref.digest}</code>
          </section>
        ) : (
          <p key={k}>No {k} checkpoint.</p>
        );
      })}
      {run.latest && (
        <button
          type="button"
          onClick={async () => {
            try {
              report("");
              set(await ask(`/runs/${run.id}/verify`));
            } catch (e) {
              set(undefined);
              report(message(e));
            }
          }}
        >
          Verify files
        </button>
      )}
      {error && <p role="alert">{error}</p>}
      {verify && verify.revision === run.revision && (
        <details open>
          <summary>Verified · version history</summary>
          {verify.events.map((e) => (
            <p key={e.at + e.action}>
              {e.at} · {e.action}
            </p>
          ))}
        </details>
      )}
      {best && run.state === "Completed" && (
        <>
          <h3>Active version · {current ? label(current) : "None"}</h3>
          <p>
            Promotion changes a local pointer for this dataset. Checkpoints are protected from
            deletion.
          </p>
          <div className="actions">
            {run.archived ? (
              <button type="button" onClick={() => choose("restore")}>
                Restore
              </button>
            ) : (
              <>
                {!run.promoted && (
                  <>
                    <button
                      type="button"
                      onClick={() => choose(run.everPromoted ? "rollback" : "promote")}
                    >
                      {run.everPromoted ? "Roll back" : "Promote"}
                    </button>
                    <button type="button" onClick={() => choose("archive")}>
                      Archive
                    </button>
                  </>
                )}
                <button type="button" onClick={() => choose("export")}>
                  Export preview
                </button>
              </>
            )}
          </div>
          {action && (
            <section className="plan">
              {action === "export" ? (
                <p>
                  Local JSON · settings summary, curves and layer counts. No names, weights or
                  trajectories.{" "}
                  {run.draft.source === "mirage"
                    ? "Private disclosure is disabled."
                    : run.exported
                      ? "Already exported into the console checkpoint folder."
                      : "Generated runs only."}
                </p>
              ) : (
                <p>
                  {action} · {label(run)} · {best.id.slice(0, 10)}. No bytes will be removed.
                </p>
              )}
              <button
                type="button"
                disabled={
                  disabled ||
                  (action === "export" && (run.draft.source !== "generated" || run.exported))
                }
                onClick={() => {
                  void command(action);
                  choose("");
                }}
              >
                Confirm {action}
              </button>{" "}
              <button type="button" onClick={() => choose("")}>
                Cancel
              </button>
            </section>
          )}
        </>
      )}
    </section>
  );
}
