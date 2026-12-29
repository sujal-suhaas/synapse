"""Owner commands, time-limited reviews of projected work and job receipts."""

from __future__ import annotations

import json
import re
import sqlite3
from collections.abc import Callable
from dataclasses import asdict, dataclass, replace
from threading import Event, Lock
from time import monotonic

from synapse.core.jobs.domain import Fault, Object, digest, encoded, identifier, stamp
from synapse.core.jobs.supervisor import Supervisor
from synapse.core.resources import Refused, Request, assess, usage
from synapse.storage.book import MIB
from synapse.storage.commands import expect

from . import scheduler
from .inspection import Candidate
from .limits import LIMITS
from .rights import ledger
from .rights.policy import Category, Provider, Retention, Review
from .selection import Picker, resolve, scope_of


@dataclass(frozen=True)
class Preview:
    owner: str
    fingerprint: str
    grant: ledger.Grant
    rows: list[Candidate]
    until: float


def _identity(key: str, request: object) -> tuple[str, str]:
    if not re.fullmatch(r"[a-zA-Z0-9_-]{16,96}", key):
        raise Fault("invalid_key", 422)
    return digest(key.encode()), digest(encoded(["intake", request]))


def _check_support(
    db: sqlite3.Connection, source: str, revision: int
) -> tuple[ledger.Grant, list[str]]:
    row = ledger.source_row(db, source)
    expect(row, revision)
    ids = [
        x[0]
        for x in db.execute(
            "SELECT identity FROM source_inputs WHERE source=? ORDER BY identity", (source,)
        )
    ]
    if len(ids) != row["file_count"]:
        raise Fault("scope_changed", 403)
    grant = ledger.freeze(db, source, scope_of(ids), "intake")
    return grant, ids


