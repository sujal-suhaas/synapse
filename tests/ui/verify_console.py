"""Exercise the production console against an isolated, normally paced CPU worker."""

from __future__ import annotations

import argparse
import re
import time

from browser_support import assert_width, browser_session, navigate, screenshot, server
from playwright.sync_api import BrowserContext, Page, Route, expect


def monitoring(page: Page, preview: bool) -> None:
    navigate(page, "Storage")
    expect(page.get_by_text("Inventory measured at", exact=False)).to_be_visible(timeout=35000)
    expect(page.locator(".categories tbody tr")).to_have_count(7)
    page.get_by_label("Exact bytes").check()
    expect(page.locator(".capacity strong").first).to_contain_text(" B")
    if preview:
        screenshot(page, "storage")
    page.set_viewport_size({"width": 320, "height": 568})
    assert_width(page)
    page.get_by_label("Exact bytes").focus()
    page.keyboard.press("Tab")
    region = page.get_by_role("region", name="Storage categories")
    expect(region).to_be_focused()
    page.keyboard.press("ArrowRight")
    page.wait_for_timeout(300)
    assert region.evaluate("element=>element.scrollLeft>0")
    navigate(page, "Project")
    expect(page.locator(".milestones h2")).to_contain_text("Phase 15")
    expect(page.locator(".milestones > .task-list > li")).to_have_count(3)
    page.locator(".all-phases > summary").click()
    expect(page.locator(".all-phases .task-list li")).to_have_count(63)
    assert_width(page)
    page.set_viewport_size({"width": 1366, "height": 768})
    if preview:
        screenshot(page, "plan")
    navigate(page, "Hardware")
    slider = page.get_by_role("slider", name="Inspect sample")
    expect(slider).to_have_attribute("max", re.compile("^(?:[3-9]|[1-9][0-9]+)$"), timeout=15000)
    slider.focus()
    page.keyboard.press("Home")
    expect(slider).to_have_value("0")
    page.keyboard.press("ArrowRight")
    expect(slider).to_have_value("1")
    picked = page.locator(".legend time").get_attribute("datetime")
    page.get_by_role("button", name="Details", exact=True).click()
    drawer = page.get_by_role("dialog")
    expect(drawer.locator(".sensor-list time")).to_have_attribute("datetime", picked)
    expect(drawer.get_by_text("verified CPU temperature sensor", exact=False)).to_be_visible()
    page.keyboard.press("Escape")
    expect(page.get_by_role("button", name="Details", exact=True)).to_be_focused()
    page.get_by_role("button", name="Table", exact=True).click()
    assert page.locator(".sample-table tbody tr").count() >= 4
    expect(page.locator('tr[data-picked="true"] button')).to_have_attribute("aria-pressed", "true")
    page.get_by_role("button", name="Chart", exact=True).click()
    slider.focus()
    page.keyboard.press("End")
    expect(page.locator(".fresh")).to_have_text("Live")
    for w, h in ((1920, 1080), (1366, 768), (960, 540), (683, 384), (390, 844), (320, 568)):
        page.set_viewport_size({"width": w, "height": h})
        page.evaluate(
            "()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done())))"
        )
        assert_width(page)
        assert page.locator(".x-axis span").evaluate_all(
            """labels => labels.length>=2 && labels.every((n,i) => i===0 ||
                n.getBoundingClientRect().left >= labels[i-1].getBoundingClientRect().right+3)"""
        ), f"Time labels overlap at {w}"
        if w == 1920:
            width = page.get_by_role("slider", name="Detail width", exact=False)
            width.focus()
            page.keyboard.press("ArrowRight")
            expect(width).to_have_value("380")
        if preview:
            screenshot(page, f"hardware-{w}")
    page.set_viewport_size({"width": 1366, "height": 768})
    print("Storage, plan, sensor details, timeline, table and axis spacing verified.", flush=True)


def lost_receipt(page: Page, origin: str) -> None:
    # Commit the first local write but simulate loss of the response. The browser
    # must recover the same receipt and there must be only one job.
    url = origin + "/api/v1/diagnostics"
    attempts = 0

    def lose(route: Route) -> None:
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            result = route.fetch()
            assert result.status == 202
            result.dispose()
            route.abort()
        else:
            route.continue_()

    page.route(url, lose)
    try:
        start(page)
        expect(page.locator("article.job")).to_have_count(1)
        assert attempts == 2
    finally:
        page.unroute(url, lose)


