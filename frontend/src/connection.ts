import { useCallback, useEffect, useState, useRef } from "react";
import { delay, follow, type Events, type Receipt, type Snapshot } from "./model";

const root = "/api/v1";
type Session = { csrf: string; expires_at: string };
export type LinkState = "checking" | "unpaired" | "connecting" | "connected" | "retrying";
export class ApiError extends Error {
  status: number;
  code: string;
  constructor(status: number, detail: string, code = "") {
    super(detail);
    this.status = status;
    this.code = code;
  }
}

export async function ask<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(root + path, {
    credentials: "same-origin",
    cache: "no-store",
    signal: AbortSignal.timeout(6500),
    ...options,
  });
  if (!response.ok) {
    const data = await response.json().catch(() => null);
    throw new ApiError(
      response.status,
      data?.detail ?? "The local service is unavailable.",
      data?.code,
    );
  }
  return response.json();
}

export function pilotError(error: unknown) {
  if (
    error instanceof ApiError &&
    error.status === 404 &&
    error.code === "unsupported_operation"
  ) {
    return "This server lacks pilot review. When jobs are idle, type q and press Enter in the SYNAPSE terminal. Restart the console and pair again.";
  }
  return message(error);
}

export function message(error: unknown) {
  return error instanceof ApiError
    ? error.message
    : "No response from the local service. Check the launcher and reconnect.";
}

export function useConsole() {
  const [session, setSession] = useState<Session | null>(null);
  const [snapshot, setSnapshot] = useState<Snapshot | null>(null);
  const [state, setState] = useState<LinkState>("checking");
  const [error, setError] = useState("");
  const [attempt, retry] = useState(0);
  const [pending, setPending] = useState(false);
  const waiting = useRef(false);
  const refresh = useRef<() => void>(() => {});
  const reconnect = useCallback(() => retry((n) => n + 1), []);
  const unpair = useCallback(() => {
    setSnapshot(null);
    setSession(null);
    setError("");
    setState("unpaired");
  }, []);

  useEffect(() => {
    let live = true;
    if (attempt > 0) setState("connecting");
    ask<Session>("/session")
      .then((data) => {
        if (!live) return;
        setSession(data);
        setState("connecting");
        setError("");
      })
      .catch((err) => {
        if (!live) return;
        if (err instanceof ApiError && err.status === 401) {
          unpair();
          return;
        }
        setError(message(err));
        setState("retrying");
      });
    return () => {
      live = false;
    };
  }, [attempt, unpair]);

  useEffect(() => {
    if (!session) return;
    let active = true;
    let socket: WebSocket | undefined;
    let cursor = "";
    let failures = 0;
    let ticket = 0;
    let timer: number | undefined;
    let heartbeat: number | undefined;
    let updating = false;
    let updatedAgain = false;
    const disconnected = (err: unknown) => {
      if (!active) return;
      if (err instanceof ApiError && err.status === 401) {
        unpair();
        return;
      }
      ticket++;
      socket?.close();
      window.clearInterval(heartbeat);
      setState("retrying");
      window.clearTimeout(timer);
      timer = window.setTimeout(open, delay(failures++));
    };
    const read = async (id: number) => {
      const data = await ask<Snapshot>("/snapshot");
      if (!active || id !== ticket) return;
      if (data.schema !== 1) throw new ApiError(409, "This service needs a newer browser build.");
      if (socket?.readyState !== WebSocket.OPEN) cursor = data.event_cursor;
      setSnapshot(data);
    };
    const pull = async () => {
      if (!active) return;
      if (updating) {
        updatedAgain = true;
        return;
      }
      updating = true;
      const id = ticket;
      try {
        await read(id);
      } catch (err) {
        if (id === ticket) disconnected(err);
      } finally {
        updating = false;
        if (updatedAgain && active) {
          updatedAgain = false;
          void pull();
        }
      }
    };
    refresh.current = () => {
      void pull();
    };
    async function open() {
      const id = ++ticket;
      try {
        await read(id);
        if (!active || id !== ticket) return;
        const ws = new WebSocket(`ws://${location.host}${root}/events`);
        socket = ws;
        ws.onopen = () => {
          if (!active || id !== ticket) {
            ws.close();
            return;
          }
          ws.send(JSON.stringify({ after: cursor }));
          setState("connected");
          setError("");
          failures = 0;
          heartbeat = window.setInterval(() => {
            void pull();
          }, 10000);
        };
        ws.onmessage = (e) => {
          if (!active || id !== ticket) return;
          try {
            const frame = JSON.parse(e.data) as Events & { type: string };
            if (frame.type !== "events" || !Array.isArray(frame.items)) throw new Error();
            const next = follow(cursor, frame.items);
            if (next === null) {
              disconnected(new Error());
              return;
            }
            if (next !== cursor) {
              cursor = next;
              void pull();
            }
          } catch {
            disconnected(new Error());
          }
        };
        ws.onclose = (e) => {
          if (!active || id !== ticket) return;
          if (e.code === 4401) {
            unpair();
            return;
          }
          disconnected(new Error());
        };
      } catch (err) {
        if (id === ticket) disconnected(err);
      }
    }
    void open();
    return () => {
      active = false;
      refresh.current = () => {};
      window.clearTimeout(timer);
      window.clearInterval(heartbeat);
      socket?.close();
    };
  }, [session, unpair]);

  async function pair(code: string) {
    setError("");
    setPending(true);
    try {
      const data = await ask<Session>("/pair", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code }),
      });
      setState("connecting");
      setSession(data);
    } catch (err) {
      setError(message(err));
    } finally {
      setPending(false);
    }
  }

  async function mutate<T = Receipt>(
    path: string,
    body: unknown,
    revision?: number,
    key?: string,
    timeout = 6500,
  ): Promise<T> {
    if (!session || state !== "connected" || waiting.current)
      throw new ApiError(409, "Wait for a current snapshot.");
    waiting.current = true;
    setPending(true);
    const headers: Record<string, string> = {
      "Content-Type": "application/json",
      "X-Synapse-CSRF": session.csrf,
      "Idempotency-Key": key ?? crypto.randomUUID(),
    };
    if (revision !== undefined) headers["If-Match"] = `"r${revision}"`;
    const run = () =>
      ask<T>(path, {
        signal: AbortSignal.timeout(timeout),
        method: path === "/settings" ? "PATCH" : "POST",
        headers,
        body: JSON.stringify(body),
      });
    try {
      let receipt: T;
      try {
        receipt = await run();
      } catch (err) {
        if (err instanceof ApiError && err.status < 500) throw err;
        receipt = await run();
      }
      refresh.current();
      return receipt;
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) unpair();
      else refresh.current();
      throw err;
    } finally {
      waiting.current = false;
      setPending(false);
    }
  }
  async function signOut() {
    if (!session) return;
    try {
      await ask("/sign-out", {
        method: "POST",
        body: "{}",
        headers: {
          "Content-Type": "application/json",
          "X-Synapse-CSRF": session.csrf,
        },
      });
      unpair();
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) unpair();
      else setError("Could not sign out. Stop the launcher to revoke all sessions.");
    }
  }
  return {
    session,
    state,
    snapshot,
    pair,
    signOut,
    mutate,
    pending,
    error,
    reconnect,
    disabled: pending || state !== "connected" || snapshot?.system.status !== "ready",
  };
}
export type ConsoleState = ReturnType<typeof useConsole>;
