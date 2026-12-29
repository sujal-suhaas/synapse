"""Short-lived local pairing. Only the trusted launcher can display a fresh code."""

from __future__ import annotations

import secrets
import time
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from threading import Lock

from synapse.core.jobs.domain import Fault

LIFETIME = 3600


@dataclass(frozen=True)
class Session:
    cookie: str
    csrf: str
    deadline: float
    expires_at: str

    def view(self) -> dict[str, str]:
        return {"csrf": self.csrf, "expires_at": self.expires_at}


class Sessions:
    def __init__(self, port: int, *, lifetime: int = LIFETIME) -> None:
        self.host = f"127.0.0.1:{port}"
        self.origin = "http://" + self.host
        self.name = f"synapse_{port}"
        self._lock = Lock()
        self._active: dict[str, Session] = {}
        self._code = ""
        self._attempts = 0
        self._until = 0.0
        self.lifetime = lifetime

    def issue(self) -> str:
        with self._lock:
            self._code = secrets.token_hex(6)
            self._until = time.monotonic() + 300
            self._attempts = 6
            return self._code

    def pair(self, code: str) -> Session:
        with self._lock:
            now = time.monotonic()
            if now >= self._until or self._attempts == 0:
                raise Fault("pairing_expired", 401)
            self._attempts -= 1
            if not secrets.compare_digest(code, self._code):
                raise Fault("pairing_refused", 401)
            self._code = ""
            self._attempts = 0
            self._active = {k: v for k, v in self._active.items() if v.deadline > now}
            if len(self._active) >= 8:
                del self._active[next(iter(self._active))]
            end = datetime.now(UTC) + timedelta(seconds=self.lifetime)
            session = Session(
                secrets.token_urlsafe(32),
                secrets.token_urlsafe(32),
                now + self.lifetime,
                end.isoformat().replace("+00:00", "Z"),
            )
            self._active[session.cookie] = session
            return session

    def lookup(self, value: str | None) -> Session:
        with self._lock:
            session = self._active.get(value or "")
            if session is None or time.monotonic() >= session.deadline:
                raise Fault("session_required", 401)
            return session

    def revoke(self, session: Session) -> None:
        with self._lock:
            self._active.pop(session.cookie, None)
