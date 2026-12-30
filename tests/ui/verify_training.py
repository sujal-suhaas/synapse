"""Exercise the installed CPU worker in a fresh console with generated inputs."""

from browser_support import assert_width, browser_session, navigate, server
from playwright.sync_api import expect


def main() -> None:
    with server() as local, browser_session(local) as context:
        page = context.new_page()
        local.pair(page, "/training")

        def click(name: str) -> None:
            page.get_by_role("button", name=name, exact=True).click()

        def state(name: str) -> None:
            expect(page.locator(".monitor strong")).to_have_text(name, timeout=60000)

        def widths() -> None:
            for w in (320, 390, 1024, 1366):
                page.set_viewport_size({"width": w, "height": 790})
                assert_width(page)
                assert page.locator(".learning").evaluate("e=>e.scrollWidth<=e.clientWidth+1")

        click("Advanced settings")
        page.get_by_label("Sample layer outputs").check()
        click("Review settings")
        widths()
        page.get_by_label("Epoch limit").fill("4")
        click("Review settings")
        click("Start training")
        state("Running")
        click("Pause")
        state("Paused")
        page.reload()
        state("Paused")
        click("Resume")
        state("Running")
        click("Save checkpoint")
        expect(page.locator(".monitor")).to_contain_text("2 saves")
        state("Completed")
        click("Evaluate validation")
        expect(page.locator(".monitor")).to_contain_text("Evaluated", timeout=60000)
        widths()
        navigate(page, "Inspector")
        second = page.locator(".run-row").nth(1)
        second.press("Enter")
        expect(second).to_have_attribute("aria-pressed", "true")
        expect(page.locator(".study")).to_contain_text("65,922 parameters")
        widths()
        navigate(page, "Models")
        click("Verify files")
        expect(page.locator(".registry")).to_contain_text("Verified")
        click("Archive")
        click("Confirm archive")
        click("Restore")
        click("Confirm restore")
        expect(page.locator(".registry strong")).to_have_text("Completed")
        widths()
        navigate(page, "Experiments")
        expect(page.locator(".curve tbody tr")).to_have_count(4)
        widths()
        with page.expect_response("**/observations/**") as response:
            navigate(page, "Predictions")
        assert set(response.value.json()) == {"history", "run", "version", "channels", "index"}
        with page.expect_response("**/predictions") as prediction:
            click("Commit forecasts")
        assert set(prediction.value.json()) == {"tips", "versions", "run", "index", "other", "id"}
        click("Reveal endpoint")
        expect(page.locator(".review-case")).to_contain_text("Actual XY")
        widths()
        case = page.get_by_label("Validation case")
        case.press("ArrowRight")
        expect(page.get_by_text("Actual XY", exact=False)).to_have_count(0)
        case.press("End")
        click("Commit forecasts")
        click("Reveal endpoint")
        expect(page.locator(".review-case")).to_contain_text("No label available")
        navigate(page, "Training")
        click("Duplicate experiment")
        click("Review settings")
        click("Start training")
        state("Running")
        click("Stop")
        click("Confirm stop")
        state("Stopped")
        print("CPU controls, history, layers, versions, blind reveal and responsive widths passed")


if __name__ == "__main__":
    main()
