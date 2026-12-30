import { useRef, useState } from "react";
import { Pause, Play, Plus, RotateCcw, Square } from "lucide-react";
import { Dialog } from "../components";
import { message, type ConsoleState } from "../connection";
import { sentence, type Action, type Job, type Preset } from "../model";

export const blocks: Record<Preset, number> = { quick: 24, standard: 60, extended: 120 };
export const presets = Object.keys(blocks) as Preset[];

function useRequest(service: ConsoleState) {
  const intent = useRef<string | null>(null);
  const [error, setError] = useState("");
  const [done, setDone] = useState("");
  const [sending, setSending] = useState(false);
  async function send(path: string, body: unknown, revision?: number) {
    if (service.disabled || sending) return false;
    setSending(true);
    setDone("");
    setError("");
    intent.current ??= crypto.randomUUID();
    try {
      const receipt = await service.mutate(path, body, revision, intent.current);
      setDone(`Request accepted for job ${receipt.job_id?.slice(0, 7)}.`);
      intent.current = null;
      return true;
    } catch (e) {
      setError(message(e));
      return false;
    } finally {
      setSending(false);
    }
  }
  return {
    send,
    sending,
    error,
    done,
    reset: () => {
      intent.current = null;
      setError("");
      setDone("");
    },
  };
}

export function Start({ service }: { service: ConsoleState }) {
  const [choice, setChoice] = useState<Preset | null>(null);
  const request = useRequest(service);
  const close = () => {
    if (!request.sending) setChoice(null);
  };
  return (
    <>
      <button
        type="button"
        className="primary"
        disabled={service.disabled}
        onClick={() => {
          request.reset();
          setChoice(service.snapshot?.settings.default_preset ?? "quick");
        }}
      >
        <Plus />
        New motion check
      </button>
      <span className="sr-only" role="status">
        {request.done}
      </span>
      {choice && (
        <Dialog title="New motion check" close={close}>
          <p>
            Test the local worker on generated paths. Each block checks 128 forecasts half a
            second ahead. No recording, import or training is involved.
          </p>
          <fieldset className="presets">
            <legend>Duration preset</legend>
            {presets.map((p) => (
              <label key={p}>
                <input
                  type="radio"
                  name="duration"
                  value={p}
                  checked={p === choice}
                  disabled={request.sending}
                  onChange={() => {
                    request.reset();
                    setChoice(p);
                  }}
                />
                {sentence(p)}{" "}
                <small>
                  {blocks[p]} blocks · ≥ {blocks[p] * 0.5} s
                </small>
              </label>
            ))}
          </fieldset>
          <p className="hint">
            One CPU slot · 2 MiB temporary reservation at dispatch. Includes{" "}
            {(blocks[choice] * 128).toLocaleString("en-US")} generated paths. Startup and time in
            the queue are extra.
          </p>
          {service.snapshot?.active || service.snapshot?.active_imports ? (
            <p className="hint queue-note">
              If the worker is busy, this job will wait in the queue.
            </p>
          ) : null}
          {request.error && (
            <p role="alert" className="error">
              {request.error}
            </p>
          )}
          <div className="actions end">
            <button type="button" disabled={request.sending} onClick={close}>
              Cancel
            </button>
            <button
              type="button"
              className="primary"
              disabled={service.disabled || request.sending}
              onClick={async () => {
                if (await request.send("/diagnostics", { preset: choice })) setChoice(null);
              }}
            >
              <Play />
              {request.sending ? "Sending…" : "Start check"}
            </button>
          </div>
        </Dialog>
      )}
    </>
  );
}

const icons = { pause: Pause, resume: Play, stop: Square, retry: RotateCcw };
export function Commands({ job, service }: { job: Job; service: ConsoleState }) {
  const [review, setReview] = useState<{ action: Action; revision: number } | null>(null);
  const request = useRequest(service);
  const close = () => {
    if (!request.sending) setReview(null);
  };
  const dispatch = async (action: Action, revision: number) => {
    if (await request.send(`/jobs/${job.id}/commands`, { action }, revision)) setReview(null);
  };
  const changed =
    review && (review.revision !== job.revision || !job.allowed_actions.includes(review.action));
  const stop = review?.action === "stop";
  return (
    <>
      <div className="actions">
        {job.allowed_actions.map((action) => {
          const Icon = icons[action];
          return (
            <button
              key={action}
              type="button"
              disabled={service.disabled || request.sending}
              onClick={() => {
                request.reset();
                if (action === "stop" || action === "retry")
                  setReview({ action, revision: job.revision });
                else void dispatch(action, job.revision);
              }}
            >
              <Icon />
              {sentence(action)}
            </button>
          );
        })}
      </div>
      <span className="sr-only" role="status">
        {request.sending ? "Sending request" : request.done}
      </span>
      {!review && request.error && (
        <p className="error" role="alert">
          {request.error}
        </p>
      )}
      {review && (
        <Dialog
          title={stop ? "Stop this motion check?" : "Retry this motion check?"}
          close={close}
        >
          <p>
            {sentence(job.preset)} · Job <code>{job.id.slice(0, 7)}</code> ·{" "}
            {job.progress.completed} of {job.progress.total} blocks confirmed.
          </p>
          <p className="dialog-note">
            {stop
              ? "Stopping ends this job. You can start a new linked attempt from the beginning. Other jobs will continue."
              : "A new job will start from block one with the same preset, one CPU slot and a 2 MiB temporary reservation at dispatch. This record will remain unchanged."}
          </p>
          {changed && (
            <p role="alert" className="warning">
              The job changed. Close this dialog to review its current state.
            </p>
          )}
          {request.error && (
            <p role="alert" className="error">
              {request.error}
            </p>
          )}
          <div className="actions end">
            <button type="button" disabled={request.sending} onClick={close}>
              Cancel
            </button>
            <button
              type="button"
              className={stop ? "danger" : "primary"}
              disabled={!!changed || service.disabled || request.sending}
              onClick={() => void dispatch(review.action, review.revision)}
            >
              {request.sending ? "Sending…" : stop ? "Stop job" : "Start new attempt"}
            </button>
          </div>
        </Dialog>
      )}
    </>
  );
}
