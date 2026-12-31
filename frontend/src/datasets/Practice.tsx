import { useEffect, useRef, useState } from "react";
import { CircleStop, ScanEye, ShieldCheck } from "lucide-react";
import { VisionResults } from "./VisionResults";
import "./practice.css";

type Phase = "Preview" | "Recording" | "Review" | "Stopped" | "Withdrawn";
type Sample = { plane: ImageData; time: number; tick: number; label?: string };
type EventLog = { phase: Phase; utc: string; count: number };
type RecordBook = {
  id: string;
  source: HTMLCanvasElement;
  labels: boolean;
  frames: Sample[];
  events: EventLog[];
  active: boolean;
};
const width = 160,
  height = 90,
  interval = 125,
  limit = 32;

// Construct an allowlisted image from scratch. Never read pixels from the document.
export function signal(tick: number): ImageData {
  const plane = new ImageData(width, height);
  const x = 80 + (Math.floor(tick / 4) % 2 ? 1 : -1) * (18 + ((tick * 7) % 34));
  const y = 32 + ((tick * 5) % 20);
  const sky = tick % 2 ? 35 : 70;
  for (let j = 0; j < height; j++) {
    for (let i = 0; i < width; i++) {
      const pixel = (j * width + i) * 4;
      let shade = j < 45 ? sky + Math.floor(j / 2) : sky / 2 + j - 45;
      if (j >= 45 && (Math.abs(i - 80) === j - 45 || Math.abs(i - 80) === 2 * (j - 45)))
        shade = sky + 80;
      if (Math.abs(i - x) <= 6 && Math.abs(j - y) <= 8 && (tick % 4 < 2 || i >= x))
        shade = Math.abs(i - x) + Math.abs(j - y) < 9 ? (tick % 2 ? 170 : 248) : sky;
      plane.data.set([shade, shade, shade, 255], pixel);
    }
  }
  return plane;
}

function event(book: RecordBook, phase: Phase) {
  book.events.push({ phase, utc: new Date().toISOString(), count: book.frames.length });
}

function discard(book: RecordBook, phase: Phase) {
  book.active = false;
  event(book, phase);
  for (const f of book.frames) f.plane.data.fill(0);
  book.frames.length = 0;
}

