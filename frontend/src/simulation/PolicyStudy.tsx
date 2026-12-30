import { useState, useEffect } from "react";
import { RefreshCw } from "lucide-react";
import { PageTitle } from "../components";
import { ask } from "../connection";

type Update = {
  episodes: number;
  captures: number;
  reward: number;
  duration: number;
  rate: number;
  policy_loss: number;
  value_loss: number;
  entropy: number;
  kl: number;
  grad: number;
  variance: number | null;
};
type Arm = {
  arm: "A" | "B" | "C";
  profile: string;
  seed: number;
  examples: number;
  steps: number;
  wins: number;
  deaths: number;
  updates: Update[];
};
type Gate = {
  wins: number[];
  bounds: [number, number][];
  reasons: string[];
  sides: number[][];
  ratios: (number | null)[];
};
type Study = { complete: boolean; arms: Arm[]; gates: Gate[] };
const levels = [
  "Destination",
  "Wall navigation",
  "Stationary target",
  "Moving target",
  "Duel",
  "Cover",
  "Resource management",
  "Objective",
];
const rules = [
  "Reach 45 of 50",
  "Reach 43 with median path at most 1.5× optimal",
  "Hold aim for one second in 43 trials",
  "Track for 70% of visible steps in 35 trials",
  "Win 30 duels",
  "Capture 33 and reduce exposure 20%",
  "Win 30 with at most 5 avoidable exhaustions",
  "Capture 33 with at least 14 per side",
];
const titles = { A: "PPO", B: "Cloning", C: "Cloning + PPO" };
const label = (a: Arm) =>
  a.profile === "full"
    ? titles[a.arm]
    : a.profile === "outcome"
      ? "Outcome only"
      : "No damage credit";
const pct = (n: number) => Math.round(100 * n) + "%";

export function PolicyStudy() {
  const [data, set] = useState<Study | null>();
  const [failed, fail] = useState(false);
  const [attempt, retry] = useState(0);
  const [pick, choose] = useState(0);
  const [step, select] = useState(3);
  useEffect(() => {
    const control = new AbortController();
    ask<Study | null>("/simulation/study", {
      cache: attempt ? "reload" : "no-store",
      signal: AbortSignal.any([control.signal, AbortSignal.timeout(10000)]),
    })
      .then((value) => {
        if (!control.signal.aborted) {
          set(value);
          fail(false);
        }
      })
      .catch(() => {
        if (!control.signal.aborted) fail(true);
      });
    return () => control.abort();
  }, [attempt]);
  const arm = data?.arms[pick] ?? data?.arms[0];
  const u = arm?.updates[step];
  const passed = data?.gates.filter((g) => !g.reasons.length).length;
  return (
    <>
      <PageTitle title="Policy study" description="Approach drill · 32 held-out episodes per run">
        <button
          type="button"
          onClick={() => {
            fail(false);
            set(undefined);
            retry(attempt + 1);
          }}
        >
          <RefreshCw aria-hidden /> Refresh
        </button>
      </PageTitle>
      {failed ? (
        <p role="alert">Study unavailable. Check the local results and refresh.</p>
      ) : data === undefined ? (
        <p role="status">Reading results…</p>
      ) : !data ? (
        <p className="panel pad">
          No local policy study. Run the CPU comparison in the project terminal, then refresh.
        </p>
      ) : (
        <>
          {!data.complete && (
            <p role="status">
              Partial study · {data.arms.length} of 11 runs recorded. Refresh after the next run.
            </p>
          )}
          <section className="policy-grid">
            <div className="panel pad">
              <h2>Held-out captures</h2>
              <p>Select a run to inspect its training updates.</p>
              {data.arms.map((a, i) => (
                <button
                  key={a.arm + a.profile + a.seed}
                  type="button"
                  className="policy-arm"
                  aria-pressed={a === arm}
                  onClick={() => {
                    choose(i);
                    select(3);
                  }}
                >
                  <span>
                    {label(a)} <small>· {a.seed}</small>
                  </span>
                  <span aria-hidden className="policy-bar">
                    <span style={{ width: pct(a.wins / 32) }} />
                  </span>
                  <strong>{a.wins}/32</strong>
                </button>
              ))}
            </div>
            {arm && (
              <div className="panel pad">
                <h2>
                  {label(arm)} · Seed {arm.seed}
                </h2>
                <p>
                  {arm.examples} demonstration steps · {arm.steps} PPO steps
                </p>
                <p>
                  Evaluation · {arm.wins} captures, {arm.deaths} defeats,{" "}
                  {32 - arm.wins - arm.deaths} timeouts
                </p>
                {u ? (
                  <>
                    <div className="study-tabs">
                      <span>Update</span>
                      {arm.updates.map((v) => (
                        <button
                          key={arm.updates.indexOf(v)}
                          type="button"
                          aria-pressed={v === u}
                          onClick={() => select(arm.updates.indexOf(v))}
                        >
                          {arm.updates.indexOf(v) + 1}
                        </button>
                      ))}
                    </div>
                    <dl>
                      {Object.entries({
                        "Training captures": u.captures + " / " + u.episodes,
                        "Mean reward": u.reward.toFixed(2) + " pts",
                        "Mean duration": u.duration.toFixed(2) + " s",
                        "Decisions / s": u.rate.toFixed(0),
                        "Policy loss": u.policy_loss.toFixed(4),
                        "Value loss": u.value_loss.toFixed(4),
                        Entropy: u.entropy.toFixed(3),
                        "Approx. KL": u.kl.toFixed(5),
                        "Gradient norm": u.grad.toFixed(3),
                        "Explained variance": u.variance?.toFixed(3) ?? "Unavailable",
                      }).map(([name, value]) => (
                        <div key={name}>
                          <dt>{name}</dt>
                          <dd>{value}</dd>
                        </div>
                      ))}
                    </dl>
                  </>
                ) : (
                  <p>
                    Cloning uses the scripted examples for 20 epochs. This run has no PPO updates.
                  </p>
                )}
              </div>
            )}
          </section>
          <section className="panel pad policy-gates">
            <h2>Curriculum · Cloning + PPO · Seed 17</h2>
            <p>
              {data.gates.length
                ? passed +
                  " of 8 levels passed. Both panels must qualify in order. Later results are diagnostic after a failed level."
                : "No panels recorded yet."}
            </p>
            {data.gates.map((gate, i) => (
              <details key={levels[i]}>
                <summary>
                  <strong>
                    {i + 1}. {levels[i]}
                  </strong>
                  <span>{gate.wins.join("/50 · ")}/50</span>
                  <span>
                    {gate.reasons.includes("prerequisite")
                      ? "Locked"
                      : gate.reasons.length
                        ? "Held"
                        : "Passed"}
                  </span>
                </summary>
                <p>
                  {rules[i]} per panel.{" "}
                  {gate.reasons.length ? "Blocked by " + gate.reasons.join(", ") + "." : ""}
                </p>
                {gate.bounds.map(([lo, hi], j) => (
                  <p key={j === 0 ? "first" : "second"}>
                    Panel {j + 1} · 95% interval {pct(lo)}–{pct(hi)} · Sides{" "}
                    {gate.sides[j]?.join("/25 and ")}/25{" "}
                    {gate.ratios[j] != null &&
                      " · " +
                        (i === 5 ? "Exposure" : "Path") +
                        " " +
                        gate.ratios[j]?.toFixed(2) +
                        "×"}
                  </p>
                ))}
              </details>
            ))}
          </section>
        </>
      )}
    </>
  );
}
