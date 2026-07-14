"""
Examples demonstrating how to use BasePage methods for canvas drawing operations.
"""
import time
from playwright.sync_api import sync_playwright
from BasePage import BasePage


def example_1_simple_drag():
    """Example 1: Simple drag operation with absolute coordinates"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(no_viewport=True)
        page = context.new_page()
        page.goto("https://excalidraw.com/")
        page.wait_for_selector('canvas', timeout=5000)

        base_page = BasePage(page)

        # Draw using absolute screen coordinates
        base_page.drag_mouse(300, 300, 500, 450, steps=10)

        time.sleep(2)
        browser.close()


def example_2_canvas_relative_drawing():
    """Example 2: Draw on canvas using canvas-relative coordinates"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(no_viewport=True)
        page = context.new_page()
        page.goto("https://excalidraw.com/")
        page.wait_for_selector('canvas', timeout=5000)

        base_page = BasePage(page)

        # Draw rectangle on canvas - coordinates relative to canvas top-left
        # This is useful when canvas position may vary
        base_page.draw_rectangle_on_canvas(
            canvas_selector='canvas',
            start_x_offset=50,    # 50px from left edge of canvas
            start_y_offset=50,    # 50px from top edge of canvas
            width=200,            # 200px wide
            height=150,           # 150px tall
            steps=10
        )

        time.sleep(2)
        browser.close()


def example_3_with_tool_selection():
    """Example 3: Select rectangle tool, then draw (for apps with toolbars)"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(no_viewport=True)
        page = context.new_page()
        page.goto("https://excalidraw.com/")
        page.wait_for_selector('canvas', timeout=5000)

        base_page = BasePage(page)

        # For apps with tool selectors, use draw_rectangle_with_tool
        # Note: You'll need to find the correct selector for your app's rectangle tool
        try:
            base_page.draw_rectangle_with_tool(
                canvas_selector='canvas',
                tool_selector='[aria-label="Rectangle"]',  # Update based on actual tool selector
                start_x_offset=100,
                start_y_offset=100,
                width=300,
                height=200,
                steps=10
            )
        except Exception as e:
            print(f"Tool selector not found, drawing directly: {e}")
            # Fallback to direct drawing
            base_page.draw_rectangle_on_canvas('canvas', 100, 100, 300, 200)

        time.sleep(2)
        browser.close()


def example_4_multiple_rectangles():
    """Example 4: Draw multiple rectangles on the same canvas"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(no_viewport=True)
        page = context.new_page()
        page.goto("https://excalidraw.com/")
        page.wait_for_selector('canvas', timeout=5000)

        base_page = BasePage(page)

        # Draw three rectangles of different sizes
        rectangles = [
            {'x': 50, 'y': 50, 'width': 150, 'height': 100},
            {'x': 250, 'y': 50, 'width': 200, 'height': 150},
            {'x': 150, 'y': 200, 'width': 180, 'height': 120},
        ]

        for rect in rectangles:
            base_page.draw_rectangle_on_canvas(
                canvas_selector='canvas',
                start_x_offset=rect['x'],
                start_y_offset=rect['y'],
                width=rect['width'],
                height=rect['height'],
                steps=15
            )
            time.sleep(0.5)  # Small delay between drawings

        time.sleep(3)
        browser.close()


if __name__ == "__main__":
    print("Running Example 1: Simple drag with absolute coordinates")
    example_1_simple_drag()

    print("\nRunning Example 2: Canvas-relative drawing")
    example_2_canvas_relative_drawing()

    print("\nRunning Example 3: With tool selection")
    example_3_with_tool_selection()

    print("\nRunning Example 4: Multiple rectangles")
    example_4_multiple_rectangles()

    print("\nAll examples completed!")
