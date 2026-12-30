import { type ReactNode, useEffect, useRef, useState } from "react";
import {
  BookOpen,
  ChevronRight,
  CircleAlert,
  CircleCheck,
  Files,
  ListChecks,
  LogOut,
  Menu,
  Monitor,
  RefreshCw,
  SlidersHorizontal,
} from "lucide-react";
import { Brand } from "./Pairing";
import { Dialog, Empty, Go, PageTitle, Status } from "./components";
import type { ConsoleState } from "./connection";
import type { Snapshot } from "./model";
import { type Route, routeFor, routes } from "./navigation";

export function Sidebar({
  route,
  info,
  openHelp,
  logout,
}: {
  route: Route;
  info: Snapshot;
  openHelp: () => void;
  logout: () => void;
}) {
  return (
    <>
      <a className="brand-wrap" aria-label="SYNAPSE home" href="/">
        <Brand />
      </a>
      <nav aria-label="Workspaces">
        {["Workspace", "Evidence", "Learning", "Interaction", "Monitor", "Preferences"].map(
          (group) => {
            const links = routes.filter(
              (r) =>
                !r.phase &&
                r.group === group &&
                (group !== "Monitor" ||
                  r.path === "/project" ||
                  r.path.slice(1) in info.system.capabilities),
            );
            if (!links.length) return null;
            return (
              <div className="nav-group" key={group}>
                <p>{group}</p>
                {links.map(({ path, name, icon: Icon }) => (
                  <a
                    href={path}
                    aria-current={route.path === path ? "page" : undefined}
                    key={path}
                  >
                    <Icon aria-hidden />
                    {name}
                    {path === "/jobs" && info.active > 0 && (
                      <span className="count" aria-hidden>
                        {info.active}
                      </span>
                    )}
                    {path === "/datasets" && info.active_imports > 0 && (
                      <span className="count" aria-hidden>
                        {info.active_imports}
                      </span>
                    )}
                  </a>
                ))}
              </div>
            );
          },
        )}
      </nav>
      <div className="rail-end">
        <button type="button" onClick={openHelp}>
          <BookOpen aria-hidden />
          Guide
        </button>
        <button type="button" onClick={logout}>
          <LogOut aria-hidden />
          Sign out
        </button>
        <div className="local-row">
          <Monitor size={17} aria-hidden />
          <span>
            Local workspace<small>v{info.system.version}</small>
          </span>
        </div>
      </div>
    </>
  );
}

function useRoute() {
  const [path, setPath] = useState(location.pathname);
  useEffect(() => {
    const update = () => setPath(location.pathname);
    const click = (e: MouseEvent) => {
      if (
        e.defaultPrevented ||
        e.button !== 0 ||
        e.ctrlKey ||
        e.metaKey ||
        e.altKey ||
        e.shiftKey ||
        !(e.target instanceof Element)
      )
        return;
      const link = e.target.closest("a");
      if (!link || link.origin !== location.origin || link.hash || link.target || link.download)
        return;
      e.preventDefault();
      if (link.pathname !== location.pathname) history.pushState(null, "", link.pathname);
      update();
      window.dispatchEvent(new Event("workspace-navigation"));
    };
    document.addEventListener("click", click);
    window.addEventListener("popstate", update);
    return () => {
      document.removeEventListener("click", click);
      window.removeEventListener("popstate", update);
    };
  }, []);
  return routeFor(path);
}

export function Unavailable({ route }: { route: Route }) {
  const Icon = route.icon;
  return (
    <>
      <PageTitle title={route.name} />
      <section className="panel blocked">
        <Icon size={38} aria-hidden />
        <h2>{route.phase ? `Planned for Phase ${route.phase}` : "Workspace unavailable"}</h2>
        <p>{route.reason ?? "This service does not provide that capability."}</p>
        <div className="actions">
          <Go href="/">Back to overview</Go>
          <Go href="/project">View project</Go>
        </div>
      </section>
    </>
  );
}

