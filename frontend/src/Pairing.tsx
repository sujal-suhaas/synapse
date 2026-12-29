import { useEffect, useRef, useState } from "react";
import { ArrowRight, KeyRound, LockKeyhole, Monitor, RefreshCw, ShieldCheck } from "lucide-react";
import type { ConsoleState } from "./connection";

export function Brand() {
  return (
    <span className="brand">
      <img src="/mark.svg" width="32" height="32" alt="" />
      SYNAPSE
    </span>
  );
}

// The interlocking curves are a decorative identity, independent of sensor data.
function Knot() {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const canvas = ref.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    const draw = () => {
      const size = Math.max(1, canvas.clientWidth);
      const ratio = Math.min(devicePixelRatio || 1, 2);
      canvas.width = size * ratio;
      canvas.height = size * ratio;
      const s = canvas.width / 600;
      ctx.setTransform(s, 0, 0, s, s * 300, s * 300);
      const points: [number, number, number, number][] = [];
      const { PI, sin, cos } = Math;
      for (let ring = 0; ring < 38; ring++) {
        const a = (ring / 38) * PI * 2;
        for (let i = 0; i < 440; i++) {
          const t = (i * PI) / 220;
          const r = 77 + 25 * cos(3 * t + a);
          const x = r * (sin(t) + 1.93 * sin(2 * t));
          const y = r * (cos(t) - 1.93 * cos(2 * t));
          const z = -sin(3 * t) * 93 + 30 * sin(a + 3 * t);
          const p = x * 0.875 - y * 0.483;
          const q = (x * 0.483 + y * 0.875) * 0.82 + z * 0.57;
          points.push([p, q, z * 0.82 - y * 0.57, i]);
        }
      }
      points.sort((a, b) => a[2] - b[2]);
      for (const [x, y, z, i] of points) {
        const strength = Math.max(0.1, Math.min(1, (z + 205) / 400));
        const diameter = 0.4 + strength ** 2 * 2.2 + (i % 55 === 0 ? 1.25 : 0);
        ctx.fillStyle = `rgba(${Math.round(35 + strength ** 4 * 168)},${Math.round(106 + strength * 134)},${Math.round(140 + strength * 114)},${0.32 + strength * 0.67})`;
        ctx.beginPath();
        ctx.arc(x, y, diameter / 2, 0, PI * 2);
        ctx.fill();
      }
    };
    const observer = new ResizeObserver(draw);
    observer.observe(canvas);
    return () => observer.disconnect();
  }, []);
  return (
    <div aria-hidden="true">
      <canvas ref={ref} className="knot" />
    </div>
  );
}

export function Pairing({ service }: { service: ConsoleState }) {
  const [code, setCode] = useState("");
  const { state, error, pending, pair, reconnect } = service;
  const input = useRef<HTMLInputElement>(null);
  return (
    <main className="welcome">
      <div className="identity">
        <Brand />
        <Knot />
        <span className="local-label">
          <Monitor size={17} /> Offline movement research
        </span>
      </div>
      <div className="pair-panel">
        <div className="pair-inner">
          <div className="key">
            <KeyRound size={24} />
          </div>
          <h1>Connect to your workspace</h1>
          <p>Enter the one-time code shown in the SYNAPSE terminal on this computer.</p>
          {state === "unpaired" ? (
            <form
              onSubmit={async (e) => {
                e.preventDefault();
                if (!pending && code.length === 12) {
                  await pair(code);
                  setCode("");
                  input.current?.focus();
                }
              }}
            >
              <label htmlFor="code">Pairing code</label>
              <input
                ref={input}
                className="pair-code"
                id="code"
                autoComplete="off"
                type="password"
                placeholder="12 characters"
                maxLength={12}
                aria-describedby="pair-hint"
                spellCheck={false}
                required
                pattern="[0-9a-f]{12}"
                value={code}
                onChange={(e) => setCode(e.target.value.trim().toLowerCase())}
              />
              <button className="primary" type="submit" disabled={code.length !== 12 || pending}>
                {pending ? "Connecting…" : "Connect"}
                <ArrowRight size={17} />
              </button>
              <div className="hint" id="pair-hint">
                The code expires in five minutes. Press Enter in the terminal for a new one.
              </div>
            </form>
          ) : state === "retrying" ? (
            <button className="primary" type="button" onClick={reconnect}>
              <RefreshCw size={16} />
              Reconnect
            </button>
          ) : (
            <p role="status">Checking local session…</p>
          )}
          {error && (
            <p className="error" role="alert">
              {error}
            </p>
          )}
          <div className="pair-note">
            <ShieldCheck size={17} />
            Local access only
            <LockKeyhole size={14} />
            One-hour session
          </div>
        </div>
      </div>
    </main>
  );
}
