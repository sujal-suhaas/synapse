import { useEffect, useState } from "react";
import { LockKeyhole } from "lucide-react";
import { PageTitle } from "../components";
import { ask } from "../connection";
import { Inference } from "./Inference";
import "./transfer.css";

const names = { team: "With teammates", shared: "Self only", velocity: "Constant velocity" };
type RateScore = {
  model: keyof typeof names;
  reference: number;
  probe: number;
  round_gap: number;
  worse: number;
  interval: [number, number] | null;
};
type Slice = { windows: number; rounds: number; scores: RateScore[] };
type Study = {
  overall: Slice;
  pairs: Slice;
  eligible: number;
  candidates: number;
  seconds: number;
  peak_bytes: number;
  reference_seconds: number;
  probe_seconds: number;
};
const signed = (n: number) => (n > 0 ? "+" : "") + n.toFixed(2);

function Results({ data }: { data: Study }) {
  const [pairs, filter] = useState(false);
  const row = pairs ? data.pairs : data.overall;
  const scores = [...row.scores].reverse();
  const team = scores.find((s) => s.model === "team");
  const bounds = [...data.overall.scores, ...data.pairs.scores].flatMap((s) => [
    s.round_gap,
    ...(s.interval ?? []),
  ]);
  const lo = Math.floor(Math.min(0, ...bounds));
  const hi = Math.ceil(Math.max(0, ...bounds)) || (lo === 0 ? 1 : 0);
  const scale = (v: number) => (100 * (v - lo)) / (hi - lo);
  return (
    <>
      <div className="rate-head">
        <div>
          <h2>How much does sampling rate matter?</h2>
          <p>Same players, same moments, same 0.5 s forecast. Only the motion history changes.</p>
        </div>
        <div className="rate-switch">
          <button type="button" aria-pressed={!pairs} onClick={() => filter(false)}>
            All situations
          </button>
          <button type="button" aria-pressed={pairs} onClick={() => filter(true)}>
            2v2 only
          </button>
        </div>
      </div>
      {team ? (
        <div className="rate-layout">
          <section className="panel pad">
            <h2>Position error</h2>
            <p aria-live="polite">
              {row.windows.toLocaleString()} matched windows · {row.rounds} rounds
            </p>
            <table>
              <thead>
                <tr>
                  <th>Model</th>
                  <th>8 Hz</th>
                  <th>4 Hz</th>
                </tr>
              </thead>
              <tbody>
                {scores.map((s) => (
                  <tr key={s.model}>
                    <th scope="row">{names[s.model]}</th>
                    <td>{s.reference.toFixed(2)}</td>
                    <td>{s.probe.toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <p>Mean distance from the recorded position in world units. Lower is better.</p>
            <div className="rate-finding">
              At 4 Hz, the teammate model had higher error in{" "}
              <strong>
                {team.worse} of {row.rounds} rounds
              </strong>
              .
            </div>
          </section>
          <section className="panel pad">
            <h2>Change at 4 Hz</h2>
            <p>Each round counts equally. Positive values mean more error.</p>
            {scores.map((s) => (
              <div className="rate-series" key={s.model}>
                <div>
                  <span>{names[s.model]}</span>
                  <b>{signed(s.round_gap)}</b>
                </div>
                <div className="rate-track" aria-hidden="true">
                  <i style={{ left: `${scale(0)}%` }} />
                  {s.interval && (
                    <span
                      style={{
                        left: `${scale(s.interval[0])}%`,
                        width: `${scale(s.interval[1]) - scale(s.interval[0])}%`,
                      }}
                    />
                  )}
                  <b style={{ left: `${scale(s.round_gap)}%` }} />
                </div>
                <small>
                  {s.interval
                    ? `95% interval from ${signed(s.interval[0])} to ${signed(s.interval[1])}`
                    : "Interval unavailable for one round"}
                </small>
              </div>
            ))}
            <div className="rate-axis">
              <span>{lo}</span>
              <span>{hi} units</span>
            </div>
          </section>
        </div>
      ) : (
        <p>No matched windows in this selection.</p>
      )}
      <details className="panel pad">
        <summary>Method, coverage and resource use</summary>
        <p>
          The original 8 Hz run had {data.eligible.toLocaleString()} eligible windows. At the
          shared 4 Hz timestamps, {data.overall.windows.toLocaleString()} of{" "}
          {data.candidates.toLocaleString()} candidates had continuous future positions. The 2v2
          filter uses the number alive at the start of each forecast.
        </p>
        <p>
          The 4 Hz input estimates recent velocity over 250 ms instead of 125 ms. The same frozen
          models predict both groups. The intervals resample full rounds 2,000 times within this
          match. They describe variation here. Generalization to new matches remains untested.
        </p>
        <p>
          CPU run · {data.seconds.toFixed(2)} s · {(data.peak_bytes / 1048576).toFixed(1)} MiB
          sampled peak in the parent process. Batch predictions took{" "}
          {(data.reference_seconds * 1000).toFixed(1)} ms at 8 Hz and{" "}
          {(data.probe_seconds * 1000).toFixed(1)} ms at 4 Hz.
        </p>
      </details>
    </>
  );
}

export function Transfer() {
  const [inference, showInference] = useState(false);
  const [data, set] = useState<Study | null>();
  const [failed, fail] = useState(false);
  const [retry, again] = useState(0);
  useEffect(() => {
    const ctrl = new AbortController();
    ask<Study | null>("/transfer", {
      signal: AbortSignal.any([ctrl.signal, AbortSignal.timeout(retry ? 15000 : 10000)]),
    })
      .then((value) => {
        if (!ctrl.signal.aborted) set(value);
      })
      .catch(() => {
        if (!ctrl.signal.aborted) fail(true);
      });
    return () => ctrl.abort();
  }, [retry]);
  return (
    <div className="transfer">
      <PageTitle
        title="Transfer"
        description="Mirage · One previously reviewed HLTV validation match"
      >
        <div className="rate-switch">
          <button type="button" aria-pressed={!inference} onClick={() => showInference(false)}>
            Sampling rate
          </button>
          <button type="button" aria-pressed={inference} onClick={() => showInference(true)}>
            CPU inference
          </button>
        </div>
      </PageTitle>
      {inference ? (
        <Inference />
      ) : failed ? (
        <div className="notice" role="alert">
          Could not verify the private report. Check the source permissions and recorded model.
          <button
            type="button"
            onClick={() => {
              fail(false);
              again(retry + 1);
            }}
          >
            Retry
          </button>
        </div>
      ) : data === undefined ? (
        <p role="status">Verifying private evidence…</p>
      ) : data ? (
        <Results data={data} />
      ) : (
        <section className="panel pad">
          <h2>No comparison yet</h2>
          <p>Run the offline transfer check with a verified HLTV team checkpoint.</p>
        </section>
      )}
      <section className="rate-limits">
        <h2>
          <LockKeyhole size={16} /> Independent evaluation is blocked
        </h2>
        <p>
          Level 12 requires team qualification and fresh layouts. The reviewed video has no
          verified clock alignment with the demo. Simulation uses different coordinates and
          actions. The test match remains closed.
        </p>
      </section>
    </div>
  );
}
