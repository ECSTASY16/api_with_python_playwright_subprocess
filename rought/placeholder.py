import time

from playwright.sync_api import sync_playwright,Page

def test_placeholder():
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=False)
        context=browser.new_context(no_viewport=True)
        page=context.new_page()
        page.goto("file:///C:/Users/6124529/OneDrive%20-%20Thomson%20Reuters%20Incorporated/Desktop/html%20lang=en%20data-critters-containe.html")
        time.sleep(5)
        loc= page.locator('[placeholder="Request ID..."]')
        loc.type("5AD7C3B3-D996-4815-BB2E-44A248F2A7A2")
        loc.inner_text()
        loc.is_visible()



        time.sleep(5)