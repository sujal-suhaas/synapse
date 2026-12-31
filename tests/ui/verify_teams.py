"""Exercise a built console with existing private HLTV and Crosswind receipts."""

from browser_support import assert_width, browser_session, navigate, screenshot, server
from playwright.sync_api import expect


def main():
    with server() as local, browser_session(local) as ctx:
        page = ctx.new_page()
        local.pair(page)
        endpoint = local.origin + "/api/v1/teams"
        page.route(endpoint, lambda route: route.fulfill(status=409, json={}), times=1)
        navigate(page, "Teams")

        def click(label):
            page.get_by_role("button", name=label, exact=True).click()

        track = page.get_by_role("slider", name="Recorded frame")
        expect(track).to_have_value("0")
        click("Play")
        expect(track).not_to_have_value("0")
        click("Pause")
        track.press("End")
        click("Full map")
        page.get_by_label("Recorded comparison").select_option("specialist")
        page.get_by_text("Training and limits").click()
        expect(page.get_by_text("Three private HLTV", exact=False)).to_be_visible()
        for w in (1366, 1024, 768, 390, 320):
            page.set_viewport_size({"width": w, "height": 900})
            assert_width(page)
            page.evaluate("window.scrollTo(0,0)")
            if w in (1366, 390):
                screenshot(page, f"recorded-teams-{w}")
        page.set_viewport_size({"width": 1366, "height": 900})
        click("Simulation archive")
        click("Retry")
        slider = page.get_by_role("slider", name="Team frame")
        expect(slider).to_have_value("0")
        expect(page.locator(".team-panel")).to_have_count(2)
        expect(page.locator(".team-list button")).to_have_count(9)
        click("Next frame")
        expect(slider).to_have_value("1")
        click("Previous frame")
        click("Play")
        expect(slider).not_to_have_value("0")
        click("Pause")
        slider.press("End")
        expect(page.get_by_role("button", name="Replay", exact=True)).to_be_visible()
        click("Swap sides")
        expect(page.locator(".ar-teams strong").last).to_contain_text("Shared")
        expect(slider).to_have_value("0")
        page.get_by_label("Team seed").select_option("49")
        page.get_by_label("Team strategy").select_option("8")
        expect(page.locator(".ar-teams strong").last).to_contain_text("New partner + signal")
        page.locator(".team-list button").nth(1).click()
        expect(page.locator(".ar-teams strong").last).to_contain_text("Shared")
        click("Next frame")
        for w in (1366, 1024, 768, 390, 320):
            page.set_viewport_size({"width": w, "height": 900})
            assert_width(page)
            page.evaluate("window.scrollTo(0,0)")
            if w in (1366, 390):
                screenshot(page, f"teams-{w}")
        page.route(
            endpoint,
            lambda route: route.fulfill(status=200, body="null", content_type="application/json"),
        )
        page.route(
            endpoint + "/recorded",
            lambda route: route.fulfill(status=200, body="null", content_type="application/json"),
        )
        page.reload()
        expect(page.get_by_text("No recorded study yet")).to_be_visible()
        click("Simulation archive")
        expect(page.get_by_text("No team study yet")).to_be_visible()
        print(
            "Teams, retry, play, pause, scrub, side swap, partner change, empty state and five widths passed."
        )


if __name__ == "__main__":
    main()
