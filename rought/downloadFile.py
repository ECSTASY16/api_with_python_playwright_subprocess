import os
import time

from playwright.sync_api import sync_playwright

def test_uploadfile():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=False,args=["--start-maximized"])
        page = browser.new_page(no_viewport=True)
        page.goto("https://www.selenium.dev/downloads/")

        with page.expect_download() as download_info:
            page.locator("body > div > main > div.row.justify-content-center.px-5.pb-5 > div:nth-child(3) > div > div.card-body.px-0.text-center > p:nth-child(2) > a").click()
