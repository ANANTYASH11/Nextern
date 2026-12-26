from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 900})
    page = context.new_page()
    page.goto("http://127.0.0.1:8000/", wait_until="networkidle")
    
    # Click search button in navbar
    page.locator("#btn-nav-search").click()
    page.wait_for_timeout(350)
    page.screenshot(path="screenshots/drawer_verification/command_palette_open_1440px.png")
    
    context.close()
    browser.close()
print("Command palette screenshot captured.")
