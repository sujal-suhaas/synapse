"""Drive real loopback HTTP and WebSocket traffic over isolated synthetic workspaces."""

from __future__ import annotations

import http.client
import json
import socket
import time
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from threading import Thread

import pytest
from websockets.exceptions import ConnectionClosedError, InvalidStatus
from websockets.sync.client import connect

from synapse.api.launcher import server_for
from synapse.api.service import build
from synapse.api.session import Sessions
from synapse.core.jobs.domain import Object, uid
from synapse.core.resources import Profile, Reservations
from synapse.storage.catalog import Catalog

LIMITS = Profile.load(Path("configs/hardware/laptop.json"))


class Browser:
    def __init__(self, sessions: Sessions):
        self.session = sessions
        self.port = int(sessions.host.split(":")[1])
        self.url = "ws://" + sessions.host + "/api/v1/events"
        self.cookie = ""
        self.csrf = ""
        self.headers: Object = {}

    def call(
        self,
        route: str,
        method: str = "GET",
        body: object = None,
        *,
        key: str | None = None,
        revision: int | None = None,
        headers: Object | None = None,
        raw: bytes | None = None,
        expected: int = 200,
    ) -> Object:
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        fields = {
            "Origin": self.session.origin,
            "Content-Type": "application/json",
            "Cookie": self.cookie,
            "X-Synapse-CSRF": self.csrf,
        }
        if key is not None:
            fields["Idempotency-Key"] = key
        if revision is not None:
            fields["If-Match"] = f'"r{revision}"'
        if headers:
            fields.update(headers)
        try:
            conn.request(
                method,
                "/api/v1" + route,
                body=raw if raw is not None else (json.dumps(body) if body is not None else None),
                headers=fields,
            )
            response = conn.getresponse()
            self.headers = dict(response.getheaders())
            assert response.getheader("cache-control") == "no-store"
            assert response.status == expected, (response.status, route)
            if response.status >= 400:
                assert response.getheader("content-type").startswith("application/problem+json")
            return json.loads(response.read())
        finally:
            conn.close()

    def pair(self) -> None:
        session = self.call("/pair", "POST", {"code": self.session.issue()})
        self.csrf = session["csrf"]
        header = self.headers.pop("set-cookie")
        assert "httponly" in header.lower() and "samesite=strict" in header.lower()
        self.cookie = header.split(";")[0]

    def events(self, origin: str | None = None):
        return connect(
            self.url,
            origin=origin or self.session.origin,
            proxy=None,
            additional_headers={"Cookie": self.cookie},
            open_timeout=3,
            close_timeout=2,
        )


@contextmanager
def service(root: Path, *, lifetime: int = 60) -> Iterator[Browser]:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        sessions = Sessions(port, lifetime=lifetime)
        server = server_for(build(Catalog(root, LIMITS), sessions, interval=0.04), port)
        thread = Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        try:
            start = time.monotonic()
            while not server.started:
                assert thread.is_alive() and time.monotonic() - start < 10, "service did not start"
                time.sleep(0.025)
            yield Browser(sessions)
        finally:
            server.should_exit = True
            thread.join(15)
            assert not thread.is_alive()


