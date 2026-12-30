import { sentence } from "../model";

export type Section = "Sources" | "Intake queue" | "Registry";
export type Category = "personal" | "professional" | "simulated";
export type Purpose = "intake" | "analysis" | "training" | "disclosure";
export type Decision = "allow" | "deny" | "withdraw";
export type Receipt = { id: string; revision: number };
export type Page<T> = { items: T[]; total: number; offset: number };
export type Choice = {
  handle: string;
  label: string;
  folder: boolean;
  count: number;
  bytes: number;
  modified_ms: number | null;
};
export type Listing = {
  listing: string;
  choices: Choice[];
  warnings: Record<string, number>;
  ttl_seconds: number;
  file_limit: number;
};
export type Permission = {
  id: string | null;
  purpose: Purpose;
  status: string;
  basis: string | null;
  evidence: string | null;
  reviewer: string | null;
  reviewed: string | null;
  expires: string | null;
};
export type Source = Receipt & {
  category: Category;
  provider: string;
  retention: string;
  created: string;
  file_count: number;
  reviews: Permission[];
};
export type Candidate = {
  ordinal: number;
  member: number | null;
  bytes: number;
  map_name: string | null;
  build: number | null;
  reason: string | null;
  existing: string | null;
  same_as: number | null;
};
export type Preview = {
  id: string;
  source: string;
  items: Candidate[];
  eligible: number;
  bytes: number;
  peak: number;
  remaining: number;
  reserve: number;
  issue: string | null;
  ttl_seconds: number;
};
export type Item = Receipt & {
  ordinal: number;
  state: string;
  bytes: number;
  progress: number;
  updated: string;
  generation: number;
  map_name: string | null;
  reason: string | null;
  demo: string | null;
  actions: ("cancel" | "retry")[];
};
export type Batch = {
  id: string;
  source: string;
  review: string;
  created: string;
  allowed: boolean;
  items: Item[];
};
type Origin = {
  source: string;
  review: string;
  category: Category;
  provider: string;
  imported: string;
  allowed: boolean;
};
export type Demo = {
  id: string;
  status: string;
  bytes: number;
  imported: string;
  sha256: string | null;
  map_name: string | null;
  protocol: number | null;
  build: number | null;
  profile: string;
  origins: Origin[];
  gaps: Record<string, string>;
  parse_status: string;
  training_eligible: false;
  quality: string;
  match_review: string;
};
export type Library = { sources: Source[]; batches: Batch[]; demos: Demo[] };
export const options: Record<Category, string[]> = {
  personal: ["recording", "test_fixture"],
  professional: ["tournament", "hltv"],
  simulated: ["simulator"],
};
export const providers: Record<string, string> = {
  tournament: "Tournament provider",
  hltv: "HLTV",
  recording: "Local recording",
  test_fixture: "Developer test fixture",
  simulator: "Original simulation",
};
export const bases: Record<string, string[]> = {
  tournament: ["written_consent"],
  hltv: ["written_consent"],
  recording: ["own_recording", "written_consent"],
  test_fixture: ["fixture_terms"],
  simulator: ["original"],
};