def reconnect(page: Page, origin: str) -> None:
    url = origin + "/api/v1/snapshot"

    def outage(route: Route) -> None:
        route.abort()

    job = page.locator("article.job").filter(has_text="Running")
    blocks = int(job.locator("progress").get_attribute("value"))
    page.route(url, outage)
    try:
        expect(page.get_by_text("Reconnecting", exact=True)).to_be_visible(timeout=6000)
        expect(page.get_by_role("button", name="New motion check")).to_be_disabled()
        expect(job.get_by_role("button", name="Pause")).to_be_disabled()
        page.wait_for_timeout(900)
    finally:
        page.unroute(url, outage)
    expect(page.get_by_text("Connected", exact=True)).to_be_visible(timeout=9000)
    assert int(job.locator("progress").get_attribute("value")) > blocks
    expect(page.get_by_role("button", name="New motion check")).to_be_enabled()
    print("Lost receipt, stale control lockout and event catch-up verified.", flush=True)


def keyboard(page: Page, preview: bool) -> None:
    for width, height in (
        (1920, 1080),
        (1366, 768),
        (1280, 640),
        (683, 384),
        (390, 640),
        (390, 844),
        (320, 568),
    ):
        page.set_viewport_size({"width": width, "height": height})
        assert_width(page)
        if width > 950:
            page.get_by_role("link", name="Jobs", exact=True).focus()
        else:
            menu = page.get_by_role("button", name="Open navigation")
            menu.focus()
            page.keyboard.press("Enter")
            expect(page.get_by_role("dialog")).to_be_visible()
            page.keyboard.press("Escape")
            expect(menu).to_be_focused()
            page.keyboard.press("Enter")
            page.get_by_role("navigation").get_by_role("link", name="Jobs", exact=True).focus()
        # Check before any click can scroll the link into view.
        arena = page.get_by_role("navigation").get_by_role("link", name="Self-play", exact=True)
        expect(arena).to_be_in_viewport(ratio=1)
        teams = page.get_by_role("navigation").get_by_role("link", name="Teams", exact=True)
        expect(teams).to_be_in_viewport(ratio=1)
        page.keyboard.press("Enter")
        expect(page.get_by_role("heading", name="Jobs", exact=True)).to_be_visible()
        expect(page.locator("#main")).to_be_focused()
        start = page.get_by_role("button", name="New motion check")
        expect(start).to_be_enabled()
        page.keyboard.press("Tab")
        # Active resource warnings precede the job form in keyboard order.
        notices = page.locator('#main > .notice[role="alert"] a')
        for link in notices.all():
            if link.evaluate("a => a === document.activeElement"):
                page.keyboard.press("Tab")
        expect(start).to_be_focused()
        page.keyboard.press("Enter")
        expect(page.get_by_role("dialog")).to_be_visible()
        assert_width(page)
        if preview and width == 1366:
            screenshot(page, "launch")
        page.keyboard.press("Escape")
        expect(start).to_be_focused()
        navigate(page, "Project")
        navigate(page, "Self-play")
        assert_width(page)
        navigate(page, "Overview")
        expect(page.get_by_role("heading", name="Overview", exact=True)).to_be_visible()
        assert_width(page)
    page.set_viewport_size({"width": 1366, "height": 768})
    style = page.get_by_role("button", name="New motion check").evaluate(
        "b=>getComputedStyle(b).transitionDuration"
    )
    assert set(style.split(", ")) == {"0s"}
    print("Keyboard, routes, reduced motion and widths verified.", flush=True)


def preferences(ctx: BrowserContext, page: Page, origin: str, preview: bool) -> None:
    navigate(page, "Settings")
    limit = page.get_by_label("GPU temperature alert", exact=False)
    limit.fill("81")
    expect(page.get_by_role("button", name="Review changes")).to_be_disabled()
    limit.fill("77")
    if preview:
        screenshot(page, "settings")
    other = ctx.new_page()
    other.goto(origin + "/settings")
    other.get_by_label("Compact layout", exact=False).check()
    other.get_by_role("button", name="Review changes").click()
    other.get_by_role("button", name="Save preferences").click()
    expect(other.get_by_text("Saved revision 2")).to_be_visible()
    expect(page.get_by_text("Preferences changed in another tab")).to_be_visible()
    expect(limit).to_have_value("77")
    page.get_by_role("button", name="Keep my edits").click()
    expect(page.get_by_label("Compact layout", exact=False)).to_be_checked()
    page.get_by_role("button", name="Review changes").click()
    page.get_by_role("button", name="Save preferences").click()
    expect(page.get_by_text("Saved revision 3")).to_be_visible()
    expect(other.get_by_label("GPU temperature alert", exact=False)).to_have_value("77")
    other.close()
    print("Validation and two-tab conflict handling verified.", flush=True)


