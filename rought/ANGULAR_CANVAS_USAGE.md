# Angular Canvas Drawing - Quick Reference

## Your Canvas Structure
```html
<div class="canvas-scroll-container">
    <canvas class="image-canvas redaction-cursor"
            width="2550" height="3300"
            style="cursor: crosshair; transform: scale(1) translate(0px, 0px);">
    </canvas>
</div>
```

## 🎯 Methods Available in BasePage

### 1. **Simple Redaction Box** (Recommended for your use case)
```python
from BasePage import BasePage

base_page = BasePage(page)
base_page.draw_redaction_box(
    x_offset=100,    # Position from left
    y_offset=200,    # Position from top
    width=250,       # Box width
    height=50        # Box height
)
```

### 2. **With Custom Canvas Selector**
```python
base_page.draw_redaction_box(
    x_offset=100,
    y_offset=200,
    width=250,
    height=50,
    canvas_selector='.canvas-scroll-container canvas'
)
```

### 3. **With Tool Selection** (if you have a rectangle tool button)
```python
base_page.draw_rectangle_with_tool(
    canvas_selector='canvas.image-canvas',
    tool_selector='button[aria-label="Rectangle"]',  # Your tool button selector
    start_x_offset=100,
    start_y_offset=200,
    width=250,
    height=50
)
```

### 4. **Direct Canvas Drawing** (most flexible)
```python
base_page.draw_rectangle_on_canvas(
    canvas_selector='canvas.image-canvas',
    start_x_offset=100,
    start_y_offset=200,
    width=250,
    height=50,
    steps=15  # Smoother movement
)
```

## 📝 Complete Test Example

```python
from playwright.sync_api import sync_playwright
from BasePage import BasePage
import time

def test_draw_redactions():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        # Navigate to your Angular app
        page.goto("YOUR_APP_URL")

        # Wait for canvas to load
        page.wait_for_selector('canvas.image-canvas', timeout=10000)

        base_page = BasePage(page)

        # Draw multiple redaction boxes
        base_page.draw_redaction_box(100, 100, 200, 50)   # Name
        time.sleep(0.3)

        base_page.draw_redaction_box(100, 200, 300, 50)   # Address
        time.sleep(0.3)

        base_page.draw_redaction_box(100, 300, 150, 50)   # SSN

        time.sleep(2)
        browser.close()
```

## 🎨 CSS Selectors You Can Use

| Selector | Description |
|----------|-------------|
| `'canvas.image-canvas'` | By class name (recommended) |
| `'canvas.redaction-cursor'` | By cursor class |
| `'.canvas-scroll-container canvas'` | By parent container |
| `'canvas.image-canvas.redaction-cursor'` | Multiple classes (most specific) |

## 💡 Tips

1. **Default selector**: `draw_redaction_box()` uses `'canvas.image-canvas'` by default
2. **Smooth drawing**: Increase `steps` parameter (e.g., `steps=20`) for smoother lines
3. **Multiple boxes**: Add small delays (`time.sleep(0.3)`) between drawings
4. **Canvas transforms**: The methods automatically handle CSS transforms (scale, translate)
5. **Scrollable containers**: Works even if canvas is inside `.canvas-scroll-container`

## 🚀 Quick Start

```python
# Simplest approach - just 2 lines!
base_page = BasePage(page)
base_page.draw_redaction_box(100, 200, 250, 50)
```

That's it! The method handles everything else automatically.