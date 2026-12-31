import { useEffect, useState } from "react";
import { ask } from "../connection";

type Row = {
  model: "shared" | "team";
  rate: number;
  batch: number;
  reference_us: number;
  folded_us: number;
  reference_p95_us: number;
  folded_p95_us: number;
  full_error: number;
  max_error: number;
  setup_us: number;
};
type Study = {
  study: { rows: Row[]; windows: number; peak_bytes: number; seconds: number };
  repeats: number;
  retained: boolean;
};

function Timings({ data }: { data: Study }) {
  const [batch, choose] = useState(1);
  const [tail, toggle] = useState(false);
  const rows = data.study.rows.filter((r) => r.batch === batch);
  const times = rows.map((r) => ({
    ...r,
    before: tail ? r.reference_p95_us : r.reference_us,
    after: tail ? r.folded_p95_us : r.folded_us,
  }));
  const limit = Math.max(...times.flatMap((r) => [r.before, r.after]));
  const drift = Math.max(...data.study.rows.flatMap((r) => [r.full_error, r.max_error]));
  return (
    <>
      <div className="rate-head">
        <div>
          <h2>CPU prediction time</h2>
          <p>
            Same frozen models and inputs. The optimized path applies normalization once to the
            weights.
          </p>
        </div>
        <div className="rate-switch">
          <select aria-label="Batch size" value={batch} onChange={(e) => choose(+e.target.value)}>
            <option value="1">1 window</option>
            <option value="256">256 windows</option>
          </select>
          <select
            aria-label="Latency statistic"
            value={tail ? "p95" : "median"}
            onChange={(e) => toggle(e.target.value === "p95")}
          >
            <option value="median">Median</option>
            <option value="p95">95th percentile</option>
          </select>
        </div>
      </div>
      <section className="panel pad cpu-chart">
        <div className="cpu-key">
          <span>Original</span>
          <span>Optimized</span>
          <small>Microseconds per batch · Lower is better</small>
        </div>
        <div aria-live="polite">
          {times.map((r) => (
            <div key={r.model + r.rate} className="cpu-row">
              <div>
                {r.model === "team" ? "With teammates" : "Self only"} · {r.rate} Hz
              </div>
              <div className="cpu-bars">
                <div>
                  <i style={{ width: `${(100 * r.before) / limit}%` }} />
                  <span>Original</span>
                  {r.before.toFixed(2)} µs
                </div>
                <div>
                  <i style={{ width: `${(100 * r.after) / limit}%` }} />
                  <span>Optimized</span>
                  {r.after.toFixed(2)} µs
                </div>
              </div>
              <strong>{(r.before / r.after).toFixed(2)}×</strong>
            </div>
          ))}
        </div>
        <p>
          Each pair uses {data.repeats} timed calls per path after warmup. Timing covers
          prediction only, with arrays already in memory.
        </p>
      </section>
      <div className="rate-layout">
        <section className="panel pad">
          <h2>Prediction accuracy</h2>
          <p>
            Both clocks used the same {data.study.windows.toLocaleString()} player windows. The
            largest coordinate difference was {drift.toExponential(2)} world units across all
            checks.
          </p>
          <p>The original checkpoints are unchanged.</p>
        </section>
        <section className="panel pad">
          <h2>{data.retained ? "Met the timing targets" : "Missed a timing target"}</h2>
          <p>
            All eight comparisons must reach 1.10× median speedup with at most 5% higher 95th
            percentile latency. This check applies to the latest local run.
          </p>
          <p>
            Full run · {data.study.seconds.toFixed(2)} s ·{" "}
            {(data.study.peak_bytes / 1048576).toFixed(1)} MiB sampled peak in the parent process.
          </p>
        </section>
      </div>
    </>
  );
}

export function Inference() {
  const [data, set] = useState<Study | null>();
  const [failed, fail] = useState(false);
  const [retry, again] = useState(0);
  useEffect(() => {
    const ctrl = new AbortController();
    ask<Study | null>("/inference", {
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
  if (failed)
    return (
      <div role="alert" className="notice">
        Could not verify the timings or the parent comparison.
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
    );
  if (data === undefined) return <p role="status">Verifying saved timings…</p>;
  if (!data)
    return (
      <section className="panel pad">
        <h2>No CPU timings yet</h2>
        <p>Run the private inference benchmark after verifying the transfer report.</p>
      </section>
    );
  return <Timings data={data} />;
}
