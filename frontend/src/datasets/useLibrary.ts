import { useCallback, useEffect, useRef, useState } from "react";
import { ApiError, ask, message } from "../connection";
import type { Workspace } from "../operations/Jobs";
import {
  busy,
  reason,
  scoped,
  type Library,
  type Page,
  type Batch,
  type Source,
  type Demo,
} from "./model";

async function readList<T>(route: string, limit: number, signal: AbortSignal) {
  const rows: T[] = [];
  let count = 0;
  do {
    const page = await ask<Page<T>>(
      `/${route}?limit=${Math.min(100, limit - rows.length)}&offset=${rows.length}`,
      { signal },
    );
    count = page.total;
    rows.push(...page.items);
    if (!page.items.length) break;
  } while (rows.length < Math.min(count, limit));
  return { rows, more: rows.length < count };
}

export function faultText(err: unknown) {
  return err instanceof ApiError &&
    err.code &&
    err.message === "Review the current state and try again."
    ? reason(err.code)
    : message(err);
}

export function useLibrary({ info, service }: Workspace) {
  const [data, setData] = useState<Library | null>(null);
  const [now, clock] = useState(Date.now);
  const [updated, setUpdated] = useState(0);
  const [fault, setFault] = useState("");
  const [limit, extend] = useState(100);
  const [hasMore, pages] = useState({ Sources: false, "Intake queue": false, Registry: false });
  const [version, bump] = useState(0);
  const generation = useRef(0);
  const refresh = useCallback(() => bump(++generation.current), []);
  const online = service.state === "connected";
  const latest = info.logs.find(
    (x) => x.kind.startsWith("source.") || x.kind.startsWith("intake."),
  )?.cursor;
  const prior = useRef(latest);
  useEffect(() => {
    if (prior.current !== latest) {
      prior.current = latest;
      refresh();
    }
  }, [latest, refresh]);
  useEffect(() => {
    const tick = window.setInterval(() => clock(Date.now()), 1000);
    window.addEventListener("focus", refresh);
    return () => {
      window.clearInterval(tick);
      window.removeEventListener("focus", refresh);
    };
  }, [refresh]);
  useEffect(() => {
    if (!online) {
      setData(null);
      return;
    }
    let live = true;
    let timer: number;
    const controller = new AbortController();
    const sync = async () => {
      try {
        const signal = AbortSignal.any([controller.signal, AbortSignal.timeout(12000)]);
        const [sources, batches, demos] = await Promise.all([
          readList<Source>("sources", limit, signal),
          readList<Batch>("imports", limit, signal),
          readList<Demo>("demos", limit, signal),
        ]);
        if (!live || generation.current !== version) return;
        setData({ sources: sources.rows, batches: batches.rows, demos: demos.rows });
        pages({ Sources: sources.more, "Intake queue": batches.more, Registry: demos.more });
        setUpdated(Date.now());
        setFault("");
        timer = window.setTimeout(
          sync,
          batches.rows.some((b) => b.items.some(busy)) ? 1100 : 12000,
        );
      } catch (error) {
        if (!live) return;
        setFault(faultText(error));
        timer = window.setTimeout(sync, 3500);
      }
    };
    void sync();
    return () => {
      live = false;
      controller.abort();
      window.clearTimeout(timer);
    };
  }, [online, limit, version]);
  const stale = !online || !!fault || (!!updated && now - updated > 25000);
  const rows = data && !stale ? scoped(data, now) : null;
  return {
    rows,
    updated,
    now,
    stale,
    fault,
    refresh,
    hasMore,
    loadMore: () => extend((n) => n + 100),
  };
}
