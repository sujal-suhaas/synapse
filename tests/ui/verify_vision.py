"""Use a generated lane, synthetic focus changes and an isolated browser context."""

from datetime import UTC, datetime, timedelta

from browser_support import assert_width, browser_session, navigate, screenshot, server
from playwright.sync_api import expect


def main():
    with server() as local, browser_session(local) as ctx:
        page = ctx.new_page()
        local.pair(page)
        navigate(page, "Datasets")
        page.get_by_role("button", name="Vision", exact=True).click()
        start = page.get_by_role("button", name="Start recording", exact=True)
        grant = page.get_by_role("checkbox", name="I consent", exact=False)
        status = page.locator(".practice-view [role=status]")
        expect(start).to_be_disabled()
        expect(page.locator(".encoder-rows strong")).to_have_count(3)
        page.get_by_label("Validation resolution").select_option("416")
        expect(page.locator(".encoder-rows")).to_contain_text("/128 correct")
        page.get_by_label("Validation resolution").select_option("160")
        for w in (1366, 1024, 768, 390, 320):
            page.set_viewport_size({"width": w, "height": 900})
            assert_width(page)
            if w in (1366, 390):
                screenshot(page, f"vision-{w}")
        page.set_viewport_size({"width": 1366, "height": 900})
        writes = []
        page.on("request", lambda req: writes.append(req.method) if req.method != "GET" else None)
        # A simulated clock and fresh canvas exercise supervision without any external source.
        page.clock.install()
        page.clock.pause_at(datetime.now(UTC) + timedelta(seconds=1))
        grant.check()
        start.click()
        page.clock.run_for(200)
        expect(status).to_have_text("Recording")
        page.evaluate("window.dispatchEvent(new Event('blur'))")
        expect(status).to_have_text("Stopped")
        expect(start).to_be_disabled()
        grant.check()
        start.click()
        page.clock.run_for(200)
        page.locator(".practice canvas").evaluate("e=>e.replaceWith(e.cloneNode())")
        expect(status).to_have_text("Stopped")
        expect(start).to_be_disabled()
        page.get_by_role("button", name="Pilot", exact=True).click()
        page.get_by_role("button", name="Vision", exact=True).click()
        page.get_by_role("checkbox", name="Include generated", exact=False).check()
        grant.check()
        start.click()
        page.clock.run_for(4100)
        expect(status).to_have_text("Review")
        slider = page.get_by_role("slider", name="Practice frame")
        expect(slider).to_have_attribute("max", "31")
        slider.press("End")
        expect(page.locator(".practice-view")).to_contain_text("Right")
        page.get_by_role("button", name="Withdraw and clear").click()
        expect(slider).to_have_count(0)
        expect(status).to_have_text("Withdrawn")
        expect(start).to_be_disabled()
        grant.check()
        start.click()
        page.clock.run_for(250)
        page.get_by_role("button", name="Stop now", exact=True).click()
        expect(status).to_have_text("Review")
        expect(page.locator(".practice-view")).to_contain_text("Labels off")
        assert not writes
        print(
            "Synthetic preview, denial, focus loss, replacement, scoped labels, timeout, withdrawal, stop, offline review and five widths passed."
        )


if __name__ == "__main__":
    main()
