import { useState } from "react";
import { ArrowUpRight, CheckCircle2, ShieldAlert, Database, Fingerprint } from "lucide-react";
import { bytes, sentence } from "../model";
import { clock, short } from "../operations/Jobs";
import { findDemos, mapName, providers, stateLabel, type Demo } from "./model";

function Detail({ demo, source }: { demo: Demo; source: (id: string) => void }) {
  const restricted = demo.status === "restricted";
  return (
    <section className="panel intake-side demo-detail">
      <div className="between">
        <h2>Demo details</h2>
        <code>{short(demo.id)}</code>
      </div>
      {restricted ? (
        <p role="status" className="warning">
          No current intake permission. Review an origin to check its terms.
        </p>
      ) : (
        <>
          <h3 className="map-title">
            {mapName(demo.map_name)}
            <small>{demo.map_name}</small>
          </h3>
          <div className="scope-note">
            <strong>
              <Fingerprint size={16} aria-hidden /> SHA-256
            </strong>
            <code className="demo-sha">{demo.sha256}</code>
          </div>
          <dl className="permission-list">
            <div>
              <dt>Size</dt>
              <dd>{demo.bytes.toLocaleString()} bytes</dd>
            </div>
            <div>
              <dt>Imported</dt>
              <dd>{clock(demo.imported)}</dd>
            </div>
            <div>
              <dt>Build</dt>
              <dd>{demo.build ?? "Unknown"}</dd>
            </div>
            <div>
              <dt>Protocol</dt>
              <dd>{demo.protocol ?? "Unknown"}</dd>
            </div>
            <div>
              <dt>Quality</dt>
              <dd>{sentence(demo.quality)}</dd>
            </div>
            <div>
              <dt>Parsing</dt>
              <dd>{sentence(demo.parse_status)}</dd>
            </div>
            <div>
              <dt>Training</dt>
              <dd>{demo.training_eligible ? "Eligible" : "Ineligible"}</dd>
            </div>
          </dl>
          <details className="metadata">
            <summary>Metadata gaps ({Object.keys(demo.gaps).length})</summary>
            <dl className="permission-list">
              {Object.entries(demo.gaps).map(([k, v]) => (
                <div key={k}>
                  <dt>{sentence(k)}</dt>
                  <dd>{sentence(v)}</dd>
                </div>
              ))}
            </dl>
            <p className="hint">Profile · {demo.profile}</p>
          </details>
        </>
      )}
      <h3>Provenance</h3>
      {demo.origins.map((o) => (
        <button
          type="button"
          className="origin-link"
          key={o.review}
          onClick={() => source(o.source)}
        >
          <span>
            {providers[o.provider]} · {short(o.source)}
            <small>
              {sentence(o.category)} · {o.allowed ? "Intake allowed" : "Review needed"}
            </small>
            <small>
              Review {short(o.review)} · {clock(o.imported)}
            </small>
          </span>
          <ArrowUpRight />
        </button>
      ))}
      <p className="hint">
        Match grouping still needs review. Different recordings can describe the same match.
      </p>
    </section>
  );
}

export function Registry({
  demos,
  target,
  select,
  source,
}: {
  demos: Demo[];
  target: string | null;
  select: (id: string) => void;
  source: (id: string) => void;
}) {
  const [query, search] = useState("");
  const [filter, setFilter] = useState("");
  const [order, sort] = useState("recent");
  const visible = findDemos(demos, query, filter, order);
  const current = visible.find((row) => row.id === target) ?? visible[0];
  if (!demos.length)
    return (
      <section className="panel intake-blank">
        <Database size={34} aria-hidden />
        <h2>No registered demos</h2>
        <p>Verified imports will appear here with their origins and header metadata.</p>
      </section>
    );
  return (
    <div className="intake-layout">
      <section className="panel registry-panel">
        <div className="pick-head between">
          <h2>Demo registry</h2>
          <small>
            {visible.length} of {demos.length} unique
          </small>
        </div>
        <div className="registry-tools">
          <input
            type="search"
            placeholder="Search map, build, ID or digest"
            aria-label="Search registry"
            value={query}
            onChange={(e) => search(e.target.value)}
          />
          <select
            aria-label="Filter registry"
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
          >
            <option value="">All demos</option>
            {[
              "verified",
              "restricted",
              "damaged",
              "recheck",
              "professional",
              "personal",
              "simulated",
            ].map((v) => (
              <option key={v} value={v}>
                {stateLabel(v)}
              </option>
            ))}
          </select>
          <select aria-label="Sort registry" value={order} onChange={(e) => sort(e.target.value)}>
            <option value="recent">Newest first</option>
            <option value="oldest">Oldest first</option>
            <option value="map">Map A–Z</option>
            <option value="largest">Largest first</option>
          </select>
        </div>
        {!visible.length && (
          <p className="queue-message" role="status">
            No matching demos.
          </p>
        )}
        <div className="demo-cols demo-labels" aria-hidden="true">
          <span>Map / Demo ID</span>
          <span>Size</span>
          <span>Origins</span>
          <span>Integrity</span>
        </div>
        {visible.map((row) => (
          <button
            className="demo-cols demo-entry"
            type="button"
            key={row.id}
            aria-pressed={row.id === current?.id}
            onClick={() => select(row.id)}
          >
            <span>
              <strong>
                {row.status === "restricted" ? "Restricted" : mapName(row.map_name)}
              </strong>
              <small>
                {short(row.id)} · {clock(row.imported)}
              </small>
            </span>
            <code>{bytes(row.bytes)}</code>
            <span>
              {row.origins.length}
              <span className="sr-only"> origins</span>
            </span>
            <span data-state={row.status}>
              {row.status === "verified" ? (
                <CheckCircle2 aria-hidden />
              ) : (
                <ShieldAlert aria-hidden />
              )}
              {stateLabel(row.status)}
            </span>
          </button>
        ))}
      </section>
      {current && <Detail demo={current} source={source} />}
    </div>
  );
}
