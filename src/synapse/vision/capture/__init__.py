"""One named source. No desktop, device, input or clipboard APIs."""

from dataclasses import dataclass, field
from hashlib import sha256
from typing import Literal

from synapse.datasets.artifacts import encode

SOURCE = "beacon-lane-v1"
INTERVAL = 125000


@dataclass(frozen=True)
class Scope:
    session: str
    family: str
    domain: Literal["fixture", "practice"]
    source: str = SOURCE
    labels: bool = False
    retention: Literal["memory"] = "memory"

    def __post_init__(self) -> None:
        if (
            not self.session
            or not self.family
            or self.source != SOURCE
            or self.domain not in ("fixture", "practice")
            or self.retention != "memory"
            or type(self.labels) is not bool
        ):
            raise ValueError("invalid scope")


@dataclass
class Session:
    scope: Scope
    state: str = field(default="preview", init=False)
    history: list[tuple[str, int]] = field(default_factory=list, init=False)
    _source: object | None = field(default=None, init=False)
    _frames: list[bytes] = field(default_factory=list, init=False)
    _cache: dict[str, bytes] = field(default_factory=dict, init=False)

    def start(self, source: object, approved: bool) -> None:
        if self.state != "preview" or approved is not True or source is None:
            raise PermissionError("explicit start required")
        self._source = source
        self.state = "recording"
        self.history.append(("start", 0))

    def stop(self, reason: str = "stop") -> None:
        if reason not in ("stop", "withdraw", "unsafe"):
            raise ValueError("stop reason")
        if self.state == "blocked" or self.state != "recording" and reason == "stop":
            raise PermissionError("not recording")
        self.history.append((reason, len(self._frames)))
        self._source = None
        self.state = "review" if reason == "stop" else "blocked"
        if self.state == "blocked":
            self._frames.clear()
            self._cache.clear()

    def append(self, source: object, focused: bool, plane: bytes, *, overlay: bool = False) -> None:
        if self.state != "recording":
            raise PermissionError("inactive")
        if (
            source is not self._source
            or focused is not True
            or overlay is not False
            or type(plane) is not bytes
            or len(plane) != 160 * 90
            or len(self._frames) >= 64
        ):
            self.stop("unsafe")
            raise PermissionError("source lost")
        self._frames.append(plane)

    def frame(self, index: int) -> bytes:
        if self.state != "review" or not 0 <= index < len(self._frames):
            raise PermissionError("frame unavailable")
        return self._frames[index]

    def key(self, index: int, transform: str, model: str) -> str:
        frame = self.frame(index)
        if not transform or not model or not self.scope.labels:
            raise PermissionError("label grant required")
        return sha256(
            encode(
                [
                    self.scope.session,
                    self.scope.family,
                    self.scope.domain,
                    self.scope.source,
                    self.scope.labels,
                    self.scope.retention,
                    index,
                    transform,
                    model,
                    sha256(frame).hexdigest(),
                ]
            )
        ).hexdigest()

    def cache(
        self, index: int, transform: str, model: str, embedding: bytes | None = None
    ) -> bytes:
        k = self.key(index, transform, model)
        if embedding is not None:
            if len(embedding) > 65536 or len(self._cache) >= 64 or k in self._cache:
                raise ValueError("cache bound")
            self._cache[k] = embedding
        return self._cache[k]
