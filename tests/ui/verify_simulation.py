"""Exercise local playback, headless equality and trace integrity on original data."""

import argparse
import json
import time

from browser_support import assert_width, browser_session, navigate, screenshot, server
from playwright.sync_api import expect


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--study", action="store_true")
    args = parser.parse_args()
    with server() as local, browser_session(local) as ctx:
        page = ctx.new_page()
        local.pair(page)
        endpoint = local.origin + "/api/v1/simulation/episodes"

        def click(label):
            page.get_by_role("button", name=label, exact=True).click()

        with page.expect_response(endpoint) as response:
            navigate(page, "Simulation")
        limited = response.value.json()
        assert all(f["sentry"] is None for f in limited["frames"])
        slider = page.get_by_role("slider", name="Frame")
        expect(slider).to_have_value("0")
        click("Policy study")
        if args.study:
            click("Refresh")
            expect(page.locator(".policy-arm")).to_have_count(11)
            page.locator(".policy-arm").nth(2).click()
            click("1")
            if args.preview:
                page.evaluate("window.scrollTo(0,0)")
                screenshot(page, "policy-overview")
            expect(page.get_by_text("Mean reward")).to_be_visible()
            page.locator(".policy-gates summary").nth(5).click()
            expect(page.get_by_text("Exposure", exact=False).last).to_be_visible()
            for width in (1366, 1024, 768, 390, 320):
                page.set_viewport_size({"width": width, "height": 860})
                assert_width(page)
                if args.preview and width in (1366, 390):
                    screenshot(page, f"policy-{width}")
            page.set_viewport_size({"width": 1366, "height": 860})
            print("Checked all policy arms, training updates and curriculum at five widths")
        click("Relay playback")
        click("Next step")
        expect(slider).to_have_value("1")
        click("Previous step")
        click("Play")
        expect(slider).not_to_have_value("0")
        click("Pause")
        slider.press("End")
        expect(page.locator(".relay-status h3")).to_have_text("captured")
        click("Reset playback")

        def slow_client(route):
            # Hold a completed response back from the player.
            reply = route.fetch()
            time.sleep(0.35)
            route.fulfill(response=reply)

        page.route(endpoint, slow_client, times=1)
        with page.expect_response(endpoint) as rendered:
            click("Spectator")
        assert rendered.value.json()["trace"] == limited["trace"]
        expect(page.locator(".relay-footer")).to_contain_text("Replay verified")
        slider.evaluate("(e)=>{e.value=58;e.dispatchEvent(new Event('input',{bubbles:true}))}")
        slider.press("ArrowRight")
        expect(slider).to_have_value("59")
        with page.expect_response(endpoint) as verified:
            click("Verify replay")
        assert verified.value.json()["trace"] == limited["trace"]
        expect(slider).to_have_value("59")
        page.get_by_role("checkbox", name="Sight rays").uncheck()
        expect(page.locator(".relay-map polygon")).to_have_count(0)
        page.get_by_role("checkbox", name="Sight rays").check()
        page.get_by_role("combobox", name="Playback speed").select_option("0.25")
        for width in (1366, 1024, 768, 390, 320):
            page.set_viewport_size({"width": width, "height": 860})
            assert_width(page)
            assert page.locator(".relay-panel").evaluate("e=>e.scrollWidth<=e.clientWidth+1")
            if args.preview and width in (1366, 390):
                screenshot(page, f"relay-{width}")
        page.set_viewport_size({"width": 1366, "height": 860})
        with page.expect_download() as dl:
            click("Save trace")
        record = json.loads(dl.value.path().read_bytes())
        assert record == limited["trace"]
        with page.expect_response(endpoint) as checked:
            click("Headless")
        summary = checked.value.json()
        assert summary["trace"] == record and not summary["frames"]
        expect(page.locator(".relay-headless")).to_contain_text("captured")
        with page.expect_response(endpoint):
            click("Runner view")
        expect(slider).to_have_value("0")

        def upload():
            page.locator(".relay input[type=file]").set_input_files(
                dict(
                    name="relay.json",
                    mimeType="application/json",
                    buffer=json.dumps(record).encode(),
                )
            )

        record["hashes"][4] = "0" * 64
        upload()
        expect(page.locator(".relay [role=alert]")).to_contain_text("frame 4")
        record["hashes"][4] = limited["trace"]["hashes"][4]
        with page.expect_response(endpoint):
            upload()
        expect(page.locator(".relay [role=alert]")).to_have_count(0)
        page.get_by_role("combobox", name="Course").select_option("foundry")
        page.get_by_role("spinbutton", name="Step limit").fill("10")
        page.get_by_role("checkbox", name="Mirror").check()
        with page.expect_response(endpoint) as capped:
            click("Run episode")
        assert capped.value.json()["outcome"] == "truncated"
        slider.press("End")
        expect(page.locator(".relay-status h3")).to_have_text("truncated")
        page.route(
            endpoint,
            lambda route: route.fulfill(
                status=404, json={"code": "unsupported_operation", "detail": "Old server"}
            ),
            times=1,
        )
        click("Run episode")
        expect(page.locator(".relay [role=alert]")).to_contain_text(
            "This server lacks the simulation lab"
        )
        print(
            "Playback, masking, trace round-trip, headless equality, mismatch, mobile widths and reset passed"
        )


if __name__ == "__main__":
    main()