class Intake:
    def __init__(self, supervisor: Supervisor) -> None:
        self.supervisor = supervisor
        self.book = supervisor.book
        self.picker = Picker(self.book.root)
        self.lock = Lock()
        self._previews: dict[str, Preview] = {}
        self._active: dict[str, tuple[str, str, Event]] = {}

    def _command(
        self,
        key: str,
        request: object,
        run: Callable[[sqlite3.Connection], tuple[str, int]],
        *,
        growth: bool = True,
    ) -> Object:
        hashed, fingerprint = _identity(key, request)
        with self.book.write() as db:
            row = db.execute(
                "SELECT * FROM receipts WHERE actor='owner' AND key_hash=?", (hashed,)
            ).fetchone()
            if row:
                if row["fingerprint"] != fingerprint:
                    raise Fault("key_conflict")
                receipt: Object = json.loads(row["response"])
                return receipt
            if growth:
                self.book.allow_growth(db)
            target, revision = run(db)
            receipt = {"id": target, "revision": revision}
            db.execute(
                "INSERT INTO receipts VALUES('owner',?,?,?,?)",
                (hashed, fingerprint, encoded(receipt).decode(), stamp()),
            )
            return receipt

    def register(
        self,
        owner: str,
        key: str,
        listing: str,
        handles: list[str],
        category: Category,
        provider: Provider,
        retention: Retention,
    ) -> Object:
        def run(db: sqlite3.Connection) -> tuple[str, int]:
            ids = self.picker.choose(owner, listing, handles)
            source = ledger.register(db, category, provider, scope_of(ids), len(ids), retention)
            db.executemany("INSERT INTO source_inputs VALUES(?,?)", [(source, k) for k in ids])
            return source, 1

        return self._command(
            key, ["register", listing, handles, category, provider, retention], run
        )

    def review(self, key: str, source: str, revision: int, review: Review) -> Object:
        def run(db: sqlite3.Connection) -> tuple[str, int]:
            ledger.append(db, source, revision, review)
            return source, revision + 1

        return self._command(
            key,
            ["review", source, revision, asdict(review)],
            run,
            growth=review.decision == "allow",
        )

    def _view(self, db: sqlite3.Connection, preview_id: str, preview: Preview) -> Object:
        ledger.recheck(db, [preview.grant], "intake")
        records = []
        seen: dict[str, int] = {}
        valid = [c for c in preview.rows if c.reason is None]
        for index, c in enumerate(preview.rows, 1):
            existing = None
            earlier = None
            if c.sha256:
                found = db.execute(
                    "SELECT id FROM demos WHERE sha256=? AND size=?", (c.sha256, c.size)
                ).fetchone()
                existing = found[0] if found else None
                earlier = seen.get(c.sha256)
                seen.setdefault(c.sha256, index)
            records.append(
                {
                    "ordinal": index,
                    "member": c.member if c.member >= 0 else None,
                    "bytes": c.size,
                    "map_name": c.header.map_name if c.header else None,
                    "build": c.header.build if c.header else None,
                    "reason": c.reason,
                    "existing": existing,
                    "same_as": earlier,
                }
            )
        total = sum(c.size for c in valid)
        request = Request("demos", total, max((c.size for c in valid), default=0), MIB)
        held = dict(db.execute("SELECT category,SUM(peak) FROM holds GROUP BY category"))
        free = self.book.budget._free()
        remaining = free - sum(held.values()) - request.peak
        issue = None
        try:
            assess(
                self.book.profile,
                request,
                free=free,
                used=usage(self.book.root, "demos"),
                held=held,
            )
        except Refused:
            issue = "storage_pressure"
        if not valid:
            issue = "no_candidates"
        return {
            "id": preview_id,
            "source": preview.grant.source,
            "items": records,
            "eligible": len(valid),
            "bytes": total,
            "peak": request.peak,
            "remaining": remaining,
            "reserve": self.book.profile.reserve,
            "issue": issue,
            "ttl_seconds": max(0, int(preview.until - monotonic())),
        }

    def preview(self, owner: str, key: str, source: str, revision: int) -> Object:
        hashed, fingerprint = _identity(key, ["preview", source, revision])
        preview_id = digest(encoded([owner, hashed]))[:32]
        with self.book.read() as db:
            grant, ids = _check_support(db, source, revision)
        cancelled = Event()
        with self.lock:
            now = monotonic()
            self._previews = {k: v for k, v in self._previews.items() if v.until > now}
            previous = self._previews.get(preview_id)
            if previous and previous.fingerprint != fingerprint:
                raise Fault("key_conflict")
            if not previous:
                if source in self._active:
                    raise Fault("worker_busy")
                self._active[source] = (owner, hashed, cancelled)
        if previous:
            with self.book.read() as db:
                return self._view(db, preview_id, previous)
        try:
            rows = self.supervisor.inspect(ids, grant, cancelled.is_set)
            preview = Preview(
                owner, fingerprint, grant, rows, monotonic() + LIMITS.selection_seconds
            )
            with self.book.read() as db:
                result = self._view(db, preview_id, preview)
            with self.lock:
                if cancelled.is_set():
                    raise Fault("cancelled")
                if len(self._previews) >= 32:
                    self._previews.pop(next(iter(self._previews)))
                self._previews[preview_id] = preview
            return result
        finally:
            with self.lock:
                self._active.pop(source, None)

    def cancel_preview(self, owner: str, key: str, source: str) -> None:
        hashed, _ = _identity(key, ["cancel", source])
        with self.lock:
            active = self._active.get(identifier(source))
            if active and active[:2] == (owner, hashed):
                active[2].set()

    def start(
        self,
        owner: str,
        key: str,
        source: str,
        revision: int,
        preview_id: str,
        ordinals: list[int] | None = None,
    ) -> Object:
        def run(db: sqlite3.Connection) -> tuple[str, int]:
            if self.supervisor.fault:
                raise Fault("recovery_required", 503)
            with self.lock:
                preview = self._previews.get(identifier(preview_id))
            if not preview or preview.owner != owner or preview.until <= monotonic():
                raise Fault("preview_expired", 410)
            grant, ids = _check_support(db, source, revision)
            if grant != preview.grant:
                raise Fault("preview_changed")
            resolve(self.book.root, ids)
            rows = preview.rows
            selected = None
            if ordinals is not None:
                selected = set(ordinals)
                available = {i for i, c in enumerate(rows, 1) if c.reason is None}
                if not selected or not selected <= available or len(selected) != len(ordinals):
                    raise Fault("invalid_selection", 422)
                rows = [c for i, c in enumerate(rows, 1) if i in selected]
            view = self._view(db, preview_id, replace(preview, rows=rows))
            if view["issue"]:
                raise Fault(view["issue"])
            return scheduler.enqueue(db, grant, preview.rows, preview_id, selected), 1

        return self._command(key, ["import", source, revision, preview_id, ordinals], run)

    def control(self, key: str, item: str, revision: int, action: str) -> Object:
        def run(db: sqlite3.Connection) -> tuple[str, int]:
            if action == "retry":
                row = scheduler.row_for(db, item)
                ledger.recheck(db, [scheduler.grant_for(row)], "intake")
                resolve(self.book.root, [row["identity"]])
            return item, scheduler.control(db, item, action, revision)

        return self._command(key, ["item", item, action, revision], run, growth=action == "retry")
