import time
from playwright.sync_api import sync_playwright


def get_canvas_info(page, canvas_selector):
    """Get all canvas metrics needed for coordinate conversion."""
    return page.evaluate(f"""
        () => {{
            const canvas = document.querySelector('{canvas_selector}');
            const rect = canvas.getBoundingClientRect();
            const style = window.getComputedStyle(canvas);
            const transform = style.transform;
            let scale = 1;
            if (transform && transform !== 'none') {{
                const match = transform.match(/matrix\\(([^,]+)/);
                if (match) scale = parseFloat(match[1]);
            }}
            return {{
                rectX: rect.x,
                rectY: rect.y,
                rectWidth: rect.width,
                rectHeight: rect.height,
                nativeWidth: canvas.width,
                nativeHeight: canvas.height,
                scale: scale
            }};
        }}
    """)


def app_coords_to_screen(app_x, app_y, info):
    """
    Convert app internal coordinates to screen coordinates.

    App formula (forward):  app_x = offsetX * (nativeWidth / rectWidth) * scale
    Reversed:               screenX = (app_x * rectWidth / nativeWidth) + rectX
    """
    screen_x = (app_x * info["rectWidth"] / info["nativeWidth"]) + info["rectX"]
    screen_y = (app_y * info["rectHeight"] / info["nativeHeight"]) + info["rectY"]
    return screen_x, screen_y


def drag_redaction_box(page, canvas_selector, start_x, start_y, end_x, end_y, steps=10):
    """
    Draw a redaction box using the APP's internal coordinate system.
    """
    info = get_canvas_info(page, canvas_selector)

    print(f"Canvas info: rect=({info['rectX']:.1f}, {info['rectY']:.1f}), "
          f"size={info['rectWidth']:.1f}x{info['rectHeight']:.1f}, "
          f"native={info['nativeWidth']}x{info['nativeHeight']}, "
          f"scale={info['scale']:.2f}")

    screen_sx, screen_sy = app_coords_to_screen(start_x, start_y, info)
    screen_ex, screen_ey = app_coords_to_screen(end_x, end_y, info)

    print(f"App coords: ({start_x}, {start_y}) -> ({end_x}, {end_y})")
    print(f"Screen coords: ({screen_sx:.1f}, {screen_sy:.1f}) -> ({screen_ex:.1f}, {screen_ey:.1f})")

    page.mouse.move(screen_sx, screen_sy, steps=5)
    time.sleep(1)
    page.mouse.down()
    time.sleep(1)
    page.mouse.move(screen_ex, screen_ey, steps=steps)
    time.sleep(1)
    page.mouse.up()
    time.sleep(1)

    print("Redaction box drawn successfully")


def RedactorCheck():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=False, args=["--start-maximized"])
        context = browser.new_context(no_viewport=True)
        page = context.new_page()

        page.on("console", lambda msg: print(f"  >> {msg.text}"))

        page.goto("https://qat-anonymizationwebtool.sureprep.com/")
        page.wait_for_selector('#username').fill("6124529")
        page.wait_for_selector('#password').fill("Streetfighter@V4")
        page.wait_for_selector('#signOnButton').click()
        time.sleep(10)
        page.wait_for_selector('div.filter-input-wrapper input[placeholder="Request ID..."]').fill(
            "40E9E8CD-F32B-443C-9F70-0E52492882BB"
        )
        page.wait_for_selector("button:has-text(' Redaction Pending ')").click()
        time.sleep(8)
        page.wait_for_selector('[title="Enter Fullscreen"]').click()
        time.sleep(1)

        for i in range(4):
            page.wait_for_selector('button.zoom-btn[title="Zoom Out"]').click()
            time.sleep(1)

        time.sleep(2)

        canvas = '.redacted-section .canvas-scroll-container canvas.image-canvas'

        drag_redaction_box(page, canvas, 220, 240, 750, 450)
        time.sleep(1)

        # 2. Payer's TIN (73-0222372)
        drag_redaction_box(page, canvas, 220, 630, 490, 690)
        time.sleep(1)

        # 3. Recipient's TIN (111-11-1111) — keep gap from Payer's
        drag_redaction_box(page, canvas, 740, 630, 1030, 690)
        time.sleep(1)

        # 4. Recipient's name (JACK ANDERSON)
        drag_redaction_box(page, canvas, 220, 800, 680, 870)
        time.sleep(1)

        # 5. Street address (1234 MAIN STREET,)
        drag_redaction_box(page, canvas, 220, 960, 680, 1030)
        time.sleep(1)

        # 6. City/State/ZIP (NEWPORT BEACH, CA 92660)
        drag_redaction_box(page, canvas, 220, 1110, 750, 1170)
        time.sleep(1)
        page.pause()
        browser.close()


RedactorCheck()