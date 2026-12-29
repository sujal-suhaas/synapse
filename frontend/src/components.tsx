import { type ReactNode, useEffect, useRef } from "react";
import {
  ArrowUpRight,
  CheckCircle2,
  CircleAlert,
  CircleDashed,
  CirclePause,
  Clock,
  Play,
  X,
} from "lucide-react";
import { sentence, type JobState } from "./model";

export function Dialog({
  title,
  children,
  close,
  drawer = false,
}: {
  title: string;
  children: ReactNode;
  close: () => void;
  drawer?: boolean;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const dialog = ref.current;
    const prior = document.activeElement;
    dialog?.showModal();
    return () => {
      dialog?.close();
      if (prior instanceof HTMLElement && prior.isConnected) prior.focus();
    };
  }, []);
  return (
    <dialog
      className={drawer ? "drawer" : ""}
      ref={ref}
      aria-labelledby="dialog-title"
      onCancel={(e) => {
        e.preventDefault();
        close();
      }}
    >
      <header>
        <h2 id="dialog-title">{title}</h2>
        <button className="icon" type="button" aria-label="Close dialog" onClick={close}>
          <X />
        </button>
      </header>
      <div className="dialog-body">{children}</div>
    </dialog>
  );
}

export function Status({ state }: { state: JobState }) {
  const Icon =
    state === "COMPLETED"
      ? CheckCircle2
      : state === "RUNNING"
        ? Play
        : state === "PAUSED"
          ? CirclePause
          : state === "FAILED" || state === "INTERRUPTED"
            ? CircleAlert
            : state === "QUEUED"
              ? Clock
              : CircleDashed;
  return (
    <span className="state" data-state={state}>
      <Icon size={15} aria-hidden />
      {sentence(state)}
    </span>
  );
}

export function PageTitle({
  title,
  description,
  children,
}: {
  title: string;
  description?: string;
  children?: ReactNode;
}) {
  return (
    <div className="page-title">
      <div>
        <h1>{title}</h1>
        {description && <p>{description}</p>}
      </div>
      {children && <div className="actions">{children}</div>}
    </div>
  );
}

export function Empty({
  title,
  body,
  children,
}: {
  title: string;
  body: string;
  children?: ReactNode;
}) {
  return (
    <div className="empty">
      <strong>{title}</strong>
      <p>{body}</p>
      {children}
    </div>
  );
}
export function Go({ href, children }: { href: string; children: ReactNode }) {
  return (
    <a className="text-link" href={href}>
      {children}
      <ArrowUpRight aria-hidden size={16} />
    </a>
  );
}
