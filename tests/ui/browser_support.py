"""Private, disposable browser session. Requires an existing Playwright Chromium."""

from __future__ import annotations

import re
import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from playwright.sync_api import BrowserContext, Page, expect, sync_playwright

ROOT = Path(__file__).resolve().parents[2]
QA = ROOT / ".runtime/qa"


class LocalService:
    def __init__(self, process: subprocess.Popen[str]):
        self.process = process
        assert process.stdout
        self.origin = process.stdout.readline().strip()
        if not re.fullmatch(r"http://127\.0\.0\.1:\d+", self.origin):
            raise RuntimeError("No local test service. Check the preflight and storage budget.")

    def pair(self, page: Page, path: str = "/") -> None:
        page.goto(self.origin + path)
        expect(page.get_by_label("Pairing code")).to_be_visible()
        pipe, answer = self.process.stdin, self.process.stdout
        assert pipe and answer
        pipe.write("p")
        pipe.flush()
        # No traces, URLs, persistent browser profile or snapshots of credentials.
        page.locator("#code").fill(answer.readline().strip())
        page.get_by_role("button", name="Connect", exact=True).click()
        expect(page.get_by_text("Connected", exact=True)).to_be_visible(timeout=12000)


@contextmanager
def server(*, timed: bool = False, intake: bool = False) -> Iterator[LocalService]:
    profile = ".venv/Scripts/python.exe" if sys.platform == "win32" else ".venv/bin/python"
    args = [str(ROOT / profile), "-B", str(Path(__file__).with_name("serve_console.py"))]
    if timed:
        args.append("--timed")
    if intake:
        args.append("--intake")
    with subprocess.Popen(
        args,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        cwd=ROOT,
    ) as proc:
        try:
            yield LocalService(proc)
        finally:
            assert proc.stdin
            proc.stdin.close()
            try:
                result = proc.wait(timeout=30)
            except subprocess.TimeoutExpired:
                proc.terminate()
                proc.wait(timeout=10)
                raise
            if result and sys.exc_info()[0] is None:
                raise RuntimeError("Test service failed to exit cleanly")


@contextmanager
def browser_session(service: LocalService) -> Iterator[BrowserContext]:
    with sync_playwright() as api:
        browser = api.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 1366, "height": 768},
            reduced_motion="reduce",
            service_workers="block",
        )
        context.set_default_timeout(8000)
        violations: list[str] = []

        def guard(route):
            if route.request.url.startswith(service.origin + "/"):
                route.continue_()
            else:
                violations.append("external request")
                route.abort()

        context.route("**/*", guard)
        context.on(
            "page", lambda page: page.on("pageerror", lambda _: violations.append("page error"))
        )
        try:
            print("Chromium", browser.version, flush=True)
            yield context
            assert not violations, violations
        finally:
            context.close()
            browser.close()


def navigate(page: Page, label: str) -> None:
    menu = page.get_by_role("navigation", name="Workspaces")
    if not menu.is_visible():
        page.get_by_role("button", name="Open navigation").click()
    menu.get_by_role("link", name=label, exact=True).click()
    expect(page.get_by_role("heading", level=1, name=label, exact=True)).to_be_visible()


def assert_width(page: Page) -> None:
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), (
        "Page overflow"
    )


def screenshot(page: Page, name: str) -> None:
    assert re.fullmatch(r"[a-z0-9-]+", name)
    assert page.locator("#code").count() == 0 or not page.locator("#code").input_value()
    page.screenshot(path=QA / (name + ".png"), animations="disabled")
