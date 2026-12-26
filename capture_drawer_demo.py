from playwright.sync_api import sync_playwright
import os

os.makedirs("screenshots/drawer_verification", exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    
    for width in [1024, 768, 414]:
        context = browser.new_context(viewport={"width": width, "height": 850})
        page = context.new_page()
        page.goto("http://127.0.0.1:8000/", wait_until="networkidle")
        
        # Click hamburger
        page.locator("#mobile-hamburger-btn").click()
        page.wait_for_timeout(400)
        
        page.screenshot(path=f"screenshots/drawer_verification/drawer_open_{width}px.png")
        context.close()
        
    browser.close()
print("Drawer screenshots captured.")
