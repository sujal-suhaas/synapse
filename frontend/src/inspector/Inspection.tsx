import { useState } from "react";
import type { Run } from "../training/Learning";
import { bytes } from "../model";

const explain: Record<string, string> = {
  Flatten: "Join 32 frames in time order. This adds no weights.",
  Linear:
    "Multiply by learned weights and add a bias. The last projection predicts horizontal displacement.",
  SiLU: "Apply a smooth nonlinear gate to each value.",
  LayerNorm: "Normalize across the feature width of one slot.",
  GRU: "Update a 128-value hidden state at each slot. Each independent window starts fresh. Only the final state goes to the head.",
  Dropout: "Randomly mask values during training. Evaluation passes them through unchanged.",
};
export function Inspection({ run }: { run: Run }) {
  const [selected, pick] = useState(0);
  const layer = run.layers[selected] ?? run.layers[0];
  if (!layer) return <section className="panel pad">No recorded forward pass yet.</section>;
  const total = run.layers.reduce((n, v) => n + v.count, 0);
  return (
    <div className="study">
      <section className="panel pad">
        <h2>Forward pass</h2>
        <p>
          {total.toLocaleString("en-US")} parameters · {bytes(total * 4)} of FP32 weights
        </p>
        {run.layers.map((l, i) => (
          <button
            type="button"
            key={String(i) + l.kind}
            className="run-row"
            aria-pressed={layer === l}
            onClick={() => pick(i)}
          >
            {i + 1} · {l.kind}
            <small>
              {l.input.join(" × ")} → {l.output.join(" × ")}
            </small>
          </button>
        ))}
      </section>
      <section className="panel pad">
        <h2>{layer.kind}</h2>
        <p>{explain[layer.kind]}</p>
        <div className="plan">
          {layer.count.toLocaleString("en-US")} parameters ·{" "}
          {((100 * layer.count) / total).toFixed(2)}% of network
        </div>
        <h3>Activation sample · {run.best ? `best epoch ${run.bestEpoch}` : "initial pass"}</h3>
        {layer.sample ? (
          <p>
            {layer.sample.count} values · min {layer.sample.min.toFixed(3)} · mean{" "}
            {layer.sample.mean.toFixed(3)} · max {layer.sample.max.toFixed(3)}
          </p>
        ) : (
          <p>No sample recorded. Enable layer sampling in the advanced draft.</p>
        )}
        <p>
          Initial inspection took {run.inspectionMs?.toFixed(2)} ms. Weight size excludes
          activations and optimizer state. Samples cannot establish player intent.
        </p>
        <h3>Gradient norm</h3>
        <p>
          {run.norm == null
            ? "No completed update recorded."
            : `${run.norm.toFixed(4)} across all weights after clipping on the latest recorded update.`}{" "}
          Per-layer gradients are not retained.
        </p>
        <h3>Input channels</h3>
        <p>{run.channels.join(" · ")}</p>
        <p>
          In the pilot, position and velocity are standardized. The two final channels flag known
          observations. B is the number of windows.
        </p>
        <a href="/training">Configure a new architecture</a>
      </section>
    </div>
  );
}
