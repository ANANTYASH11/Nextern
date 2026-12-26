from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 900})
    page = context.new_page()
    page.goto("http://127.0.0.1:8000/", wait_until="networkidle")
    
    # Assert alert strip is visible initially
    strip = page.locator("#global-announcement-strip")
    assert strip.is_visible(), "Announcement strip should be visible initially"
    
    # Click dismiss button
    page.locator("#btn-dismiss-scam-alert").click()
    page.wait_for_timeout(300)
    
    # Assert alert strip is now hidden
    assert not strip.is_visible(), "Announcement strip should be hidden after dismiss"
    
    # Assert localStorage is set
    val = page.evaluate("() => localStorage.getItem('p24_scam_alert_dismissed')")
    assert val == "1", f"localStorage value should be '1', got {val}"
    
    # Reload page to verify persistence
    page.reload(wait_until="networkidle")
    assert not strip.is_visible(), "Announcement strip should remain hidden after page reload"
    
    page.screenshot(path="screenshots/drawer_verification/scam_alert_dismissed_1440px.png")
    print("Scam alert dismissal test PASSED and persisted.")
    
    context.close()
    browser.close()