export function Shell({
  service,
  info,
  notices,
  children,
}: {
  service: ConsoleState;
  info: Snapshot;
  notices?: ReactNode;
  children: (route: Route) => ReactNode;
}) {
  const route = useRoute();
  const [panel, setPanel] = useState<"menu" | "help" | "jobs" | "logout" | null>(null);
  const main = useRef<HTMLElement>(null);
  const online = service.state === "connected";
  const ready = info.system.status === "ready";
  const active = info.jobs.filter((j) => !["COMPLETED", "FAILED", "STOPPED"].includes(j.state));
  const last = info.logs.find((log) => log.kind === "job.state_changed");
  useEffect(() => {
    document.title = `${route.name} · SYNAPSE`;
    const navigate = () => {
      setPanel(null);
      requestAnimationFrame(() => {
        main.current?.focus({ preventScroll: true });
        window.scrollTo(0, 0);
      });
    };
    navigate();
    window.addEventListener("workspace-navigation", navigate);
    return () => window.removeEventListener("workspace-navigation", navigate);
  }, [route.name]);
  const sidebar = (
    <Sidebar
      route={route}
      info={info}
      openHelp={() => setPanel("help")}
      logout={() => setPanel("logout")}
    />
  );
  return (
    <div className="shell" data-compact={info.settings.compact}>
      <a className="skip" href="#main">
        Skip to workspace
      </a>
      <aside className="rail">{sidebar}</aside>
      <div className="work">
        <header className="top">
          <button
            aria-label="Open navigation"
            type="button"
            className="icon nav-toggle"
            onClick={() => setPanel("menu")}
          >
            <Menu />
          </button>
          <div className="crumb">
            <span>Command center</span>
            <ChevronRight size={14} aria-hidden />
            {route.name}
          </div>
          <div className="top-controls">
            <span role="status" className={online && ready ? "connection" : "connection warning"}>
              <span />
              {online ? (ready ? "Connected" : "Degraded") : "Reconnecting"}
            </span>
            <button
              type="button"
              className="light"
              aria-label="Open job monitor"
              onClick={() => setPanel("jobs")}
            >
              <ListChecks />
              {info.active + info.active_imports} jobs
            </button>
            <button
              type="button"
              className="icon"
              aria-label="Open guide"
              title="Workspace guide"
              onClick={() => setPanel("help")}
            >
              <BookOpen />
            </button>
          </div>
        </header>
        <div className="sr-only" aria-live="polite">
          {last?.state ? `Job ${last.job_id?.slice(0, 6)} ${last.state.toLowerCase()}` : ""}
        </div>
        <main id="main" ref={main} tabIndex={-1} className="view">
          {(!online || !ready || service.error) && (
            <div role="alert" className="notice">
              <CircleAlert size={18} />
              {service.error ||
                (!online
                  ? "The view is stale. Controls are paused until the connection returns."
                  : "Worker recovery is required. Check the launcher before continuing.")}
              <button type="button" onClick={service.reconnect}>
                <RefreshCw />
                Reconnect
              </button>
            </div>
          )}
          {notices}
          {children(route)}
        </main>
      </div>
      {panel === "menu" && (
        <Dialog title="Navigation" close={() => setPanel(null)} drawer>
          <div className="mobile-nav">{sidebar}</div>
        </Dialog>
      )}
      {panel === "jobs" && (
        <Dialog title="Job monitor" close={() => setPanel(null)} drawer>
          {info.active_imports > 0 && (
            <div className="job-brief">
              <strong>
                {info.active_imports} active {info.active_imports === 1 ? "import" : "imports"}
              </strong>
              <p>Follow progress or cancel individual files in the intake queue.</p>
              {route.path !== "/datasets" && <Go href="/datasets">Open datasets</Go>}
            </div>
          )}
          {!info.active && !info.active_imports ? (
            <Empty
              title="No active jobs"
              body="Start a motion check or confirm an import to see its progress here."
            />
          ) : (
            active.map((j) => (
              <div className="job-brief" key={j.id}>
                <Status state={j.state} />
                <strong>Motion check · {j.id.slice(0, 7)}</strong>
                <p>
                  {j.progress.completed} of {j.progress.total} blocks
                  {j.queue_position ? ` · Queue position ${j.queue_position}` : ""}
                </p>
                <progress
                  value={j.progress.completed}
                  max={j.progress.total}
                  aria-label="Completed blocks"
                />
                {j.heartbeat && (
                  <small>Last update {new Date(j.heartbeat).toLocaleTimeString()}</small>
                )}
              </div>
            ))
          )}
          <Go href="/jobs">Manage jobs</Go>
          <Go href="/training">View training separately</Go>
        </Dialog>
      )}
      {panel === "help" && (
        <Dialog title="Workspace guide" close={() => setPanel(null)} drawer>
          <div className="help">
            <h3>
              <Files />
              Import a demo
            </h3>
            <p>
              Place approved DEM or ZIP files in demos/inbox. In Datasets, register a source,
              review the permission record and preview the files. The intake queue shows each
              result. The registry groups matching copies by checksum.
            </p>
            <h3>
              <CircleCheck />
              Test the local worker
            </h3>
            <p>
              Run a motion check on generated paths. The worker compares a velocity forecast with
              eight future displacements, half a second at 16 Hz. No recordings or model weights
              are needed.
            </p>
            <h3>
              <ListChecks />
              Follow a job
            </h3>
            <p>
              One CPU job runs at a time. Close the tab and reopen it to see current progress.
              Pause waits for a saved block. Resume restarts there. Stop ends the job.
            </p>
            <h3>
              <SlidersHorizontal />
              Read the measurements
            </h3>
            <p>
              Use Hardware to compare local load at the same time. A blank reading means a sensor
              could not be read. The service leaves the system’s power and cooling controls alone.
            </p>
            <p>
              Tab moves through controls. Use arrow keys on timelines, Home and End for the
              limits, and Escape to close a dialog.
            </p>
            <Go href="/jobs">Open jobs</Go>
          </div>
        </Dialog>
      )}
      {panel === "logout" && (
        <Dialog title="Sign out of this browser?" close={() => setPanel(null)}>
          <p>
            Running jobs will continue. Reconnecting requires a fresh code from the local
            terminal.
          </p>
          <div className="actions end">
            <button type="button" onClick={() => setPanel(null)}>
              Cancel
            </button>
            <button
              type="button"
              className="primary"
              onClick={() => {
                setPanel(null);
                void service.signOut();
              }}
            >
              Sign out
            </button>
          </div>
        </Dialog>
      )}
    </div>
  );
}
