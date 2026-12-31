"""On a prepared checkout, check the production replay against a completed study."""

from browser_support import assert_width, browser_session, navigate, screenshot, server
from playwright.sync_api import expect


def main():
    with server() as local, browser_session(local) as ctx:
        page = ctx.new_page()
        local.pair(page)
        navigate(page, "Self-play")
        slider = page.get_by_role("slider", name="Duel frame")

        def click(name):
            page.get_by_role("button", name=name, exact=True).click()

        expect(slider).to_have_value("0")
        expect(page.locator(".ar-comparison tbody tr")).to_have_count(15)
        click("Next frame")
        expect(slider).to_have_value("1")
        click("Previous frame")
        click("Play")
        expect(slider).not_to_have_value("0")
        click("Pause")
        slider.press("End")
        expect(page.get_by_role("button", name="Replay", exact=True)).to_be_visible()
        original = page.locator(".ar-teams strong").all_text_contents()
        click("Swap sides")
        expect(page.locator(".ar-teams strong")).to_have_text(original[::-1])
        page.get_by_label("Paired seed").select_option("2")
        expect(slider).to_have_value("0")
        click("Next frame")
        for width in (1366, 1024, 768, 390, 320):
            page.set_viewport_size({"width": width, "height": 880})
            assert_width(page)
            page.locator(".arena").evaluate("el => el.scrollIntoView({block: 'start'})")
            if width in (1366, 390):
                screenshot(page, f"arena-{width}")
        click("G2 vs Anchor")
        expect(page.locator(".ar-teams strong")).to_have_text(["Anchor", "G2"])
        page.route(
            local.origin + "/api/v1/arena",
            lambda route: route.fulfill(json=dict(incomplete=1, studies=[])),
            times=1,
        )
        click("Refresh")
        expect(page.get_by_text("No verified league yet")).to_be_visible()
        click("Refresh")
        expect(slider).to_have_value("0")
        print(
            "Observed historical match, playback, seek, swap, tables, five widths and incomplete recovery."
        )


if __name__ == "__main__":
    main()
