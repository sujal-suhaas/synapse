import { useEffect, useState } from "react";
import { ApiError, ask, message } from "../connection";

type Triple = [number, number, number];
type Errors = { hz8: Triple; hz4: Triple };
type Match = Errors & { label: string; rounds: number; windows: number; pairs: number };
type Cohort = Errors & {
  matches: Match[];
  gain_interval: [number, number];
  seconds: number;
  sampled_bytes: number;
};
type Panel = { familiar: number; wins: number; passed: boolean };

function useReport<T>(path: string) {
  const [data, set] = useState<T | null>();
  const [failed, fail] = useState("");
  const [attempt, retry] = useState(0);
  useEffect(() => {
    const ctrl = new AbortController();
    ask<T | null>(path, {
      signal: AbortSignal.any([ctrl.signal, AbortSignal.timeout(attempt ? 20000 : 15000)]),
    })
      .then((value) => {
        if (!ctrl.signal.aborted) set(value);
      })
      .catch((error) => {
        if (!ctrl.signal.aborted)
          fail(
            error instanceof ApiError && error.status === 404
              ? "The console is running an older version. Restart the idle SYNAPSE console and pair again to load the new Transfer results."
              : message(error),
          );
      });
    return () => ctrl.abort();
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

const arms = ["Constant velocity", "Self only", "With teammates"];

function Comparison({ data }: { data: Cohort }) {
  const [selected, choose] = useState(-1);
  const [rate, change] = useState<"hz8" | "hz4">("hz8");
  const { matches } = data;
  const row = matches[selected];
  const scores = row ?? data;
  const sum = (key: "rounds" | "windows" | "pairs") =>
    matches.reduce((total, m) => total + m[key], 0);
  const gain = data.hz8[0] - data.hz8[2];
  const wins = matches.filter((m) => m.hz8[0] > m.hz8[2]).length;
  return (
    <>
      <div className="rate-head">
        <div>
          <h2>Independent Mirage matches</h2>
          <p>
            {matches.length} demos · {sum("rounds")} rounds · {sum("windows").toLocaleString()}{" "}
            matched forecasts
          </p>
        </div>
        <div className="rate-switch">
          <button type="button" aria-pressed={rate === "hz8"} onClick={() => change("hz8")}>
            8 Hz
          </button>
          <button type="button" aria-pressed={rate === "hz4"} onClick={() => change("hz4")}>
            4 Hz
          </button>
        </div>
      </div>
      <div className="rate-layout">
        <section className="panel pad">
          <div className="match-heading">
            <h2>Match</h2>
            <small>Teammate error · {rate === "hz8" ? "8" : "4"} Hz</small>
          </div>
          {[
            { ...data, label: "All matches", windows: sum("windows"), rounds: sum("rounds") },
            ...matches,
          ].map((item, i) => (
            <button
              className="match-pick"
              type="button"
              key={item.label}
              aria-pressed={selected === i - 1}
              onClick={() => choose(i - 1)}
            >
              <span>
                {item.label}
                <small>
                  {item.rounds} rounds · {item.windows.toLocaleString()} windows
                </small>
              </span>
              <strong>{item[rate][2].toFixed(3)}</strong>
            </button>
          ))}
        </section>
        <section className="panel pad" aria-live="polite">
          <h2>{row?.label ?? "Equal-match average"}</h2>
          <p>
            {row ? `${row.rounds} rounds` : "Each match counts equally"} ·{" "}
            {(row?.pairs ?? sum("pairs")).toLocaleString()} 2v2 player windows
          </p>
          <table className="match-errors" aria-label="Mean position error">
            <thead>
              <tr>
                <th>Model</th>
                <th>8 Hz</th>
                <th>4 Hz</th>
              </tr>
            </thead>
            <tbody>
              {([0, 1, 2] as const).map((i) => (
                <tr key={arms[i]}>
                  <th scope="row">{arms[i]}</th>
                  <td>{scores.hz8[i].toFixed(3)}</td>
                  <td>{scores.hz4[i].toFixed(3)}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p>Mean position error 0.5 seconds ahead in world units. Lower is better.</p>
          <div className="rate-finding">
            {row ? (
              <>
                At {rate === "hz8" ? "8" : "4"} Hz, the teammate model differed from constant
                velocity by <strong>{(scores[rate][2] - scores[rate][0]).toFixed(3)}</strong>{" "}
                units. Negative means lower error.
              </>
            ) : (
              <>
                At 8 Hz, the teammate model beat constant velocity in{" "}
                <strong>
                  {wins} of {matches.length} matches
                </strong>
                . Average gain {gain.toFixed(3)} units, with a 95% interval from{" "}
                {data.gain_interval[0].toFixed(3)} to {data.gain_interval[1].toFixed(3)}.
              </>
            )}
          </div>
        </section>
      </div>
      <details className="panel pad">
        <summary>Recorded study methods and resources</summary>
        <p>
          Both sampling rates use the same forecast times and frozen models. Intervals resample
          whole matches 10,000 times. Five matches give limited precision. These matches are
          retired from future independent tests.
        </p>
        <p>
          CPU scoring took {data.seconds.toFixed(2)} s. Sampled memory at match boundaries peaked
          at {(data.sampled_bytes / 1048576).toFixed(1)} MiB and can miss short peaks.
        </p>
      </details>
    </>
  );
}

function Simulation() {
  const { data, status } = useReport<Panel[]>("/transfer/layouts");
  return (
    <section className="panel pad layout-check">
      <h2>Offline simulator · Level 12</h2>
      {status ??
        (data ? (
          <>
            <p>
              Scripted 5v5 ·{" "}
              {data.every((p) => p.passed) ? "Both panels passed" : "Qualification incomplete"}.
              Each panel requires at least 30 wins and a drop of at most 10 percentage points.
            </p>
            {data.map((p, i) => (
              <div className="layout-result" key={i === 0 ? "first" : "second"}>
                <strong>
                  Panel {i + 1} · {p.passed ? "Passed" : "Failed"}
                </strong>
                <span>
                  Familiar {p.familiar}/50 · Unseen {p.wins}/50
                </span>
                <span>{(p.wins - p.familiar) * 2} points</span>
              </div>
            ))}
            <p>
              These are simulator wins. Recorded demos measure position error only. Earlier
              attempts missed the transfer limit.
            </p>
          </>
        ) : (
          <p>No completed layout comparison.</p>
        ))}
    </section>
  );
}

export function Independent() {
  const { data, status } = useReport<Cohort>("/transfer/independent");
  return (
    <>
      {status ?? (data ? <Comparison data={data} /> : <p>No independent matches available.</p>)}
      <Simulation />
    </>
  );
}