@pytest.fixture(autouse=True)
def available(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(Reservations, "_free", lambda _: 300_000_000_000)


@pytest.fixture
def browser(tmp_path: Path) -> Iterator[Browser]:
    with service(tmp_path) as client:
        yield client


def test_local_client(tmp_path: Path, browser: Browser) -> None:
    def fetch(route: str, status: int, mime: str | None = None) -> bytes:
        conn = http.client.HTTPConnection("127.0.0.1", browser.port, timeout=5)
        try:
            conn.request("GET", route)
            response = conn.getresponse()
            assert response.status == status, route
            assert response.getheader("cache-control") == "no-store"
            assert response.getheader("x-frame-options") == "DENY"
            assert response.getheader("x-content-type-options") == "nosniff"
            if mime:
                assert response.getheader("content-type").startswith(mime)
            return response.read()
        finally:
            conn.close()

    assert b"client_unavailable" in fetch("/", 503)
    dist = tmp_path / "frontend" / "dist"
    assets = dist / "assets"
    assets.mkdir(parents=True)
    (dist / "index.html").write_bytes(b"entry")
    (dist / "mark.svg").write_bytes(b"icon")
    (assets / "index-Dxa_02.css").write_bytes(b"style")
    (assets / "index-a0.js").write_bytes(b"script")
    (assets / "private.json").write_bytes(b"private-data")
    for route in ("/", "/jobs", "/inspector", "/unknown-route"):
        assert fetch(route, 200, "text/html") == b"entry"
    assert fetch("/assets/index-Dxa_02.css", 200, "text/css") == b"style"
    assert fetch("/assets/index-a0.js", 200, "text/javascript") == b"script"
    assert fetch("/mark.svg", 200, "image/svg+xml") == b"icon"
    for path in (
        "/assets/private.json",
        "/assets/index-a0.js.map",
        "/assets/..%5cindex.html",
        "/%2e%2e/.env",
        "/.runtime",
        "/configs/local/host.json",
        "/index.html",
    ):
        assert b"private-data" not in fetch(path, 404)
    fetch("/api/v1/jobs", 401)
    browser.pair()
    browser.call("/missing", expected=404)
    browser.call("/missing", "POST", {}, expected=404)
    browser.call("/system", "POST", {}, expected=405)


def test_read_only_operating_views(browser: Browser) -> None:
    for route in ("/project", "/hardware", "/storage"):
        browser.call(route, expected=401)
    browser.pair()
    for route in ("/project", "/hardware", "/storage"):
        browser.call(route, "POST", {}, expected=405)
    system = browser.call("/system")
    assert all(system["capabilities"][k] is None for k in ("storage", "project", "hardware"))
    browser.call("/hardware?limit=301", expected=422)
    browser.call("/hardware?after=-1", expected=422)
    browser.call("/hardware?after=1&after=2", expected=422)
    deadline = time.monotonic() + 8
    while not (data := browser.call("/hardware?limit=1"))["items"]:
        assert time.monotonic() < deadline
        time.sleep(0.05)
    frame = data["items"][0]
    assert frame["recorded_at"] and frame["sequence"] == data["sequence"]
    assert frame["missing"]["gpu_power_w"] == "selection_missing"
    assert frame["gpu_power_w"] is None
    old = browser.call("/settings")
    browser.call("/settings", "PATCH", {"sample_seconds": 1}, key=uid(), revision=old["revision"])
    while browser.call("/hardware?limit=1")["sample_seconds"] != 1:
        assert time.monotonic() < deadline
        time.sleep(0.05)
    page = browser.call("/hardware?after=" + str(frame["sequence"]))
    assert page["items"] and page["items"][0]["sequence"] == frame["sequence"] + 1
    assert not page["reset"]
    assert browser.call("/hardware?after=999999&limit=1")["reset"]
    first = browser.call("/storage")
    assert first["volume"] == "project" and len(first["categories"]) == 7
    while (data := browser.call("/storage"))["scanning"]:
        assert time.monotonic() < deadline
        time.sleep(0.05)
    assert data["measured_at"] and not data["stale"]
    project = browser.call("/project")
    assert not project["tasks"] and project["source"] == "unavailable"
    assert not any(key in json.dumps(project) for key in ("host.json", "csrf", "HOME"))


def test_boundary_and_expiration(browser: Browser) -> None:
    assert browser.call("/snapshot", expected=401)["code"] == "session_required"
    code = browser.session.issue()
    browser.call(
        "/pair",
        "POST",
        {"code": code},
        headers={"Origin": "http://different.invalid"},
        expected=403,
    )
    browser.call("/pair", "POST", {"code": code})
    browser.call("/pair", "POST", {"code": code}, expected=401)
    with pytest.raises(InvalidStatus), browser.events():
        pytest.fail("unauthenticated subscription")
    browser.pair()
    with pytest.raises(InvalidStatus), browser.events("http://different.invalid"):
        pytest.fail("foreign subscriber")
    browser.call("/session", headers={"Host": "localhost:80"}, expected=403)
    browser.call("/session", headers={"Sec-Fetch-Site": "cross-site"}, expected=403)
    browser.call(
        "/diagnostics", "POST", {"preset": "quick"}, headers={"X-Synapse-CSRF": ""}, expected=403
    )
    browser.call("/sign-out", "POST", {"unexpected": 1}, expected=422)
    browser.call("/sign-out", "POST", {})
    browser.call("/session", expected=401)


def test_reject_ambiguous_commands(browser: Browser) -> None:
    browser.pair()
    for raw, status in [
        (b'{"preset":"quick","preset":"extended"}', 400),
        (b'{"preset":"quick","path":"private-name"}', 422),
        (b'{"preset":NaN}', 400),
        (b'{"preset":1e333}', 400),
        (b"[]", 400),
        (b"{", 400),
        (b"\xff", 400),
        (b" " * 262145, 413),
    ]:
        outcome = browser.call("/diagnostics", "POST", key=uid(), raw=raw, expected=status)
        assert "private-name" not in str(outcome)
    browser.call("/diagnostics", "POST", {"preset": "quick"}, expected=422)
    browser.call(
        "/diagnostics",
        "POST",
        {"preset": "quick"},
        headers={"Content-Type": "text/plain"},
        expected=415,
    )
    browser.call("/jobs?limit=2&limit=3", expected=422)
    browser.call("/jobs?limit=201", expected=422)
    browser.call("/training", "POST", {}, key=uid(), expected=404)
    assert browser.call("/snapshot")["total"] == 0


def test_two_clients_and_revision_conflicts(browser: Browser) -> None:
    browser.pair()
    peer = Browser(browser.session)
    peer.pair()
    before = browser.call("/settings")
    assert browser.headers.get("etag") == '"r1"'
    key = uid()
    patch = {"compact": True}
    browser.call("/settings", "PATCH", patch, key=key, expected=428)
    ack = browser.call("/settings", "PATCH", patch, key=key, revision=1)
    assert peer.call("/settings", "PATCH", patch, key=key, revision=1) == ack
    peer.call("/settings", "PATCH", {"compact": False}, key=key, revision=1, expected=409)
    conflict = peer.call("/settings", "PATCH", patch, key=uid(), revision=1, expected=412)
    assert conflict["current_revision"] == 2
    assert not before["compact"] and peer.call("/snapshot")["settings"]["compact"]
    for invalid in (
        {"compact": None},
        {"compact": 1},
        {"sample_seconds": 0},
        {"root": "system"},
        {},
    ):
        browser.call("/settings", "PATCH", invalid, key=uid(), revision=2, expected=422)


def test_replay_and_disconnect(browser: Browser) -> None:
    browser.pair()
    start = browser.call("/snapshot")
    with browser.events() as socket_:
        socket_.send(json.dumps({"after": start["event_cursor"]}))
        key = uid()
        receipt = browser.call("/diagnostics", "POST", {"preset": "quick"}, key=key, expected=202)
        frame = json.loads(socket_.recv(timeout=4))
        assert frame["items"][0]["previous_cursor"] == start["event_cursor"]
    job = receipt["job_id"]
    begin = time.monotonic()
    while browser.call("/jobs/" + job)["state"] != "COMPLETED":
        assert time.monotonic() - begin < 12
        time.sleep(0.05)
    peer = Browser(browser.session)
    peer.pair()
    assert peer.call("/diagnostics", "POST", {"preset": "quick"}, key=key, expected=202) == receipt
    final = peer.call("/snapshot")
    assert final["total"] == 1 and final["jobs"][0]["generation"] == 1
    assert final["jobs"][0]["artifact"]["status"] == "ready"
    events = peer.call("/events?after=" + start["event_cursor"])["items"]
    assert all(
        b["previous_cursor"] == a["cursor"] for a, b in zip(events, events[1:], strict=False)
    )
    assert events[-1]["cursor"] == final["event_cursor"]
    with peer.events() as socket_:
        socket_.send(json.dumps({"after": events[-2]["cursor"]}))
        assert json.loads(socket_.recv(timeout=3))["items"] == [events[-1]]
    peer.call("/events?after=" + uid() + ".0", expected=410)
    peer.call("/events?after=" + final["event_cursor"] + "999", expected=410)
    logs = peer.call("/logs?limit=2")
    assert len(logs["items"]) == 2 and logs["next_cursor"]


def test_restart_receipts_and_expired_socket(tmp_path: Path) -> None:
    key = uid()
    with service(tmp_path, lifetime=1) as first:
        first.pair()
        ack = first.call("/settings", "PATCH", {"compact": True}, key=key, revision=1)
        with first.events() as stream:
            stream.send(json.dumps({"after": first.call("/snapshot")["event_cursor"]}))
            with pytest.raises(ConnectionClosedError) as exc:
                stream.recv(timeout=4)
            assert exc.value.rcvd.code == 4401
        first.call("/snapshot", expected=401)
    with service(tmp_path) as second:
        second.pair()
        assert second.call("/settings", "PATCH", {"compact": True}, key=key, revision=1) == ack
        assert second.call("/settings")["revision"] == 2


def test_live_commands_and_event_expiry(browser: Browser, monkeypatch: pytest.MonkeyPatch) -> None:
    from synapse.storage import views

    browser.pair()
    peer = Browser(browser.session)
    peer.pair()
    initial = browser.call("/snapshot")["event_cursor"]
    key = uid()
    with ThreadPoolExecutor(max_workers=2) as pool:
        receipts = list(
            pool.map(
                lambda tab: tab.call(
                    "/diagnostics", "POST", {"preset": "standard"}, key=key, expected=202
                ),
                [browser, peer],
            )
        )
    assert receipts[0] == receipts[1]
    url = "/jobs/" + receipts[0]["job_id"]

    def wait_state(state: str) -> int:
        start = time.monotonic()
        while True:
            data = browser.call(url)
            if data["state"] == state:
                return data["revision"]
            assert time.monotonic() - start < 10
            time.sleep(0.035)

    rev = wait_state("RUNNING")
    browser.call(
        url + "/commands", "POST", {"action": "pause"}, key=uid(), revision=rev, expected=202
    )
    peer.call(url + "/commands", "POST", {"action": "stop"}, key=uid(), revision=rev, expected=412)
    paused = wait_state("PAUSED")
    peer.call(
        url + "/commands", "POST", {"action": "resume"}, key=uid(), revision=paused, expected=202
    )
    rev = wait_state("RUNNING")
    browser.call(
        url + "/commands", "POST", {"action": "stop"}, key=uid(), revision=rev, expected=202
    )
    stopped = wait_state("STOPPED")
    retry = peer.call(
        url + "/commands", "POST", {"action": "retry"}, key=uid(), revision=stopped, expected=202
    )
    assert browser.call("/jobs/" + retry["job_id"])["parent_id"] == receipts[0]["job_id"]
    monkeypatch.setattr(views, "REPLAY_LIMIT", 1)
    browser.call("/events?after=" + initial, expected=410)
    with browser.events() as stream:
        stream.send(json.dumps({"after": initial}))
        with pytest.raises(ConnectionClosedError) as exc:
            stream.recv(timeout=3)
        assert exc.value.rcvd.code == 4410
    assert browser.call("/snapshot")["total"] == 2