export function matchedFiles(
  choices: Choice[],
  files: Pick<File, "name" | "size" | "lastModified">[],
) {
  const selected = new Set<string>();
  for (const file of files) {
    const matches = choices.filter(
      (c) =>
        !c.folder &&
        c.label === file.name &&
        c.bytes === file.size &&
        c.modified_ms === file.lastModified,
    );
    if (matches.length !== 1 || !matches[0]) return [];
    selected.add(matches[0].handle);
  }
  return [...selected];
}
export function decisionFor(source: Source, purpose: Purpose = "intake") {
  return source.reviews.find((r) => r.purpose === purpose);
}
export function allowed(source: Source, now: number) {
  const review = decisionFor(source);
  return review?.status === "allowed" && (!review.expires || Date.parse(review.expires) > now);
}
// Pages can arrive on opposite sides of an expiry or a new decision. Require
// the exact review on both pages, even when a later grant has the same scope.
export function scoped(data: Library, now: number): Library {
  const grants = new Map(
    data.sources.filter((s) => allowed(s, now)).map((s) => [s.id, decisionFor(s)?.id]),
  );
  const current = (row: Origin | Batch) =>
    row.allowed && !!row.review && grants.get(row.source) === row.review;
  return {
    sources: data.sources,
    demos: data.demos.map((d) => {
      const origins = d.origins.map((o) => ({ ...o, allowed: current(o) }));
      return origins.some((o) => o.allowed)
        ? { ...d, origins }
        : {
            ...d,
            origins,
            map_name: null,
            protocol: null,
            build: null,
            sha256: null,
            status: "restricted",
          };
    }),
    batches: data.batches.map((b) =>
      current(b)
        ? b
        : {
            ...b,
            allowed: false,
            items: b.items.map((i) => ({
              ...i,
              demo: null,
              map_name: null,
              actions: i.actions.filter((a) => a === "cancel"),
            })),
          },
    ),
  };
}
export function mapName(name: string | null) {
  return name ? sentence(name.replace(/^[a-z]{2}_/, "")) : "Unknown map";
}
export function stateLabel(code: string) {
  return (
    (
      {
        verified: "Verified",
        duplicate: "Duplicate",
        imported: "Imported",
        queued: "Queued",
        copying: "Verifying",
        recheck: "Recheck required",
      } as Record<string, string>
    )[code] ?? sentence(code)
  );
}
export const busy = (item: Item) => ["queued", "copying", "cancelling"].includes(item.state);
export function progress(item: Item) {
  if (!item.bytes) return null;
  return Math.floor((item.progress / item.bytes) * 100);
}
export function selectionBytes(preview: Preview, picks: number[]) {
  const selected = preview.items.filter((x) => !x.reason && picks.includes(x.ordinal));
  const sizes = selected.map((x) => x.bytes);
  const total = sizes.reduce((n, size) => n + size, 0);
  const recovery =
    preview.peak -
    preview.bytes -
    Math.max(0, ...preview.items.filter((x) => !x.reason).map((x) => x.bytes));
  const peak = total + Math.max(0, ...sizes) + recovery;
  return { total, peak, remaining: preview.remaining + preview.peak - peak };
}
export function findDemos(rows: Demo[], query: string, filter: string, order: string) {
  const term = query.toLowerCase().trim();
  const result = rows.filter((row) => {
    const fields = [
      row.id,
      row.sha256,
      row.map_name,
      row.build,
      row.protocol,
      ...row.origins.flatMap((o) => [o.source, o.category, providers[o.provider]]),
    ];
    return (
      (!filter || row.status === filter || row.origins.some((o) => o.category === filter)) &&
      (!term ||
        fields.some((value) => value != null && String(value).toLowerCase().includes(term)))
    );
  });
  return result.sort((a, b) =>
    order === "map"
      ? mapName(a.map_name).localeCompare(mapName(b.map_name))
      : order === "largest"
        ? b.bytes - a.bytes
        : order === "oldest"
          ? a.imported.localeCompare(b.imported)
          : b.imported.localeCompare(a.imported),
  );
}

const explanations: Record<string, string> = {
  permission_unknown: "Review intake permission before previewing.",
  permission_withdrawn: "Permission was withdrawn. Review the source again.",
  permission_denied: "Intake was denied. Check the private record.",
  permission_expired: "Permission has expired. Review the source again.",
  invalid_expiry: "Choose a future expiry with a time zone.",
  invalid_selection: "Select a current inbox item or a valid preview row.",
  source_changed: "The original changed. Refresh the inbox and register a new selection.",
  selection_expired: "This file selection expired. Refresh the inbox and select again.",
  preview_used: "This preview was already confirmed. Check the intake queue.",
  preview_expired: "Preview expired. Run another preview before importing.",
  resource_pressure: "The host is waiting for safe operating conditions. Check Hardware.",
  storage_pressure: "The storage budget is exhausted. Review Storage or reduce the selection.",
  worker_busy: "The CPU worker is in use. Retry when the current job finishes.",
  cancelled: "Preview cancelled. Nothing was queued.",
  worker_stopped: "The worker stopped. Retry this item to restart from byte zero.",
  linked_input: "Links and junctions are excluded.",
  input_locked: "A program is holding the file. Close it and retry.",
  adapter_disabled: "Use an approved DEM or a classic ZIP file.",
  invalid_signature: "This file has no Source 2 signature.",
  invalid_footer: "The file-info record is missing or incomplete.",
  unsupported_game: "The header does not identify CS2.",
  unsupported_header: "The first header type is unsupported.",
  unsafe_name: "Unsafe entry name. No bytes were extracted.",
  expansion_limit: "Expanded data exceeds the allowed size or ratio.",
  nested_archive: "Nested archives are excluded.",
  name_conflict: "Conflicting names inside the archive.",
  invalid_zip: "The ZIP directory or entry is invalid.",
  existing_copy_damaged: "The stored copy failed verification. Preserve it for recovery.",
  scan_limit: "The inbox exceeded its scan limit. Use a smaller selection.",
  no_candidates: "No candidate passed the preview checks.",
  time_limit: "The operation exceeded its time limit. Try a smaller selection.",
  archive_limit: "The directory or entry count exceeds the ZIP limit.",
  batch_limit: "This selection exceeds the batch limit. Select fewer files.",
};
export const reason = (code: string) => explanations[code] ?? sentence(code);
