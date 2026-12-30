"""Exercise a private Chromium session against generated files. No real input access."""

from __future__ import annotations

import sys
from uuid import uuid4

from browser_support import assert_width, browser_session, navigate, screenshot, server
from playwright.sync_api import Page, Route, expect

CAPTURE = "--preview" in sys.argv


def button(page: Page, name: str):
    return page.get_by_role("button", name=name, exact=True)


def widths(page: Page, stage: str) -> None:
    for w, h in ((1366, 768), (1024, 768), (683, 384), (390, 844), (320, 568)):
        page.set_viewport_size({"width": w, "height": h})
        assert_width(page)
        overflow = page.evaluate(
            """() => [...document.querySelectorAll('dialog[open],.intake button,.intake input:not([type=checkbox]),.pick-list,.demo-detail,.scope-note,.candidate-list,.intake-bar')].filter(e=>e.clientWidth>0 && e.scrollWidth>e.clientWidth+1).map(e=>[e.tagName,e.className,e.clientWidth,e.scrollWidth])"""
        )
        assert not overflow, (stage, w, overflow)
        if CAPTURE and w in (1366, 390):
            screenshot(page, f"intake-{stage}-{w}")
    page.set_viewport_size({"width": 1366, "height": 768})


def review(page: Page, withdraw: bool = False) -> None:
    button(page, "Review permission").click()
    dialog = page.get_by_role("dialog")
    dialog.get_by_role("combobox", name="Decision", exact=True).select_option(
        "withdraw" if withdraw else "allow"
    )
    field = dialog.get_by_label("Evidence reference")
    field.fill("private recording")
    expect(button(page, "Save decision")).to_be_disabled()
    field.fill(uuid4().hex)
    if not withdraw:
        dialog.get_by_label("Evidence basis").select_option("original")
        widths(page, "review")
    dialog.get_by_role("checkbox").check()
    button(page, "Save decision").click()
    expect(dialog).to_have_count(0)
    if withdraw:
        expect(button(page, "Preview files")).to_be_disabled()
    else:
        expect(button(page, "Preview files")).to_be_enabled()


def confirm(page: Page, origin: str) -> None:
    attempts = 0

    def lose(route: Route) -> None:
        nonlocal attempts
        if route.request.method == "POST":
            attempts += 1
            if attempts == 1:
                response = route.fetch()
                assert response.status == 202
                response.dispose()
                route.abort()
                return
        route.continue_()

    path = origin + "/api/v1/imports"
    page.route(path, lose)
    try:
        button(page, "Import selected (3)").click()
        expect(page.locator(".batch")).to_have_count(1)
        assert attempts == 2
    finally:
        page.unroute(path, lose)


def queue(page: Page) -> None:
    expect(page.locator(".import-line")).to_have_count(5)
    expect(page.locator('[data-step="imported"]')).to_have_count(2, timeout=25000)
    expect(page.locator('[data-step="duplicate"]')).to_have_count(1)
    expect(page.locator('[data-step="quarantined"]')).to_have_count(2)
    page.get_by_label("Filter imports").select_option("duplicate")
    expect(page.locator(".import-line")).to_have_count(1)
    page.get_by_label("Filter imports").select_option("")
    widths(page, "queue")
    page.locator('[data-step="duplicate"]').get_by_role("button", name="Inspect").click()
    expect(page.locator(".demo-sha")).to_be_visible()


def queued_controls(page: Page, origin: str) -> None:
    # Hold the shared worker with a real diagnostic so a queued cancel is deterministic.
    other = page.context.new_page()
    other.goto(origin + "/jobs")
    button(other, "New motion check").click()
    other.get_by_role("radio").nth(1).check()
    button(other, "Start check").click()
    running = other.locator("article.job").filter(has_text="Running")
    expect(running).to_have_count(1, timeout=14000)
    confirm(page, origin)
    queued = page.locator('[data-step="queued"]')
    expect(queued).to_have_count(3)
    monitor = button(other, "Open job monitor")
    expect(monitor).to_contain_text("4 active")
    monitor.click()
    expect(other.get_by_text("3 active imports")).to_be_visible()
    other.keyboard.press("Escape")
    queued.last.get_by_role("button", name="Cancel").click()
    cancelled = page.locator('[data-step="cancelled"]')
    expect(cancelled).to_have_count(1)
    expect(monitor).to_contain_text("3 active")
    cancelled.get_by_role("button", name="Retry").click()
    expect(queued).to_have_count(3)
    expect(monitor).to_contain_text("4 active")
    running.get_by_role("button", name="Stop", exact=True).click()
    button(other, "Stop job").click()
    expect(other.locator("article.job").get_by_text("Stopped", exact=True)).to_be_visible()
    other.close()
    print("Shared worker, queue counts, item cancellation and retry passed.", flush=True)


