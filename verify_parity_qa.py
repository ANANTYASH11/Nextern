import os
import json
import asyncio
from playwright.async_api import async_playwright

os.makedirs("screenshots/nextern", exist_ok=True)
os.makedirs("screenshots/side_by_side", exist_ok=True)

async def test_and_capture():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        widths = [1440, 1024, 390]
        
        console_errors = []
        horizontal_scroll_issues = []

        for width in widths:
            context = await browser.new_context(viewport={"width": width, "height": 900})
            page = await context.new_page()

            page.on("console", lambda msg: console_errors.append(f"[{width}px] {msg.type}: {msg.text}") if msg.type == "error" else None)
            page.on("pageerror", lambda err: console_errors.append(f"[{width}px] Uncaught: {err}"))

            print(f"Testing Nextern at {width}px...")
            await page.goto("http://127.0.0.1:8000/", wait_until="networkidle")
            await page.wait_for_timeout(1000)

            # Check horizontal overflow
            overflow = await page.evaluate('''() => {
                const docWidth = document.documentElement.scrollWidth;
                const winWidth = window.innerWidth;
                return {
                    docWidth,
                    winWidth,
                    hasScroll: docWidth > winWidth
                };
            }''')
            print(f"Overflow check at {width}px: {overflow}")
            if overflow["hasScroll"]:
                horizontal_scroll_issues.append(f"Width {width}px has horizontal scroll: scrollWidth {overflow['docWidth']} > innerWidth {overflow['winWidth']}")

            # Full page screenshot
            await page.screenshot(path=f"screenshots/nextern/nextern_full_{width}.png", full_page=True)
            print(f"Saved full page screenshot at {width}px")

            # Capture individual key sections for side-by-side comparison
            sections = [
                ("header", "#main-site-header"),
                ("hero", "#section-hero"),
                ("marquee", "#section-marquee"),
                ("pain_points", "#section-pain-points"),
                ("pipeline", "#section-pipeline"),
                ("features", "#section-features"),
                ("tools", "#section-tools"),
                ("both_sides", "#section-both-sides"),
                ("reviews", "#section-reviews"),
                ("faq", "#section-faq"),
                ("cta_band", "#section-cta-band"),
                ("verify_form", "#section-verify-form"),
                ("trust", "#section-trust"),
                ("footer", "#site-footer")
            ]

            for sec_name, selector in sections:
                loc = page.locator(selector)
                if await loc.count() > 0:
                    try:
                        await loc.screenshot(path=f"screenshots/nextern/nextern_{sec_name}_{width}.png")
                    except Exception as e:
                        print(f"Could not screenshot section {sec_name} at {width}px: {e}")

            # Test interactions on 1440px
            if width == 1440:
                print("Testing interactions at 1440px...")
                
                # 1. Test Mega-Menu Hover
                product_btn = page.locator(".nav-item.has-mega-menu").first
                await product_btn.hover()
                await page.wait_for_timeout(300)
                await page.screenshot(path="screenshots/nextern/interaction_mega_menu_product_1440.png")
                print("Captured Product Mega-Menu screenshot.")

                # 2. Test Scroll Hide/Show
                await page.evaluate("window.scrollTo(0, 500)")
                await page.wait_for_timeout(400)
                # Should be hidden
                await page.screenshot(path="screenshots/nextern/interaction_header_scroll_down_1440.png")
                await page.evaluate("window.scrollTo(0, 200)")
                await page.wait_for_timeout(400)
                # Should return
                await page.screenshot(path="screenshots/nextern/interaction_header_scroll_up_1440.png")
                await page.evaluate("window.scrollTo(0, 0)")
                await page.wait_for_timeout(300)

                # 3. Test Command Palette on '/'
                await page.keyboard.press("/")
                await page.wait_for_timeout(400)
                await page.screenshot(path="screenshots/nextern/interaction_command_palette_1440.png")
                # Close with Escape
                await page.keyboard.press("Escape")
                await page.wait_for_timeout(200)

                # 4. Test FAQ Accordion click
                faq2 = page.locator(".faq-trigger").nth(1)
                await faq2.click()
                await page.wait_for_timeout(300)
                await page.screenshot(path="screenshots/nextern/interaction_faq_accordion_1440.png")

                # 5. Test Tool Modals
                await page.locator(".btn-tool-action").first.click()
                await page.wait_for_timeout(300)
                await page.screenshot(path="screenshots/nextern/interaction_tool_extension_modal_1440.png")
                await page.locator("#modal-extension .modal-close-btn").click()
                await page.wait_for_timeout(200)

                # 6. Test Form Submission
                await page.locator("#org-input-name").fill("Rohan Sharma")
                await page.locator("#org-input-email").fill("rohan@paysphere.com")
                await page.locator("#org-input-phone").fill("+91 98765 12345")
                await page.locator("#org-input-company").fill("PaySphere")
                await page.locator("#org-input-city").fill("Bengaluru")
                await page.locator("#btn-org-verify-submit").click()
                await page.wait_for_timeout(800)
                await page.screenshot(path="screenshots/nextern/interaction_verify_form_submitted_1440.png")
                print("Captured organisation verification submission.")

                # 7. Test Cookie Consent Customise Modal
                await page.locator(".btn-cookie-customise").click()
                await page.wait_for_timeout(300)
                await page.screenshot(path="screenshots/nextern/interaction_cookie_modal_1440.png")
                await page.locator("#modal-cookie-prefs .modal-close-btn").click()
                await page.wait_for_timeout(200)

            await context.close()

        await browser.close()

        print("\n" + "="*50)
        print("QA RESULTS SUMMARY:")
        print(f"Console Errors ({len(console_errors)}): {console_errors}")
        print(f"Horizontal Scroll Issues ({len(horizontal_scroll_issues)}): {horizontal_scroll_issues}")
        print("="*50 + "\n")

if __name__ == "__main__":
    asyncio.run(test_and_capture())
