"""
Example showing how to draw rectangles on Angular canvas with redaction-cursor.
Canvas structure: <div class="canvas-scroll-container"><canvas class="image-canvas redaction-cursor"></div>
"""
import time
from playwright.sync_api import sync_playwright
from BasePage import BasePage


def test_angular_canvas_with_tool():
    """Example: Draw on Angular canvas WITH tool selection"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(no_viewport=True)
        page = context.new_page()

        # Replace with your Angular app URL
        page.goto("https://qat-anonymizationwebtool.sureprep.com/dashboard")

        # Wait for canvas to be ready
        page.wait_for_selector('canvas.image-canvas', timeout=10000)

        base_page = BasePage(page)

        # If you have a rectangle tool button, use this approach
        base_page.draw_rectangle_with_tool(
            canvas_selector='canvas.image-canvas',
            tool_selector='button[aria-label="Rectangle"]',  # Update to match your tool button
            start_x_offset=100,
            start_y_offset=100,
            width=300,
            height=200,
            steps=10
        )

        time.sleep(3)
        browser.close()


def test_angular_canvas_without_tool():
    """Example: Draw on Angular canvas WITHOUT tool selection (if already in drawing mode)"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(no_viewport=True)
        page = context.new_page()

        # Replace with your Angular app URL
        page.goto("YOUR_ANGULAR_APP_URL")

        # Wait for canvas to be ready
        page.wait_for_selector('canvas.image-canvas', timeout=10000)

        base_page = BasePage(page)

        # If canvas is already in drawing mode (redaction-cursor is active), draw directly
        base_page.draw_rectangle_on_canvas(
            canvas_selector='canvas.image-canvas',
            start_x_offset=50,
            start_y_offset=50,
            width=200,
            height=150,
            steps=10
        )

        time.sleep(3)
        browser.close()


def test_angular_canvas_multiple_rectangles():
    """Example: Draw multiple redaction rectangles on the same canvas"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(no_viewport=True)
        page = context.new_page()

        # Replace with your Angular app URL
        page.goto("YOUR_ANGULAR_APP_URL")

        # Wait for canvas to be ready
        page.wait_for_selector('canvas.image-canvas', timeout=10000)

        base_page = BasePage(page)

        # Draw multiple redaction boxes
        redaction_areas = [
            {'x': 100, 'y': 100, 'width': 200, 'height': 50},   # Redact name
            {'x': 100, 'y': 200, 'width': 300, 'height': 50},   # Redact address
            {'x': 100, 'y': 300, 'width': 150, 'height': 50},   # Redact SSN
        ]

        for area in redaction_areas:
            base_page.draw_rectangle_on_canvas(
                canvas_selector='canvas.image-canvas',
                start_x_offset=area['x'],
                start_y_offset=area['y'],
                width=area['width'],
                height=area['height'],
                steps=15
            )
            time.sleep(0.3)  # Small delay between redactions

        time.sleep(3)
        browser.close()


def test_angular_canvas_with_scroll_container():
    """Example: Handle canvas inside scrollable container"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(no_viewport=True)
        page = context.new_page()

        # Replace with your Angular app URL
        page.goto("YOUR_ANGULAR_APP_URL")

        # Wait for canvas to be ready
        page.wait_for_selector('.canvas-scroll-container canvas', timeout=10000)

        base_page = BasePage(page)

        # The method automatically handles the canvas position
        # even if it's inside a scrollable container
        base_page.draw_rectangle_on_canvas(
            canvas_selector='.canvas-scroll-container canvas',
            start_x_offset=150,
            start_y_offset=150,
            width=250,
            height=180,
            steps=12
        )

        time.sleep(3)
        browser.close()


if __name__ == "__main__":
    print("Choose example to run:")
    print("1. With tool selection")
    print("2. Without tool selection (direct drawing)")
    print("3. Multiple rectangles (redaction)")
    print("4. With scroll container")

    # Uncomment the example you want to run:
    # test_angular_canvas_with_tool()
    # test_angular_canvas_without_tool()
    # test_angular_canvas_multiple_rectangles()
    # test_angular_canvas_with_scroll_container()