import { useEffect, useState } from "react";
import { Split, ShieldCheck } from "lucide-react";
import { ask, pilotError } from "../connection";
import { Forecast } from "../predictions/Forecast";
import "./pilot.css";

type Summary = {
  version: string;
  train: number;
  validation: number;
  test: number;
  observations: number;
  anchors: number;
  labels: number;
  rounds: number;
  segments: number;
  excluded_intervals: number;
};

const show = (n: number) => n.toLocaleString("en-US");

export function Pilot({ refreshed, stale }: { refreshed: number; stale: boolean }) {
  const [result, set] = useState<{ time: number; data: Summary | null; error?: string }>();
  useEffect(() => {
    if (stale || !refreshed) return;
    const controller = new AbortController();
    ask<Summary | null>("/pilot", { signal: controller.signal })
      .then((data) => {
        if (!controller.signal.aborted) set({ time: refreshed, data });
      })
      .catch((error) => {
        if (!controller.signal.aborted)
          set({ time: refreshed, data: null, error: pilotError(error) });
      });
    return () => controller.abort();
  }, [refreshed, stale]);
  if (stale || !result)
    return <p role="status">Checking the current pilot and source permissions…</p>;
  if (result.error)
    return (
      <p className="notice" role="alert">
        {result.error}
      </p>
    );
  const s = result.data;
  if (!s)
    return (
      <section className="panel intake-blank">
        <Split aria-hidden />
        <h2>No pilot available</h2>
        <p>
          Check the selected version, its receipts and the analysis permissions for all five
          matches.
        </p>
      </section>
    );
  const parts = [
    ["Train", s.train],
    ["Validation", s.validation],
    ["Sealed test", s.test],
  ] as const;
  const pct = (100 * s.labels) / s.anchors;
  return (
    <div
      className="intake-layout pilot"
      style={result.time !== refreshed ? { visibility: "hidden" } : undefined}
    >
      <section className="panel pad">
        <div className="between">
          <h2>
            <Split aria-hidden />
            Mirage · Match split
          </h2>
          <code>{s.version}</code>
        </div>
        <div className="pilot-split">
          {parts.map(([name, n]) => (
            <div key={name} style={{ flex: n }}>
              <span>{name}</span>
              <strong>{n}</strong>
              <div aria-hidden>
                {["first", "second", "third"].slice(0, n).map((block) => (
                  <i key={block} />
                ))}
              </div>
            </div>
          ))}
        </div>
        <p>
          Each block represents one match group. Only training observations set the feature
          scales.
        </p>
        <div className="pilot-counts">
          {(
            [
              ["Live rounds", s.rounds],
              ["Life segments", s.segments],
              ["16 Hz observations", s.observations],
            ] as const
          ).map(([name, n]) => (
            <div key={name}>
              <small>{name}</small>
              <strong>{show(n)}</strong>
            </div>
          ))}
        </div>
        <h2>Window coverage</h2>
        <p>
          Each history contains 32 samples. A scoring target requires a position exactly 500 ms
          later in the same segment.
        </p>
        <div className="pilot-bar" aria-hidden>
          <i style={{ width: `${pct}%` }} />
        </div>
        <div className="between">
          <span>With targets · {pct.toFixed(2)}%</span>
          <strong>
            {show(s.labels)} / {show(s.anchors)}
          </strong>
        </div>
      </section>
      <section className="panel pad">
        <h2>
          <ShieldCheck aria-hidden />
          Private analysis
        </h2>
        <p>
          Counts come from the selected build receipts. Player identities and test outcomes stay
          hidden.
        </p>
        <dl>
          <dt>Histories without targets</dt>
          <dd>{show(s.anchors - s.labels)}</dd>
          <dt>Unclear round boundaries</dt>
          <dd>{show(s.excluded_intervals)}</dd>
        </dl>
        <p>
          Histories without targets remain available for observation. Ambiguous intervals are
          excluded.
        </p>

        <p>
          <a href="/maps">Open Maps for training round review</a>
        </p>
      </section>
      <Forecast key={s.version} refreshed={refreshed} />
    </div>
  );
}
