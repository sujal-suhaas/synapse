import { describe, expect, it } from "vitest";
import {
  allowed,
  findDemos,
  matchedFiles,
  progress,
  scoped,
  selectionBytes,
  type Candidate,
  type Choice,
  type Demo,
  type Item,
  type Preview,
  type Source,
} from "./model";

const reviewed: Source = {
  id: "first",
  category: "personal",
  provider: "test_fixture",
  retention: "until_expiry",
  created: "2026-07-10T00:00:00Z",
  revision: 2,
  file_count: 1,
  reviews: [
    {
      id: "review-1",
      purpose: "intake",
      status: "allowed",
      basis: "fixture_terms",
      evidence: "ref",
      reviewer: "local_owner",
      reviewed: "2026-07-10T00:00:00Z",
      expires: "2026-07-11T00:00:00Z",
    },
  ],
};
const sample: Demo = {
  id: "demo",
  status: "verified",
  bytes: 3000,
  imported: "2026-07-10T10:00:00Z",
  sha256: "sample",
  map_name: "de_mirage",
  build: 123,
  protocol: null,
  profile: "header",
  quality: "header_only",
  match_review: "required",
  training_eligible: false,
  parse_status: "not_parsed",
  gaps: {},
  origins: [
    {
      source: "first",
      review: "review-1",
      category: "personal",
      provider: "test_fixture",
      imported: "2026-07-10T10:00:00Z",
      allowed: true,
    },
  ],
};
describe("local replay intake", () => {
  it("matches local names, size and timestamp without guessing among duplicates", () => {
    const x: Choice = {
      handle: "a",
      label: "input.dem",
      bytes: 3,
      modified_ms: 50,
      folder: false,
      count: 1,
    };
    const file = { name: "input.dem", size: 3, lastModified: 50 };
    expect(matchedFiles([x], [file, file])).toEqual(["a"]);
    expect(matchedFiles([x, { ...x, handle: "b" }], [file])).toEqual([]);
    expect(matchedFiles([x], [file, { ...file, lastModified: 20 }])).toEqual([]);
    expect(matchedFiles([{ ...x, folder: true }], [file])).toEqual([]);
  });
  it("hides expired or superseded evidence at the exact boundary", () => {
    const now = Date.parse("2026-07-11T00:00:00Z");
    expect(allowed(reviewed, now - 1)).toBe(true);
    expect(allowed(reviewed, now)).toBe(false);
    const data = { demos: [sample], sources: [reviewed], batches: [] };
    expect(scoped(data, now - 1).demos[0]?.sha256).toBe("sample");
    const restricted = scoped(data, now).demos[0];
    expect(restricted?.sha256).toBeNull();
    expect(restricted?.origins[0]?.allowed).toBe(false);
    const other = { ...reviewed, reviews: reviewed.reviews.map((r) => ({ ...r, id: "other" })) };
    expect(scoped({ ...data, sources: [other] }, now - 1).demos[0]?.sha256).toBeNull();
    expect(scoped({ ...data, sources: [] }, now - 1).demos[0]?.sha256).toBeNull();
    expect(sample.origins[0]?.allowed).toBe(true);
  });
  it("keeps current origins while hiding queued work tied to a previous review", () => {
    const data = {
      sources: [reviewed],
      demos: [
        {
          ...sample,
          origins: [...sample.origins, ...sample.origins.map((o) => ({ ...o, review: "old" }))],
        },
      ],
      batches: [
        {
          source: reviewed.id,
          review: "old",
          allowed: true,
          id: "a",
          created: "now",
          items: [
            {
              id: "b",
              revision: 1,
              state: "queued",
              ordinal: 1,
              bytes: 12,
              progress: 0,
              generation: 0,
              updated: "now",
              map_name: "de_mirage",
              reason: null,
              demo: sample.id,
              actions: ["cancel", "retry"],
            } satisfies Item,
          ],
        },
      ],
    };
    const rows = scoped(data, Date.parse(sample.imported));
    expect(rows.demos[0]?.origins.map((o) => o.allowed)).toEqual([true, false]);
    expect(rows.demos[0]?.status).toEqual("verified");
    expect(rows.batches[0]?.allowed).toBe(false);
    expect(rows.batches[0]?.items[0]).toMatchObject({
      demo: null,
      map_name: null,
      actions: ["cancel"],
    });
  });
  it("adjusts peak bytes for the selected subset and ignores rejections", () => {
    const base: Candidate = {
      ordinal: 1,
      member: 0,
      bytes: 300,
      map_name: null,
      build: null,
      reason: null,
      existing: null,
      same_as: null,
    };
    const view: Preview = {
      id: "key",
      source: "first",
      items: [
        base,
        { ...base, ordinal: 2, bytes: 60 },
        { ...base, ordinal: 3, reason: "unsafe_name" },
      ],
      eligible: 2,
      bytes: 360,
      peak: 670,
      remaining: 1400,
      reserve: 1000,
      ttl_seconds: 30,
      issue: null,
    };
    expect(selectionBytes(view, [1, 2])).toEqual({ total: 360, peak: 670, remaining: 1400 });
    expect(selectionBytes(view, [2, 3])).toEqual({ total: 60, peak: 130, remaining: 1940 });
  });
  it("searches origins, map and digest without reordering the original list", () => {
    const other = {
      ...sample,
      id: "d2",
      map_name: "de_anubis",
      bytes: 4900,
      status: "damaged",
      sha256: null,
    };
    const rows = [sample, other];
    expect(findDemos(rows, "MIRAGE", "personal", "map")).toEqual([sample]);
    expect(findDemos(rows, "sample", "damaged", "map")).toEqual([]);
    expect(findDemos(rows, "developer", "damaged", "map")).toEqual([other]);
    expect(findDemos(rows, "", "", "largest")[0]).toBe(other);
    expect(rows[0]).toBe(sample);
  });
  it("keeps byte progress distinct from verified status", () => {
    const item: Item = {
      id: "a",
      revision: 1,
      state: "copying",
      updated: "now",
      progress: 2,
      bytes: 3,
      ordinal: 1,
      map_name: null,
      reason: null,
      demo: null,
      actions: ["cancel"],
      generation: 1,
    };
    expect(progress(item)).toBe(66);
    expect(progress({ ...item, bytes: 0, progress: 0 })).toBeNull();
  });
});