def registry(page: Page) -> None:
    expect(page.locator(".demo-entry")).to_have_count(2)
    expect(page.locator(".map-title")).to_contain_text("Mirage")
    assert len(page.locator(".demo-sha").inner_text()) == 64
    expect(page.get_by_text("Ineligible", exact=True)).to_be_visible()
    page.get_by_label("Sort registry").select_option("map")
    expect(page.locator(".demo-entry").first).to_contain_text("Anubis")
    page.get_by_label("Filter registry").select_option("simulated")
    search = page.get_by_label("Search registry")
    search.fill("MIRAGE")
    expect(page.locator(".demo-entry")).to_have_count(1)
    search.fill("does_not_exist")
    expect(page.get_by_text("No matching demos.")).to_be_visible()
    search.fill("")
    page.locator(".metadata summary").click()
    expect(page.get_by_text("Group review required", exact=True)).to_be_visible()
    widths(page, "registry")


def check_stale_view(page: Page, origin: str) -> None:
    def offline(route: Route) -> None:
        route.fulfill(status=503, json={"detail": "Registry is temporarily unavailable."})

    url = origin + "/api/v1/demos?*"
    page.route(url, offline)
    try:
        button(page, "Refresh").click()
        expect(page.locator(".intake [role=alert]")).to_contain_text(
            "Registry is temporarily unavailable."
        )
        expect(page.locator(".demo-sha")).to_have_count(0)
        expect(button(page, "Add source")).to_be_disabled()
    finally:
        page.unroute(url, offline)
    button(page, "Refresh").click()
    expect(page.locator(".demo-sha")).to_be_visible()
    expect(button(page, "Add source")).to_be_enabled()
    print("Incomplete refresh hid private fields and recovered.", flush=True)


def empty_inbox() -> None:
    with server() as local, browser_session(local) as ctx:
        page = ctx.new_page()
        local.pair(page)
        navigate(page, "Datasets")
        expect(page.get_by_text("Inbox is empty")).to_be_visible()
        expect(button(page, "Register source")).to_be_disabled()
        button(page, "Intake queue").click()
        expect(page.get_by_text("No imports yet")).to_be_visible()
        button(page, "Registry").click()
        expect(page.get_by_text("No registered demos")).to_be_visible()
        print("Empty inbox, queue and registry passed.", flush=True)


def main() -> None:
    empty_inbox()
    with server(intake=True) as local, browser_session(local) as ctx:
        page = ctx.new_page()
        local.pair(page, "/datasets")
        expect(page.get_by_role("heading", level=1, name="Datasets")).to_be_visible()
        expect(button(page, "Register source")).to_be_disabled()
        expect(page.locator(".pick-list label")).to_have_count(4)
        with page.expect_file_chooser() as picker:
            button(page, "Choose files").click()
        picker.value.set_files(
            {"name": "absent.dem", "mimeType": "application/octet-stream", "buffer": b"absent"}
        )
        expect(page.locator(".intake [role=alert]")).to_contain_text("already in demos/inbox")
        expect(button(page, "Register source")).to_be_disabled()
        folder = page.get_by_role("checkbox", name="Session A", exact=False)
        folder.focus()
        page.keyboard.press("Space")
        expect(folder).to_be_checked()
        widths(page, "choose")
        page.get_by_role("combobox", name="Category", exact=True).select_option("simulated")
        button(page, "Register source").click()
        expect(button(page, "Preview files")).to_be_disabled()
        print("Local picker and unknown-permission gate passed.", flush=True)
        review(page)
        widths(page, "sources")
        button(page, "Preview files").click()
        expect(button(page, "Import selected (3)")).to_be_visible(timeout=16000)
        expect(page.locator(".candidate")).to_have_count(5)
        expect(page.locator(".candidate input:disabled")).to_have_count(2)
        expect(page.locator(".dedup")).to_have_count(1)
        page.get_by_label("Select eligible entries").uncheck()
        expect(button(page, "Import selected (0)")).to_be_disabled()
        page.get_by_label("Select eligible entries").check()
        widths(page, "preview")
        queued_controls(page, local.origin)
        queue(page)
        registry(page)
        check_stale_view(page, local.origin)
        print(
            "Preview, exclusions, lost receipt, duplicate, search and five widths passed.",
            flush=True,
        )
        other = ctx.new_page()
        other.goto(local.origin + "/datasets")
        review(other, withdraw=True)
        expect(page.locator(".demo-sha")).to_have_count(0)
        expect(page.get_by_text("No current intake permission.", exact=False)).to_be_visible()
        other.close()
        navigate(page, "Overview")
        expect(page.get_by_text("2 registered demos", exact=False)).to_be_visible()
        page.get_by_role("link", name="Import demos").click()
        expect(button(page, "Preview files")).to_be_disabled()
        print("Two-tab withdrawal, metadata restriction and navigation passed.", flush=True)


if __name__ == "__main__":
    main()
