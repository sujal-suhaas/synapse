"""Verify the real, private comparison and fail-closed UI in a disposable console."""

from browser_support import assert_width, browser_session, navigate, screenshot, server
from playwright.sync_api import expect


def main():
    with server() as local, browser_session(local) as ctx:
        page = ctx.new_page()
        local.pair(page)
        endpoint = local.origin + "/api/v1/transfer"
        page.route(endpoint, lambda route: route.fulfill(status=409, json={}), times=1)
        navigate(page, "Transfer")
        page.get_by_role("button", name="Retry").click()
        expect(page.locator(".rate-series")).to_have_count(3)
        before = page.locator(".rate-layout table").inner_text()
        page.get_by_role("button", name="2v2 only").click()
        assert page.locator(".rate-layout table").inner_text() != before
        expect(page.get_by_text("Independent evaluation is blocked")).to_be_visible()
        page.get_by_text("Method, coverage and resource use").click()
        expect(page.get_by_text("The original 8 Hz run", exact=False)).to_be_visible()
        for width in (1366, 1024, 768, 390, 320):
            page.set_viewport_size({"width": width, "height": 900})
            assert_width(page)
            if width in (1366, 390):
                screenshot(page, f"transfer-{width}")
        page.get_by_role("button", name="All situations").click()
        assert page.locator(".rate-layout table").inner_text() == before
        page.route(
            endpoint,
            lambda route: route.fulfill(status=200, body="null", content_type="application/json"),
        )
        page.reload()
        expect(page.get_by_text("No comparison yet")).to_be_visible()
        expect(page.locator(".rate-series")).to_have_count(0)
        print("Transfer selection, empty state, retry and five widths passed.")


if __name__ == "__main__":
    main()
