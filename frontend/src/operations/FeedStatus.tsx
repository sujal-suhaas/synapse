import { CircleAlert, RefreshCw } from "lucide-react";
import type { Feed } from "./data";

export function FeedStatus({
  feed,
  title,
  stale = false,
}: {
  feed: Feed<unknown>;
  title: string;
  stale?: boolean;
}) {
  if (feed.fault || stale)
    return (
      <div className="notice" role="alert">
        <CircleAlert size={18} />
        <span>
          {title} {feed.data ? "is stale." : "is unavailable."}{" "}
          {feed.fault || "The last reading is older than the sampling limit."}
        </span>
        <button type="button" onClick={feed.refresh}>
          <RefreshCw />
          Retry
        </button>
      </div>
    );
  if (!feed.data)
    return (
      <p className="reading" role="status">
        Reading {title.toLowerCase()}…
      </p>
    );
  return null;
}
