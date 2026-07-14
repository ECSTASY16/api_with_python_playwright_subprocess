import time

from playwright.sync_api import sync_playwright, Page, ViewportSize
from BasePage import BasePage


def test_drawbox():
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=False,args=["--start-fullscreen"])
        context=browser.new_page(no_viewport=True)
        page=context.new_page(ViewportSize=)

        cdp = context.new_cdp_session(page)
        cdp.send("Browser.getWindowForTarget")
        window = cdp.send("Browser.getWindowForTarget")
        cdp.send("Browser.setWindowBounds", {
            "windowId": window["windowId"],
            "bounds": {"windowState": "maximized"}
        })

        page.goto("https://qat-anonymizationwebtool.sureprep.com/dashboard/")

        # Wait for canvas to be ready
        page.wait_for_selector('canvas', timeout=5000)

        base_page = BasePage(page)

        # Method 1: Draw directly on canvas using absolute coordinates (original method)
        base_page.drag_mouse(300, 300, 500, 450, steps=10)

        time.sleep(1)

        # Method 2: Draw rectangle on canvas using canvas-relative coordinates
        # This automatically calculates the canvas position and draws within it
        base_page.draw_rectangle_on_canvas(
            canvas_selector='canvas',
            start_x_offset=100,
            start_y_offset=100,
            width=300,
            height=200,
            steps=10
        )

        time.sleep(1)

        # Method 3: Simple draw_box wrapper (easiest method)
        base_page.draw_box(
            x_offset=50,
            y_offset=350,
            width=200,
            height=150
        )

        time.sleep(2)