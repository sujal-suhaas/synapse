"""Verify the real, private comparison and fail-closed UI in a disposable console."""

from browser_support import assert_width, browser_session, navigate, screenshot, server
from playwright.sync_api import expect


def main():
    with server() as local, browser_session(local) as ctx:
        page = ctx.new_page()
        local.pair(page)
        endpoint = local.origin + "/api/v1/transfer"
        page.route(endpoint, lambda route: route.fulfill(status=409, json={}), times=1)
        recorded = endpoint + "/independent"
        page.route(recorded, lambda route: route.fulfill(status=409, json={}), times=1)
        page.route(
            recorded,
            lambda route: route.fulfill(status=503, json={"code": "verifying_demos"}),
            times=1,
        )
        navigate(page, "Transfer")
        expect(page.get_by_text("Verifying private evidence…").first).to_be_visible()
        page.get_by_role("button", name="Retry").click()
        choices = page.locator(".match-pick")
        expect(choices).to_have_count(6, timeout=15000)
        expect(page.locator(".layout-result")).to_have_count(2)
        table = page.get_by_role("table", name="Mean position error")
        initial = table.inner_text()
        for i in range(1, 6):
            choices.nth(i).click()
            assert table.inner_text() != initial
            assert (
                choices.nth(i).locator("span").first.inner_text().splitlines()[0]
                in page.locator(".rate-layout h2").last.inner_text()
            )
        original = choices.last.inner_text()
        page.get_by_role("button", name="4 Hz").click()
        assert choices.last.inner_text() != original
        choices.first.click()
        assert table.inner_text() == initial
        for width in (1366, 1024, 768, 390, 320):
            page.set_viewport_size({"width": width, "height": 900})
            assert_width(page)
            if width in (1366, 390):
                screenshot(page, f"independent-{width}")
        page.get_by_role("button", name="Sampling rate").click()
        page.get_by_role("button", name="Retry").click()
        expect(page.locator(".rate-series")).to_have_count(3)
        timing = local.origin + "/api/v1/inference"
        page.route(timing, lambda route: route.fulfill(status=409, json={}), times=1)
        page.get_by_role("button", name="CPU inference").click()
        page.get_by_role("button", name="Retry").click()
        bars = page.locator(".cpu-row")
        expect(bars).to_have_count(4)
        initial = bars.first.inner_text()
        page.get_by_label("Batch size").select_option("256")
        page.get_by_label("Latency statistic").select_option("p95")
        assert bars.first.inner_text() != initial
        for width in (1366, 1024, 768, 390, 320):
            page.set_viewport_size({"width": width, "height": 900})
            assert_width(page)
            if width in (1366, 390):
                screenshot(page, f"inference-{width}")
        page.get_by_role("button", name="Sampling rate").click()
        page.route(
            timing,
            lambda route: route.fulfill(status=200, body="null", content_type="application/json"),
            times=1,
        )
        page.get_by_role("button", name="CPU inference").click()
        expect(page.get_by_text("No CPU timings yet")).to_be_visible()
        page.get_by_role("button", name="Sampling rate").click()
        before = page.locator(".rate-layout table").inner_text()
        page.get_by_role("button", name="2v2 only").click()
        assert page.locator(".rate-layout table").inner_text() != before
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
        page.route(
            recorded,
            lambda route: route.fulfill(status=200, body="null", content_type="application/json"),
        )
        page.reload()
        expect(page.get_by_text("No independent matches available.")).to_be_visible()
        page.get_by_role("button", name="Sampling rate").click()
        expect(page.get_by_text("No comparison yet")).to_be_visible()
        expect(page.locator(".rate-series")).to_have_count(0)
        print("Transfer selection, empty state, retry and five widths passed.")


if __name__ == "__main__":
    main()
