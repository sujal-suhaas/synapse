"""Measure local interaction in a real production build and an isolated catalog.

The full run fills the priority list with normally paced, verified quick jobs.
Use --smoke for a short harness check only. Private traces never include session data.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import time
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path
from statistics import median
from uuid import uuid4

import psutil
from browser_support import ROOT, browser_session, navigate, server
from playwright.sync_api import Page, expect

SIZES = ((1366, 768), (1920, 1080))
MAX_SECONDS = 25 * 60

# Start the timer on delivery of a trusted keyboard event. Require the expected DOM
# change, then two frame callbacks. This is a paint opportunity, not a panel scanout.
ARM = """kind => {
  const query = s=>document.querySelector(s);
  const target = document.activeElement;
  window.feedback = new Promise(resolve=>{
    window.addEventListener("keydown",e=>{
      const t=performance.now();
      const initialCount = document.querySelectorAll("article.job").length;
      const prior = Date.parse(query(".legend time")?.dateTime);
      const changed=()=>{
        if(!e.isTrusted || e.target!==target)return false;
        if(kind==="filter"){
          const count=document.querySelectorAll("article.job").length;
          return e.key==="z" ? target.value==="z" && initialCount>0 && count===0
                             : target.value==="" && initialCount===0 && count>0;
        }
        if(kind==="focus")return document.activeElement!==target &&
          document.activeElement.matches(".filters select,.filters input");
        const next=Date.parse(query(".legend time")?.dateTime);
        return e.key==="ArrowLeft" ? next<prior : next>prior;
      };
      const test=()=>{
        if(changed())requestAnimationFrame(()=>resolve(performance.now()-t));
        else if(performance.now()-t>1200)resolve(null);
        else requestAnimationFrame(test);
      };
      requestAnimationFrame(test);
    },{capture:true,once:true});
  });
}"""

SNAPSHOT = """async () => {
 const start=performance.now();
 const r=await fetch("/api/v1/snapshot",{cache:"no-store"});
 if(!r.ok)throw Error("snapshot unavailable");
 const s=await r.json();
 const elapsed=performance.now()-start;
 return {elapsed,total:s.total,active:s.active,counts:s.counts,rows:s.jobs.length,
   running:s.jobs.find(j=>j.state==="RUNNING")?.id,
   verified:s.jobs.filter(j=>j.artifact?.status==="ready").length,
   errors:Array.from(new Set(s.jobs.filter(j=>j.preset==="quick" && j.state==="COMPLETED")
     .map(j=>j.artifact?.mean_error_mm)))};
}"""

WRITE = """async ({path,body,revision})=>{
 const session=await (await fetch("/api/v1/session")).json();
 const headers={"Content-Type":"application/json","X-Synapse-CSRF":session.csrf,"Idempotency-Key":crypto.randomUUID()};
 if(revision)headers["If-Match"]='"r'+revision+'"';
 const r=await fetch("/api/v1/"+path,{method:path==="settings"?"PATCH":"POST",headers,body:JSON.stringify(body)});
 if(!r.ok)throw Error("command refused: "+r.status);
 return (await r.json()).accepted_revision;
}"""


def stats(samples: list[float]) -> dict[str, float | int]:
    if not samples:
        return {"n": 0}
    return {
        "n": len(samples),
        "p50": round(median(samples), 3),
        "p95": round(sorted(samples)[math.ceil(0.95 * len(samples)) - 1], 3),
        "max": round(max(samples), 3),
    }


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def now() -> str:
    return datetime.now(UTC).isoformat(timespec="milliseconds")


def diagnostic(page: Page, preset: str) -> None:
    page.evaluate(WRITE, {"path": "diagnostics", "body": {"preset": preset}})


def process_rss() -> int | None:
    here = psutil.Process()
    try:
        return sum(p.memory_info().rss for p in [here, *here.children(recursive=True)])
    except psutil.Error:
        return None


class Trial:
    def __init__(self, page: Page, smoke: bool):
        self.page = page
        self.smoke = smoke
        self.started = time.perf_counter()
        self.after = 0
        self.last_event = 0
        self.last_read = 0.0
        self.latency: list[float] = []
        self.gaps = 0
        self.duplicates = 0
        self.dropped = 0
        self.rows: list[dict] = []
        self.blocks: list[dict] = []
        self.histories: list[dict] = []
        self.misses = 0
        self.completed: list[float] = []
        self.last_completion = self.started
        self.page.on("websocket", lambda ws: ws.on("framereceived", self.on_frame))

    def on_frame(self, raw: str | bytes) -> None:
        received = time.time()
        for event in json.loads(raw)["items"]:
            position = int(event["cursor"].split(".")[1])
            if position <= self.last_event:
                self.duplicates += 1
                continue
            self.gaps += position - self.last_event - 1
            self.last_event = position
            self.latency.append(
                (received - datetime.fromisoformat(event["created_at"]).timestamp()) * 1000
            )

    def guard(self, force: bool = False) -> None:
        if time.perf_counter() - self.started > MAX_SECONDS:
            raise RuntimeError("Duration exceeded")
        if not force and time.perf_counter() - self.last_read < 0.92:
            return
        self.last_read = time.perf_counter()
        update = self.page.evaluate(
            "async n=>(await fetch('/api/v1/hardware?after='+n)).json()", self.after
        )
        rss = process_rss()
        if update["reset"]:
            raise RuntimeError("Telemetry window expired")
        if update["dispatch_hold"] not in (None, "monitor_starting"):
            raise RuntimeError("The local scheduler is holding work")
        for row in update["items"]:
            self.dropped += row["sequence"] - self.after - 1
            self.after = row["sequence"]
            self.rows.append({**row, "runner_tree_rss": rss})
            if (
                row["plugged"] is not True
                or (row["ram_available_bytes"] or 0) < 4_000_000_000
                or (row["disk_free_bytes"] or 0) < 75_000_000_000
            ):
                raise RuntimeError("Insufficient host headroom or unverified power")
            if row["missing"].get("gpu_temperature_c") != "cpu_selected" and (
                row["thermal_throttle"] is not False
                or row["power_brake"] is not False
                or row["gpu_temperature_c"] is None
                or row["gpu_temperature_c"] >= 75
            ):
                raise RuntimeError("GPU thermal or power guard")
        if not self.rows:
            if time.perf_counter() - self.started > 12:
                raise RuntimeError("Sensor startup timeout")
            return
        if update["stale"] or rss is not None and rss >= 16_000_000_000:
            raise RuntimeError("Stale telemetry or memory guard")

    def fill(self) -> None:
        self.page.evaluate(
            WRITE, {"path": "settings", "body": {"sample_seconds": 1}, "revision": 1}
        )
        while not self.rows:
            self.guard(True)
            self.page.wait_for_timeout(200)
        target = 0 if self.smoke else 50
        sent = done = 0
        self.last_completion = time.perf_counter()
        while done < target:
            self.guard()
            snap = self.page.evaluate(SNAPSHOT)
            if (
                snap["total"] != sent
                or snap["counts"].get("FAILED", 0)
                or snap["counts"].get("INTERRUPTED", 0)
            ):
                raise RuntimeError("Unexpected diagnostic history")
            count = snap["counts"].get("COMPLETED", 0)
            elapsed = time.perf_counter() - self.last_completion
            if elapsed > 40:
                raise RuntimeError("Quick job stalled")
            if count > done:
                if (
                    count != done + 1
                    or snap["verified"] != count
                    or len(snap["errors"]) != 1
                    or snap["errors"][0] is None
                    or not math.isfinite(snap["errors"][0])
                ):
                    raise RuntimeError("Result verification failed")
                self.last_completion = time.perf_counter()
                self.completed.append(elapsed)
                done = count
                if done == 1 or done % 10 == 0:
                    print("verified", done, "jobs, samples", self.after, flush=True)
            while sent < min(target, done + 3):
                diagnostic(self.page, "quick")
                sent += 1
            self.page.wait_for_timeout(550)

    def operate(self, kind: str, n: int) -> list[float]:
        if kind != "snapshot":
            control = self.page.locator(".scrubber" if kind == "timeline" else ".filters input")
            control.focus()
        results = []
        for index in range(n):
            self.guard()
            if kind == "snapshot":
                sample = self.page.evaluate(SNAPSHOT)
                if not sample.get("running"):
                    raise RuntimeError("Worker inactive during snapshot test")
                value = sample["elapsed"]
            else:
                self.page.evaluate(ARM, kind)
                key = {
                    "timeline": ("ArrowLeft", "ArrowRight"),
                    "focus": ("Tab", "Shift+Tab"),
                    "filter": ("z", "Backspace"),
                }[kind][index % 2]
                self.page.keyboard.press(key)
                value = self.page.evaluate("()=>window.feedback")
            if value is None or not math.isfinite(value):
                self.misses += 1
                raise RuntimeError("Missing visual confirmation")
            results.append(value)
        return results

    def measure(self, width: int, height: int) -> None:
        page = self.page
        page.set_viewport_size({"width": width, "height": height})
        navigate(page, "Jobs")
        diagnostic(page, "extended")
        expect(page.locator('article.job [data-state="RUNNING"]')).to_have_count(1, timeout=15000)
        if not self.smoke:
            expect(page.locator("article.job")).to_have_count(50)
        visible = page.locator("article.job").count()
        active = page.evaluate(SNAPSHOT)["running"]
        for kind in ("filter", "focus", "snapshot", "timeline"):
            if kind == "timeline":
                navigate(page, "Hardware")
                page.get_by_role("button", name="5 min", exact=True).click()
                expect(page.locator(".scrubber")).to_be_visible(timeout=12000)
                points = int(page.locator(".scrubber").get_attribute("max")) + 1
                if not self.smoke and points < 286:
                    raise RuntimeError("Timeline is not dense")
                self.histories.append(
                    {"width": width, "height": height, "jobs": visible, "points": points}
                )
            self.operate(kind, 2 if self.smoke else 10)
            samples = []
            for block in range(1 if self.smoke else 5):
                before = page.evaluate(SNAPSHOT)
                values = self.operate(kind, 4 if self.smoke else 30)
                after = page.evaluate(SNAPSHOT)
                if before.get("running") != active or after.get("running") != active:
                    raise RuntimeError("Job changed during a block")
                self.blocks.append(
                    {
                        "width": width,
                        "height": height,
                        "kind": kind,
                        "block": block + 1,
                        "ms": values,
                    }
                )
                samples.extend(values)
            print(width, kind, stats(samples), flush=True)
        view = page.evaluate(
            "async ()=> (await (await fetch('/api/v1/snapshot')).json()).jobs.find(j=>j.state==='RUNNING')"
        )
        page.evaluate(
            WRITE,
            {
                "path": f"jobs/{active}/commands",
                "revision": view["revision"],
                "body": {"action": "stop"},
            },
        )
        until = time.perf_counter() + 12
        while page.evaluate(SNAPSHOT)["active"] > 0:
            self.guard()
            if time.perf_counter() > until:
                raise RuntimeError("Stop timeout")
            page.wait_for_timeout(200)
        page.wait_for_timeout(400)

    def report(self) -> dict:
        return {
            "elapsed_s": round(time.perf_counter() - self.started, 3),
            "last_event": self.last_event,
            "event_ms": stats(self.latency),
            "event_gaps": self.gaps,
            "event_duplicates": self.duplicates,
            "dropped_readings": self.dropped,
            "samples": len(self.rows),
            "misses": self.misses,
            "quick_jobs": len(self.completed),
        }


def main() -> None:
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--smoke", action="store_true")
    smoke = args.parse_args().smoke
    identity = uuid4().hex
    meta = {
        "id": identity,
        "started": now(),
        "smoke": smoke,
        "python": platform.python_version(),
        "playwright": version("playwright"),
        "psutil": version("psutil"),
        "locks": [digest(ROOT / file) for file in ("uv.lock", "frontend/package-lock.json")],
        "client": {
            p.suffix: digest(p)
            for p in (ROOT / "frontend/dist/assets").glob("index-*")
            if p.suffix in {".js", ".css"}
        },
        "driver_sha256": digest(Path(__file__)),
    }
    print("Private trial", identity, meta["started"], flush=True)
    trace = ROOT / ".runtime/diagnostics/console"
    partial = trace / ("latency-" + identity + ".partial")
    complete = partial.with_suffix(".json")
    cold = time.perf_counter()
    with server(timed=True) as local, browser_session(local) as context:
        page = context.new_page()
        trial = Trial(page, smoke)
        try:
            local.pair(page)
            meta["cold_ms"] = round((time.perf_counter() - cold) * 1000, 3)
            meta["base_revision"] = page.evaluate(
                "async ()=>(await (await fetch('/api/v1/project')).json()).revisions[0]??null"
            )
            meta["chromium"] = context.browser.version if context.browser else None
            meta["stage"] = "history"
            trial.fill()
            meta["mean_error_mm"] = page.evaluate(SNAPSHOT)["errors"]
            for size in SIZES:
                meta["stage"] = str(size[0])
                trial.measure(*size)
            trial.guard(True)
            target = page.evaluate(
                "async ()=>(await (await fetch('/api/v1/snapshot')).json()).event_cursor.split('.')[1]"
            )
            meta["event_cursor"] = int(target)
            if int(target) != trial.last_event or trial.dropped or trial.gaps or trial.duplicates:
                raise RuntimeError("Event cursor or telemetry discontinuity")
            meta["stage"] = "complete"
            meta["passed"] = True
        finally:
            report = trial.report()
            print("Trial summary", report, flush=True)
            payload = {
                "meta": meta,
                "summary": report,
                "frames": trial.rows,
                "blocks": trial.blocks,
                "histories": trial.histories,
                "event_ms": trial.latency,
                "completion_s": trial.completed,
            }
            with partial.open("x", encoding="utf8") as output:
                json.dump(payload, output, allow_nan=False)
    # Publish a trace for review only after browser and service teardown both passed.
    if complete.exists() or partial.resolve().parent != trace or complete.resolve().parent != trace:
        raise RuntimeError("Unexpected timing output location")
    partial.rename(complete)


if __name__ == "__main__":
    main()