def start(page: Page) -> None:
    page.get_by_role("button", name="New motion check").click()
    page.get_by_role("button", name="Start check").click()
    expect(page.get_by_role("dialog")).to_have_count(0)


def workflow(ctx: BrowserContext, page: Page, origin: str, preview: bool) -> Page:
    navigate(page, "Jobs")
    lost_receipt(page, origin)
    running = page.locator("article.job").filter(has_text="Running")
    expect(running).to_have_count(1, timeout=14000)
    reconnect(page, origin)
    start(page)
    queued = page.locator("article.job").filter(has_text="Queued")
    expect(queued.get_by_text("Queue position 1")).to_be_visible()
    if preview:
        screenshot(page, "queue")
    queued.get_by_role("button", name="Stop", exact=True).click()
    page.get_by_role("button", name="Cancel").click()
    expect(queued).to_have_count(1)
    queued.get_by_role("button", name="Stop", exact=True).click()
    page.get_by_role("button", name="Stop job").click()
    expect(page.get_by_role("button", name="Retry", exact=True)).to_have_count(1)
    running.get_by_role("button", name="Pause").click()
    expect(page.locator("article.job").get_by_text("Paused", exact=True)).to_be_visible()
    page.get_by_role("button", name="Resume", exact=True).click()
    expect(running).to_have_count(1, timeout=14000)
    job_id = running.locator(".job-name code").inner_text()
    before_close = int(running.locator("progress").get_attribute("value"))
    page.close()
    # Wait at least two normal block boundaries without any open tab.
    time.sleep(1.5)
    page = ctx.new_page()
    page.goto(origin + "/jobs")
    same = page.locator("article.job").filter(has_text=job_id)
    expect(same.get_by_text("Running", exact=True)).to_be_visible()
    assert int(same.locator("progress").get_attribute("value")) > before_close
    page.get_by_role("button", name="Retry", exact=True).click()
    page.get_by_role("button", name="Start new attempt").click()
    expect(page.get_by_text("Queue position 1")).to_be_visible()
    queued = page.locator("article.job").filter(has_text="Queued")
    queued.get_by_role("button", name="Stop", exact=True).click()
    page.get_by_role("button", name="Stop job").click()
    expect(page.get_by_role("button", name="Retry", exact=True)).to_have_count(2)
    expect(same.get_by_text("Completed", exact=True)).to_be_visible(timeout=25000)
    expect(same.get_by_text("mean absolute error", exact=False)).to_be_visible()
    same.locator("summary").click()
    if preview:
        screenshot(page, "result")
    page.get_by_label("Filter jobs").fill("invalid")
    expect(page.get_by_text("No matches")).to_be_visible()
    page.get_by_role("button", name="Clear filters").click()
    expect(page.locator("article.job")).to_have_count(3)
    page.set_viewport_size({"width": 390, "height": 844})
    assert_width(page)
    page.set_viewport_size({"width": 1366, "height": 768})
    print("Queue, stop, pause, resume, tab closure, retry and output verified.", flush=True)
    return page


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--preview", action="store_true", help="Keep private layout checks in .runtime/qa."
    )
    preview = p.parse_args().preview
    with server() as local, browser_session(local) as ctx:
        page = ctx.new_page()
        page.goto(local.origin + "/training")
        expect(page.locator("#code")).to_be_visible()
        if preview:
            screenshot(page, "pairing")
        local.pair(page, "/training")
        expect(page.get_by_role("heading", name="Training", exact=True)).to_be_visible()
        page.get_by_role("link", name="Overview", exact=True).click()
        expect(page.get_by_text("Ready for a motion check")).to_be_visible()
        if preview:
            screenshot(page, "overview")
        keyboard(page, preview)
        preferences(ctx, page, local.origin, preview)
        monitoring(page, preview)
        page = workflow(ctx, page, local.origin, preview)
        page.get_by_role("button", name="Sign out", exact=True).click()
        page.get_by_role("dialog").get_by_role("button", name="Sign out", exact=True).click()
        expect(page.locator("#code")).to_be_visible()
        print("Sign-out and local-only browser checks passed.")


if __name__ == "__main__":
    main()
