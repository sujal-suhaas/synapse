import { ChevronRight } from "lucide-react";
import { PageTitle } from "../components";
import { routes } from "../navigation";
import { when } from "../model";
import { Start } from "./Controls";
import { Activity, Current, type Workspace } from "./Jobs";

export function Overview({ info, service }: Workspace) {
  return (
    <>
      <PageTitle
        title="Overview"
        description={`Local diagnostics · Snapshot at ${when(info.system.observed_at)}`}
      >
        <Start service={service} />
      </PageTitle>
      <div className="overview-grid">
        <Current info={info} service={service} />
        <Activity info={info} />
      </div>
    </>
  );
}

export function Roadmap() {
  return (
    <section className="panel pad">
      <h2>Upcoming workspaces</h2>
      <p className="subline">Open a planned workspace to check its prerequisites.</p>
      <div className="roadmap">
        {routes
          .filter((r) => r.phase)
          .sort((a, b) => (a.phase ?? 0) - (b.phase ?? 0))
          .map(({ icon: Icon, phase, name, path }) => (
            <a href={path} key={path}>
              <Icon size={18} aria-hidden />
              <span>{name}</span>
              <small>Phase {phase}</small>
              <ChevronRight size={16} aria-hidden />
            </a>
          ))}
      </div>
    </section>
  );
}

export function Project() {
  return (
    <>
      <PageTitle title="Project" description="Offline movement research and its prerequisites." />
      <Roadmap />
    </>
  );
}
