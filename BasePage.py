from playwright.sync_api import Page


class BasePage:
    """Base class providing reusable page interaction methods for Playwright tests."""

    def __init__(self, page: Page):
        self.page = page

    def drag_mouse(self, start_x: int, start_y: int, end_x: int, end_y: int, steps: int = 10):
        """
        Drag the mouse from start coordinates to end coordinates.

        Args:
            start_x: Starting X coordinate
            start_y: Starting Y coordinate
            end_x: Ending X coordinate
            end_y: Ending Y coordinate
            steps: Number of steps to smooth the movement (default: 10)

        Example:
            base_page = BasePage(page)
            base_page.drag_mouse(300, 300, 500, 450)
        """
        self.page.mouse.move(start_x, start_y)
        self.page.mouse.down()
        self.page.mouse.move(end_x, end_y, steps=steps)
        self.page.mouse.up()

    def draw_rectangle_on_canvas(self, canvas_selector: str, start_x_offset: int, start_y_offset: int,
                                  width: int, height: int, steps: int = 10, canvas_index: int = 1):
        """
        Draw a rectangle on a canvas element by dragging from start point to end point.

        Args:
            canvas_selector: CSS selector for the canvas element (e.g., 'canvas', '#myCanvas', '.drawing-canvas')
            start_x_offset: X offset from canvas top-left corner to start drawing
            start_y_offset: Y offset from canvas top-left corner to start drawing
            width: Width of the rectangle
            height: Height of the rectangle
            steps: Number of steps to smooth the movement (default: 10)
            canvas_index: Index of canvas if multiple matches (0-based, default: 1 for 2nd canvas)

        Example:
            base_page = BasePage(page)
            # Draw on 2nd canvas (default)
            base_page.draw_rectangle_on_canvas('canvas', 50, 50, 200, 150)
            # For 1st canvas match
            base_page.draw_rectangle_on_canvas('canvas', 50, 50, 200, 150, canvas_index=0)
        """
        canvas = self.page.locator(canvas_selector).nth(canvas_index)
        canvas_box = canvas.bounding_box()

        if canvas_box is None:
            raise ValueError(f"Canvas element '{canvas_selector}' at index {canvas_index} not found or not visible")

        # Calculate absolute coordinates
        start_x = int(canvas_box['x']) + start_x_offset
        start_y = int(canvas_box['y']) + start_y_offset
        end_x = start_x + width
        end_y = start_y + height

        # Perform the drag operation
        self.drag_mouse(start_x, start_y, end_x, end_y, steps)

    def click_drawing_tool(self, tool_selector: str):
        """
        Click on a drawing tool button before drawing.

        Args:
            tool_selector: CSS selector for the tool button (e.g., '[aria-label="Rectangle"]', '#rect-tool')

        Example:
            base_page = BasePage(page)
            base_page.click_drawing_tool('[aria-label="Rectangle"]')
        """
        self.page.click(tool_selector)

    def draw_rectangle_with_tool(self, canvas_selector: str, tool_selector: str,
                                  start_x_offset: int, start_y_offset: int,
                                  width: int, height: int, steps: int = 10, canvas_index: int = 1):
        """
        Select rectangle tool and draw a rectangle on canvas in one method.

        Args:
            canvas_selector: CSS selector for the canvas element
            tool_selector: CSS selector for the rectangle tool button
            start_x_offset: X offset from canvas top-left corner
            start_y_offset: Y offset from canvas top-left corner
            width: Width of the rectangle
            height: Height of the rectangle
            steps: Number of steps to smooth the movement (default: 10)
            canvas_index: Index of canvas if multiple matches (0-based, default: 1 for 2nd canvas)

        Example:
            base_page = BasePage(page)
            # Draw on 2nd canvas (default)
            base_page.draw_rectangle_with_tool(
                canvas_selector='canvas',
                tool_selector='[aria-label="Rectangle"]',
                start_x_offset=100,
                start_y_offset=100,
                width=300,
                height=200
            )
            # For 1st canvas
            base_page.draw_rectangle_with_tool(
                canvas_selector='canvas',
                tool_selector='[aria-label="Rectangle"]',
                start_x_offset=100,
                start_y_offset=100,
                width=300,
                height=200,
                canvas_index=0
            )
        """
        self.click_drawing_tool(tool_selector)
        self.draw_rectangle_on_canvas(canvas_selector, start_x_offset, start_y_offset, width, height, steps, canvas_index)

    def draw_box(self, x_offset: int, y_offset: int, width: int, height: int,
                 canvas_selector: str = 'canvas.image-canvas', steps: int = 10, canvas_index: int = 1):
        """
        Simple wrapper for drawing boxes on canvas.
        Designed for canvas with class "image-canvas" - useful for redaction, annotation, etc.

        Args:
            x_offset: X offset from canvas top-left corner
            y_offset: Y offset from canvas top-left corner
            width: Width of the box
            height: Height of the box
            canvas_selector: CSS selector for canvas (default: 'canvas.image-canvas')
            steps: Number of steps to smooth the movement (default: 10)
            canvas_index: Index of canvas if multiple matches (0-based, default: 1 for 2nd canvas)

        Example:
            base_page = BasePage(page)
            # Draw on 2nd canvas (default)
            base_page.draw_box(100, 100, 200, 50)

            # Draw on 1st canvas
            base_page.draw_box(100, 100, 200, 50, canvas_index=0)

            # With custom canvas selector
            base_page.draw_box(
                x_offset=150, y_offset=200, width=250, height=60,
                canvas_selector='.canvas-scroll-container canvas'
            )
        """
        self.draw_rectangle_on_canvas(canvas_selector, x_offset, y_offset, width, height, steps, canvas_index)