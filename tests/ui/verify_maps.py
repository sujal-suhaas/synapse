"""Playback, layers, camera, keyboard and narrow viewport on generated data only."""

import sys

from browser_support import assert_width, browser_session, navigate, screenshot, server
from playwright.sync_api import expect


def main() -> None:
    with server() as local, browser_session(local) as ctx:
        page = ctx.new_page()
        local.pair(page)
        navigate(page, "Maps")
        slider = page.get_by_role("slider", name="Calibration timeline")
        expect(slider).to_have_value("120")
        expect(page.locator(".dwell-summary")).to_contain_text("23.9 player-seconds")
        expect(page.locator(".track-marker")).to_have_count(2)
        for w, h in [(1366, 768), (1024, 768), (390, 844), (320, 568)]:
            page.set_viewport_size({"width": w, "height": h})
            assert_width(page)
            assert page.locator(".atlas-chart").evaluate("e=>e.scrollWidth<=e.clientWidth+1")
            if "--preview" in sys.argv and w in (1366, 390):
                screenshot(page, f"maps-{w}")
        page.set_viewport_size({"width": 1366, "height": 768})

        def button(name: str):
            return page.get_by_role("button", name=name, exact=True)

        slider.focus()
        page.keyboard.press("Home")
        expect(page.locator(".dwell-bin")).to_have_count(0)
        page.keyboard.press("ArrowRight")
        expect(slider).to_have_value("1")
        button("Next sample").click()
        expect(slider).to_have_value("2")
        button("Previous sample").click()
        expect(slider).to_have_value("1")
        button("Last sample").click()
        page.get_by_label("Height band").select_option("unknown")
        expect(page.locator(".dwell-summary")).to_contain_text("0.9 player-seconds")
        page.get_by_label("Track filter").select_option("A")
        expect(page.locator(".dwell-summary")).to_contain_text("No valid intervals")
        page.get_by_label("Height band").select_option("all")
        expect(page.locator(".dwell-summary")).to_contain_text("12.0 player-seconds")
        page.get_by_label("Paths", exact=True).uncheck()
        expect(page.locator(".route-line")).to_have_count(0)
        page.get_by_label("Dwell", exact=True).uncheck()
        expect(page.locator(".dwell-bin")).to_have_count(0)
        marker = page.locator(".track-marker")
        before = marker.get_attribute("transform")
        button("Zoom in").click()
        zoomed = marker.get_attribute("transform")
        assert zoomed != before
        button("Pan with arrow keys").press("ArrowRight")
        assert marker.get_attribute("transform") != zoomed
        button("Reset view").click()
        expect(marker).to_have_attribute("transform", before)
        page.get_by_label("Playback speed").select_option("2")
        button("Play tracks").click()
        expect(slider).not_to_have_value("120")
        expect(slider).not_to_have_value("0")
        button("Pause playback").click()
        paused = slider.input_value()
        page.wait_for_timeout(180)
        expect(slider).to_have_value(paused)
        print("Grid, filters, layers, camera, keyboard, playback and four widths passed.")


if __name__ == "__main__":
    main()
