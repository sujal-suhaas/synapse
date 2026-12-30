"""Verify pilot rendering with a disposable catalog and a synthetic response."""

from browser_support import assert_width, browser_session, navigate, server
from playwright.sync_api import expect


def main() -> None:
    with server() as local, browser_session(local) as context:
        page = context.new_page()
        local.pair(page)
        navigate(page, "Datasets")
        page.get_by_role("button", name="Pilot", exact=True).click()
        empty = page.get_by_role("heading", name="No pilot available")
        expect(empty).to_be_visible()
        payload = dict(
            version="abcdef012345",
            train=3,
            validation=1,
            test=1,
            observations=40000,
            anchors=35000,
            labels=33000,
            rounds=12,
            segments=150,
            excluded_intervals=2,
        )
        url = local.origin + "/api/v1/pilot"
        page.route(url, lambda route: route.fulfill(json=payload))
        refresh = page.get_by_role("button", name="Refresh", exact=True)
        refresh.click()
        expect(page.get_by_text("33,000 / 35,000")).to_be_visible()
        expect(page.locator(".pilot-split i")).to_have_count(5)
        for w, h in [(1366, 768), (1024, 768), (768, 800), (390, 844), (320, 568)]:
            page.set_viewport_size({"width": w, "height": h})
            assert_width(page)
            assert page.locator(".pilot").evaluate("e=>e.scrollWidth<=e.clientWidth+1")
        page.unroute(url)
        refresh.click()
        expect(empty).to_be_visible()
        expect(page.locator(".pilot")).to_have_count(0)

        # Rebuilt assets can be served by an older process until the launcher restarts.
        def missing(route):
            route.fulfill(status=404, json={"code": "unsupported_operation", "detail": "Old API"})

        page.route(url, missing)
        refresh.click()
        guidance = page.get_by_text("This server lacks pilot review.", exact=False)
        expect(guidance).to_be_visible()
        assert_width(page)
        page.route(url + "/replay", missing)
        navigate(page, "Maps")
        page.get_by_role("button", name="Review training round").click()
        expect(guidance).to_be_visible()
        assert_width(page)
        page.unroute(url + "/replay")
        page.get_by_role("button", name="Retry", exact=True).click()
        expect(page.get_by_text("No training preview is available.", exact=False)).to_be_visible()
        expect(guidance).to_have_count(0)
        print("Pilot layout, coverage, removal, older server guidance and retry passed.")


if __name__ == "__main__":
    main()
