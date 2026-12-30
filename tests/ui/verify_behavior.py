"""Check generated results in an isolated console."""

import sys
from pathlib import Path

from browser_support import assert_width, browser_session, server
from playwright.sync_api import expect

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tests.behavior_sample import example


def main():
    with server() as local, browser_session(local) as ctx:
        p = ctx.new_page()
        local.pair(p, "/experiments")

        def click(name):
            p.get_by_role("button", name=name, exact=True).click()

        click("Speed study")
        missing = p.get_by_text("No verified speed comparison", exact=False)
        expect(missing).to_be_visible()
        endpoint = local.origin + "/api/v1/pilot/behavior"
        data = example()
        folds = [{**f, **d} for f, d in zip(data["folds"], data["decision"]["deltas"], strict=True)]
        p.route(
            endpoint,
            lambda route: route.fulfill(
                json=dict(folds=folds, retain=False, bounded=True, version="abcd01234567")
            ),
        )
        click("Refresh study")
        expect(p.locator(".speed-review")).to_contain_text("Retire the specialist")
        expect(p.locator(".speed-line")).to_have_count(5)
        p.get_by_role("combobox", name="Measure", exact=True).select_option("slow")
        expect(p.locator(".speed-review")).to_contain_text("30 scored")
        p.get_by_role("combobox", name="Seed", exact=True).select_option("73")
        p.get_by_role("combobox", name="Held-out group", exact=True).select_option("1")
        p.get_by_text("CPU cost and speed bias", exact=False).press("Enter")
        expect(p.locator(".speed-review")).to_contain_text("2,573 parameters")
        p.get_by_role("combobox", name="Measure", exact=True).select_option("distance")
        expect(p.locator(".speed-line")).to_have_count(4)
        expect(p.locator(".speed-line").first).to_contain_text("9.000")
        for width in (320, 390, 768, 1024, 1366):
            p.set_viewport_size({"width": width, "height": 760})
            assert_width(p)
            assert p.locator(".speed-review").evaluate("e=>e.scrollWidth<=e.clientWidth+1")
        click("Run history")
        p.unroute(endpoint)
        click("Speed study")
        expect(missing).to_be_visible()
        expect(p.locator(".speed-line")).to_have_count(0)
        print("Private study routing, filters, keyboard, widths and unavailable state verified")


if __name__ == "__main__":
    main()