export function Practice({ online }: { online: boolean }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const book = useRef<RecordBook | null>(null);
  const animation = useRef(0);
  const [consent, allow] = useState(false);
  const [labels, annotate] = useState(false);
  const [phase, show] = useState<Phase>("Preview");
  const [count, tally] = useState(0);
  const [detail, report] = useState("");
  const [cursor, seek] = useState(0);
  const active = phase === "Recording";
  const reviewing = phase === "Review";
  const valid = useRef(online);
  valid.current = online;

  function finish(action: "review" | "withdraw" | "unsafe", elapsedSlots?: number) {
    const clip = book.current;
    if (!clip) return;
    cancelAnimationFrame(animation.current);
    clip.active = false;
    allow(false);
    annotate(false);
    if (
      action === "review" &&
      clip.frames.length &&
      valid.current &&
      document.hasFocus() &&
      !document.hidden &&
      canvas.current === clip.source &&
      clip.source.isConnected
    ) {
      event(clip, "Review");
      seek(0);
      show("Review");
      const last = clip.frames.at(-1);
      const gap = (elapsedSlots ?? (last?.tick ?? 0) + 1) - clip.frames.length;
      report(`${clip.frames.length} frames · ${gap} missed slots · In memory only`);
      return;
    }
    const next = action === "withdraw" ? "Withdrawn" : "Stopped";
    discard(clip, next);
    show(next);
    tally(0);
    report(
      action === "withdraw"
        ? "Consent withdrawn. Frames and labels cleared."
        : "Source or focus lost. Frames cleared. Start again to continue.",
    );
    canvas.current?.getContext("2d")?.putImageData(signal(0), 0, 0);
  }

  useEffect(() => {
    const target = canvas.current;
    target?.getContext("2d")?.putImageData(signal(0), 0, 0);
    const stop = () => {
      const clip = book.current;
      if (!clip?.active) return;
      cancelAnimationFrame(animation.current);
      discard(clip, "Stopped");
      show("Stopped");
      allow(false);
      annotate(false);
      tally(0);
      report("Source or focus lost. Frames cleared. Start again to continue.");
      target?.getContext("2d")?.putImageData(signal(0), 0, 0);
    };
    const hide = () => {
      if (document.hidden) stop();
    };
    window.addEventListener("blur", stop);
    document.addEventListener("visibilitychange", hide);
    window.addEventListener("pagehide", stop);
    const watcher = new MutationObserver(() => {
      if (!target?.isConnected || target.width !== width || target.height !== height) stop();
    });
    if (target?.parentNode) {
      watcher.observe(target.parentNode, { childList: true });
      watcher.observe(target, { attributes: true, attributeFilter: ["width", "height"] });
    }
    return () => {
      window.removeEventListener("blur", stop);
      document.removeEventListener("visibilitychange", hide);
      window.removeEventListener("pagehide", stop);
      watcher.disconnect();
      cancelAnimationFrame(animation.current);
      if (book.current) discard(book.current, "Stopped");
      target?.getContext("2d")?.clearRect(0, 0, width, height);
    };
  }, []);
  useEffect(() => {
    const f = book.current?.frames[cursor];
    if (reviewing && f) canvas.current?.getContext("2d")?.putImageData(f.plane, 0, 0);
  }, [reviewing, cursor]);
  function start() {
    const source = canvas.current;
    const context = source?.getContext("2d");
    if (
      !source?.isConnected ||
      !context ||
      !consent ||
      !online ||
      active ||
      reviewing ||
      !document.hasFocus() ||
      document.hidden ||
      source.width !== width ||
      source.height !== height
    ) {
      report("Focus this practice view and confirm its scope before starting.");
      return;
    }
    const clip: RecordBook = {
      source,
      id: crypto.randomUUID(),
      frames: [],
      events: [],
      labels,
      active: true,
    };
    event(clip, "Recording");
    book.current = clip;
    tally(0);
    show("Recording");
    report("Only the generated practice view is being recorded.");
    const origin = performance.now();
    let previous = -1;
    function draw() {
      if (!clip.active || book.current !== clip) return;
      if (
        !context ||
        !source ||
        !valid.current ||
        document.hidden ||
        !document.hasFocus() ||
        canvas.current !== source ||
        !source.isConnected ||
        source.width !== width ||
        source.height !== height ||
        context.isContextLost()
      ) {
        finish("unsafe");
        return;
      }
      const time = performance.now() - origin;
      const tick = Math.floor(time / interval);
      if (tick >= limit) {
        finish("review", limit);
        return;
      }
      if (tick !== previous) {
        const plane = signal(tick);
        context.putImageData(plane, 0, 0);
        clip.frames.push({
          plane,
          time,
          tick,
          label: labels ? (Math.floor(tick / 4) % 2 ? "Right" : "Left") : undefined,
        });
        tally(clip.frames.length);
        previous = tick;
      }
      animation.current = requestAnimationFrame(draw);
    }
    animation.current = requestAnimationFrame(draw);
  }
  const current = book.current?.frames[cursor];
  return (
    <div className="practice">
      {active && (
        <div className="live-control">
          <strong>Recording Beacon Lane</strong>
          <button type="button" onClick={() => finish("review")}>
            <CircleStop />
            Stop now
          </button>
        </div>
      )}
      <section className="panel practice-view">
        <div className="pad practice-split">
          <div>
            <div className="practice-heading">
              <h2>
                <ScanEye /> Beacon Lane
              </h2>
              <strong role="status" data-live={active}>
                {phase}
              </strong>
            </div>
            <canvas
              width={width}
              height={height}
              ref={canvas}
              aria-label="Beacon Lane practice view"
            />
            <div className="practice-heading">
              <span>160 × 90 · 8 Hz</span>
              <span>
                {count} / {limit} frames
              </span>
            </div>
            {reviewing && (
              <>
                <input
                  aria-label="Practice frame"
                  type="range"
                  min="0"
                  max={count - 1}
                  value={cursor}
                  onChange={(e) => seek(Number(e.target.value))}
                />
                <p>
                  Frame {cursor + 1} · {current?.time.toFixed(1)} ms ·{" "}
                  {current?.label ?? "Labels off"}
                </p>
              </>
            )}
          </div>
          <div className="practice-options">
            <h2>
              <ShieldCheck /> Local practice session
            </h2>
            <p>
              Preview a generated first-person lane. Only the lane image can be recorded. Your
              screen, keystrokes, camera and audio stay outside the session.
            </p>
            <p>
              Up to four seconds. Leaving this view clears the session. Losing focus during
              recording discards it. No upload or training.
            </p>
            {!active && !reviewing && (
              <>
                <label>
                  <input
                    type="checkbox"
                    checked={labels}
                    onChange={(e) => annotate(e.target.checked)}
                  />{" "}
                  Include generated left and right labels
                </label>
                <label>
                  <input
                    type="checkbox"
                    checked={consent}
                    onChange={(e) => allow(e.target.checked)}
                  />{" "}
                  I consent to local review of this practice view
                </label>
                <button
                  className="primary"
                  type="button"
                  onClick={start}
                  disabled={!consent || !online}
                >
                  Start recording
                </button>
              </>
            )}
            {active && (
              <button type="button" className="stop-practice" onClick={() => finish("review")}>
                <CircleStop />
                Stop recording
              </button>
            )}
            {(active || reviewing) && (
              <button type="button" onClick={() => finish("withdraw")}>
                Withdraw and clear
              </button>
            )}
            {detail && <p aria-live="polite">{detail}</p>}
            {book.current && (
              <details>
                <summary>Session history</summary>
                <p>
                  Beacon Lane · {book.current.id.slice(0, 8)} ·{" "}
                  {book.current.labels ? "Generated labels" : "Unlabelled"} · Memory only
                </p>
                {book.current.events.map((e) => (
                  <p key={e.phase}>
                    {e.phase} · {e.count} frames · {new Date(e.utc).toLocaleTimeString()}
                  </p>
                ))}
              </details>
            )}
          </div>
        </div>
      </section>
      <VisionResults />
    </div>
  );
}
