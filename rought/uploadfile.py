import time
from playwright.sync_api import sync_playwright

def test_uploadfile():
    """Minimal exception handling - essential cleanup only."""

    file_paths = [
        r"C:\Users\6124529\Downloads\SinglePageDocs\Lecture1_py.pdf",
        r"C:\Users\6124529\OneDrive - Thomson Reuters Incorporated\Documents\claude.png"
    ]

    browser = None

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                channel="msedge",
                headless=False,
                args=["--start-maximized"]
            )
            page = browser.new_page(no_viewport=True)

            page.goto("https://www.w3schools.com/jsref/tryit.asp?filename=tryjsref_fileupload_multiple")
            frm = page.frame_locator("#iframeResult")

            frm.locator("#myFile").set_input_files(file_paths)
            time.sleep(4)

    except Exception as e:
        print(f"Test failed: {e}")
        raise
    finally:
        if browser:
            browser.close()