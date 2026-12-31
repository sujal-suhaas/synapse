import { useEffect, useState } from "react";
import { ask } from "../connection";

const titles = {
  tiny: "Tiny CNN",
  mobile: "MobileNetV3 Small style",
  residual: "ResNet18 style",
};
type Name = keyof typeof titles;
type Study = {
  encoder: Name;
  width: number;
  correct: number;
  cache_bytes: number;
  validation: {
    name: Name;
    width: number;
    correct: number;
    p50_ms: number;
    p95_ms: number;
    pre_ms: number;
    peak_gpu: number;
  }[];
  probes: Record<string, number>;
};
const probes = {
  time: "Time only",
  structured: "Time + camera yaw",
  visual: "Vision",
  fusion: "Vision + time + yaw",
  missing: "Fusion without pixels",
  skip: "Vision at half rate",
};

export function VisionResults() {
  const [data, load] = useState<Study | null>();
  const [error, fail] = useState(false);
  const [width, choose] = useState(160);
  useEffect(() => {
    const controller = new AbortController();
    ask<Study | null>("/vision/study", {
      signal: AbortSignal.any([controller.signal, AbortSignal.timeout(8000)]),
    })
      .then((value) => {
        if (!controller.signal.aborted) {
          load(value);
          if (value) choose(value.width);
        }
      })
      .catch(() => {
        if (!controller.signal.aborted) fail(true);
      });
    return () => controller.abort();
  }, []);
  return (
    <section className="panel pad practice-study">
      <h2>Generated benchmark</h2>
      <p>
        Separate from your practice view. Models predict which side of the lane contains the
        beacon.
      </p>
      {error ? (
        <p role="alert">
          Study unavailable. Check the results and restart the current console when idle.
        </p>
      ) : data === undefined ? (
        <p>Checking local measurements…</p>
      ) : !data ? (
        <p>No complete GPU comparison on this device.</p>
      ) : (
        <>
          <div className="practice-heading">
            <h3>Validation · 128 frames</h3>
            <select
              aria-label="Validation resolution"
              value={width}
              onChange={(e) => choose(Number(e.target.value))}
            >
              {[160, 224, 320, 416].map((w) => (
                <option key={w} value={w}>
                  {w} × {(w * 9) / 16}
                </option>
              ))}
            </select>
          </div>
          <div className="encoder-rows">
            {data.validation
              .filter((r) => r.width === width)
              .map((row) => (
                <div key={row.name}>
                  <strong>{titles[row.name]}</strong>
                  <span>{row.correct}/128 correct</span>
                  <span>
                    {row.p50_ms.toFixed(2)} ms median · {row.p95_ms.toFixed(2)} ms p95
                  </span>
                  <span>
                    {row.pre_ms.toFixed(2)} ms preprocessing ·{" "}
                    {(row.peak_gpu / 1048576).toFixed(1)} MiB peak GPU
                  </span>
                </div>
              ))}
          </div>
          <h3>Held-out sessions</h3>
          <p>
            {titles[data.encoder]} at {data.width} × {(data.width * 9) / 16} scored {data.correct}
            /128. The frozen feature cache occupied {data.cache_bytes.toLocaleString()} bytes.
          </p>
          <div className="probe-list">
            {Object.entries(probes).map(([key, name]) => (
              <div key={key}>
                <span>{name}</span>
                <meter min={0} max={128} value={data.probes[key]} aria-label={name} />
                <strong>{data.probes[key]}/128</strong>
              </div>
            ))}
          </div>
          <p>
            Four generated sessions from two route families. These scores measure a simple visual
            task. No personal or gameplay footage was used.
          </p>
        </>
      )}
    </section>
  );
}
