import { useState } from "react";
import { ShieldCheck } from "lucide-react";
import { Go, PageTitle } from "../components";
import { bytes, when } from "../model";
import { type Space, useStorage } from "./data";
import { FeedStatus } from "./FeedStatus";
import type { Workspace } from "./Jobs";
import { Meter } from "./Metrics";
import { difference, share } from "./measure";

const categories: Record<string, string> = {
  demos: "Original demos",
  datasets: "Datasets",
  recordings: "Personal recordings",
  checkpoints: "Checkpoints",
  simulation: "Simulation",
  dependencies: "Dependencies",
  temporary: "Temporary files",
};
const reserve = 2 * 1024 * 1024;

export function projection(data: Space) {
  const temp = data.categories.find((item) => item.category === "temporary");
  if (
    data.projected_free_bytes === null ||
    data.stale ||
    !temp ||
    temp.used_bytes === null ||
    temp.held_bytes === null
  )
    return null;
  const after = data.projected_free_bytes - reserve;
  return {
    after,
    space: after >= data.reserve_bytes,
    quota: temp.used_bytes + temp.held_bytes + reserve <= temp.limit_bytes,
    busy: temp.held_bytes > 0,
  };
}
function Estimate({ data }: { data: Space }) {
  const check = projection(data);
  return (
    <section className="panel pad estimate">
      <div className="between">
        <h2>Next motion check</h2>
        <Go href="/jobs">Open jobs</Go>
      </div>
      <p>
        Each preset needs one exclusive 2 MiB temporary reservation at dispatch. The worker
        rechecks current limits before admission.
      </p>
      {!check ? (
        <p className="warning">Waiting for verified storage and reservation counts.</p>
      ) : (
        <p>
          <strong>{bytes(check.after)}</strong> projected free after dispatch.{" "}
          {check.busy
            ? "The temporary category is already reserved. Wait for the current holder."
            : !check.quota
              ? "This check exceeds the temporary quota."
              : !check.space
                ? "This check would consume recovery space."
                : "This estimate fits the current quota and reserve."}
        </p>
      )}
      <p className="hint">
        A forecast for replay data needs a measured sample. Cleanup and deletion are unavailable
        in this phase.
      </p>
    </section>
  );
}

function SpaceView({ data, threshold }: { data: Space; threshold: number }) {
  const [exact, setExact] = useState(false);
  const format = (n: number | null) =>
    n === null ? "Unavailable" : exact ? `${n.toLocaleString("en-US")} B` : bytes(n);
  const {
    free_bytes: free,
    projected_free_bytes: projected,
    total_bytes: total,
    held_bytes: held,
    reserve_bytes: keep,
    floor_bytes: floor,
  } = data;
  const used = difference(total, free);
  const remaining = projected === null ? null : projected - keep;
  const danger = projected !== null && projected < floor;
  const low = projected !== null && projected < Math.max(keep, threshold * 1e9);
  return (
    <div className="stack">
      {low && (
        <div className="notice" role="alert">
          {danger
            ? "The projected free space is below the protected floor. Stop new writes."
            : "The projected free space is below the alert level. Review reservations before adding work."}{" "}
          <Go href="/settings">Review alerts</Go>
        </div>
      )}
      <section className="panel pad volume">
        <div className="between">
          <h2>Project volume</h2>
          <small>Free space and holds at {when(data.observed_at)}</small>
        </div>
        <div className="capacity">
          <div>
            <small>Free now</small>
            <strong>{format(free)}</strong>
          </div>
          <div>
            <small>Outstanding holds</small>
            <strong>{format(held)}</strong>
          </div>
          <div>
            <small>Free after holds</small>
            <strong>{format(projected)}</strong>
          </div>
          <div>
            <small>
              {remaining !== null && remaining < 0
                ? "Recovery shortfall"
                : "Above recovery reserve"}
            </small>
            <strong className={remaining !== null && remaining < 0 ? "warning" : ""}>
              {format(remaining === null ? null : Math.abs(remaining))}
            </strong>
          </div>
        </div>
        <Meter label="Project volume used" value={share(used, total)} />
        <div className="between">
          <small>{format(used)} used across the volume</small>
          <small>{format(total)} total</small>
        </div>
        <div className="reserve-context">
          <ShieldCheck size={19} aria-hidden />
          <p>
            Keep {format(keep)} free for recovery. The protective floor is {format(floor)}. The
            alert threshold is {threshold} GB.
          </p>
        </div>
      </section>
      <section className="panel pad categories">
        <div className="between">
          <div>
            <h2>Managed storage</h2>
            <p className="subline">
              {format(data.envelope_bytes - keep)} across seven categories ·{" "}
              {format(data.envelope_bytes)} plan including recovery
            </p>
          </div>
          <label className="byte-switch">
            <input type="checkbox" checked={exact} onChange={(e) => setExact(e.target.checked)} />
            Exact bytes
          </label>
        </div>
        <p className="hint" role="status">
          {data.scanning
            ? data.measured_at
              ? `Refreshing the inventory last measured at ${when(data.measured_at)}.`
              : "Measuring managed folders…"
            : data.measured_at
              ? `Inventory measured at ${when(data.measured_at)}.`
              : "Inventory unavailable."}
        </p>
        <section className="scroll-table" aria-label="Storage categories">
          <table>
            <caption className="sr-only">
              Measured usage, pending reservations and quotas for each managed category
            </caption>
            <thead>
              <tr>
                <th scope="col">Category</th>
                <th scope="col">Used</th>
                <th scope="col">Held</th>
                <th scope="col">Limit</th>
                <th scope="col">Quota used</th>
              </tr>
            </thead>
            <tbody>
              {data.categories.map(
                ({ category, used_bytes: used, limit_bytes: limit, held_bytes: held, issue }) => {
                  const label = categories[category] ?? category;
                  const ratio = share(used, limit);
                  return (
                    <tr key={category}>
                      <th scope="row">{label}</th>
                      <td>
                        {issue === "pending"
                          ? "Measuring…"
                          : issue === "scan_limit"
                            ? "Scan limit reached"
                            : format(used)}
                      </td>
                      <td>{format(held)}</td>
                      <td>{format(limit)}</td>
                      <td>
                        {ratio === null ? (
                          "Unavailable"
                        ) : (
                          <div className={ratio > 100 ? "quota warning" : "quota"}>
                            <Meter label={`${label} quota used`} value={ratio} />
                            {ratio > 0 && ratio < 0.01 ? "<0.01" : Number(ratio.toFixed(2))}%
                          </div>
                        )}
                      </td>
                    </tr>
                  );
                },
              )}
            </tbody>
          </table>
        </section>
        <p className="hint">
          Logical file sizes count a hard link once per category. Holds cover future writes. A
          category total cannot predict how many physical bytes deleting a file would release.
        </p>
      </section>
      <Estimate data={data} />
    </div>
  );
}
export function Storage({ service, info }: Workspace) {
  const feed = useStorage(service.state === "connected");
  return (
    <>
      <PageTitle
        title="Storage"
        description="Free space, reserved writes and limits on the project volume."
      />
      <FeedStatus feed={feed} title="Storage inventory" />
      {feed.data && (
        <SpaceView
          data={feed.fault ? { ...feed.data, stale: true } : feed.data}
          threshold={info.settings.free_space_alert_gb}
        />
      )}
    </>
  );
}
