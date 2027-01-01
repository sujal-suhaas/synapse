import { useEffect, useState } from "react";
import { ApiError, ask, message } from "../connection";

export function useReport<T>(path: string) {
  const [data, set] = useState<T | null>();
  const [failed, fail] = useState("");
  const [attempt, retry] = useState(0);
  useEffect(() => {
    const ctrl = new AbortController();
    let timer: number | undefined;
    let checks = 0;
    const load = () =>
      ask<T | null>(path, {
        signal: AbortSignal.any([ctrl.signal, AbortSignal.timeout(attempt ? 20000 : 15000)]),
      })
        .then((value) => {
          if (!ctrl.signal.aborted) set(value);
        })
        .catch((error) => {
          if (ctrl.signal.aborted) return;
          if (error instanceof ApiError && error.code === "verifying_demos" && checks++ < 20) {
            timer = window.setTimeout(load, 1500);
            return;
          }
          fail(
            error instanceof ApiError && error.status === 404
              ? "The console is running an older version. Restart the idle SYNAPSE console and pair again to load the new Transfer results."
              : message(error),
          );
        });
    load();
    return () => {
      ctrl.abort();
      window.clearTimeout(timer);
    };
  }, [path, attempt]);
  const status = failed ? (
    <div role="alert" className="notice">
      {failed}
      <button
        type="button"
        onClick={() => {
          fail("");
          retry(attempt + 1);
        }}
      >
        Retry
      </button>
    </div>
  ) : data === undefined ? (
    <p role="status">Verifying private evidence…</p>
  ) : null;
  return { data, status };
}
