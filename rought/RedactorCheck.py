import time
from playwright.sync_api import sync_playwright


def RedactorCheck():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=False, args=["--start-maximized"])
        context = browser.new_context(no_viewport=True)
        page = context.new_page()

        # Listen for console messages BEFORE navigating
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

        for i in range(4):
            page.wait_for_selector('button.zoom-btn[title="Zoom Out"]').click()

        time.sleep(2)  # Wait for zoom animation to settle

        # ============================================================
        # STEP 1: Log canvas/container info
        # ============================================================
        page.evaluate("""
            () => {
                const container = document.querySelector(
                    '.redacted-section .canvas-scroll-container'
                );
                const canvas = container.querySelector('canvas.image-canvas');
                const rect = container.getBoundingClientRect();
                const canvasRect = canvas.getBoundingClientRect();

                console.log('CONTAINER rect:', JSON.stringify({
                    x: rect.x, y: rect.y,
                    width: rect.width, height: rect.height
                }));
                console.log('CANVAS rect:', JSON.stringify({
                    x: canvasRect.x, y: canvasRect.y,
                    width: canvasRect.width, height: canvasRect.height
                }));
                console.log('CANVAS native size:', JSON.stringify({
                    width: canvas.width, height: canvas.height
                }));
            }
        """)

        # ============================================================
        # STEP 2: EXACT_MAP interceptor — captures the precise mapping
        # between screen coordinates and app's internal coordinates
        # ============================================================
        page.evaluate("""
            () => {
                const canvas = document.querySelector(
                    '.redacted-section .canvas-scroll-container canvas.image-canvas'
                );
                canvas.addEventListener('mousedown', (e) => {
                    console.log('EXACT_MAP: screenX=' + e.clientX +
                                ' screenY=' + e.clientY +
                                ' offsetX=' + e.offsetX +
                                ' offsetY=' + e.offsetY +
                                ' canvasW=' + canvas.width +
                                ' canvasH=' + canvas.height +
                                ' rectX=' + canvas.getBoundingClientRect().x +
                                ' rectY=' + canvas.getBoundingClientRect().y +
                                ' rectW=' + canvas.getBoundingClientRect().width +
                                ' rectH=' + canvas.getBoundingClientRect().height);
                }, true);  // capture phase — fires before the app's handler
            }
        """)

        # ============================================================
        # STEP 3: Coordinate finder (click to see coords in terminal)
        # ============================================================
        page.evaluate("""
            () => {
                const container = document.querySelector(
                    '.redacted-section .canvas-scroll-container'
                );
                const canvas = container.querySelector('canvas.image-canvas');

                container.addEventListener('click', (e) => {
                    const rect = container.getBoundingClientRect();
                    const transform = window.getComputedStyle(canvas).transform;
                    let scale = 1;
                    if (transform && transform !== 'none') {
                        const match = transform.match(/matrix\\(([^,]+)/);
                        if (match) scale = parseFloat(match[1]);
                    }

                    const visualX = e.clientX - rect.left + container.scrollLeft;
                    const visualY = e.clientY - rect.top + container.scrollTop;

                    const canvasX = Math.round(visualX / scale);
                    const canvasY = Math.round(visualY / scale);

                    console.log(
                        `COORDS → Canvas(${canvasX}, ${canvasY}) | ` +
                        `Visual(${visualX.toFixed(0)}, ${visualY.toFixed(0)}) | ` +
                        `Scale: ${scale}`
                    );
                });
                console.log('Coordinate finder active — click corners of PII fields');
            }
        """)

        # ============================================================
        # PAUSE: Click on PII field corners and note the output
        # We need EXACT_MAP + "Starting redaction drawing at" for 3-4 clicks
        # ============================================================
        print("\n" + "=" * 60)
        print("INSTRUCTIONS:")
        print("1. Click on 3-4 corners of PII fields")
        print("2. For each click, note these THREE values from the terminal:")
        print("   - EXACT_MAP line (screen/offset coords)")
        print("   - 'Starting redaction drawing at' (app's internal coords)")
        print("   - COORDS line (our canvas coords)")
        print("3. Close the Playwright Inspector when done")
        print("=" * 60 + "\n")

        page.pause()

        browser.close()


RedactorCheck()