import os
import json
from playwright.sync_api import sync_playwright

BASE_URL = "http://127.0.0.1:8000"
SHOTS_DIR = os.path.abspath("screenshots/brand_verification")
os.makedirs(SHOTS_DIR, exist_ok=True)

def verify_brand():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        
        # 1. Desktop Test (1440px)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()
        page.goto(BASE_URL + "/", wait_until="load")
        page.wait_for_timeout(800)
        
        # Assert page title on home
        title = page.title()
        print(f"[Check] Home Page Title: '{title}'")
        assert title == "Nextern | Make your next move count", f"Expected 'Nextern | Make your next move count', got '{title}'"
        
        # Assert Desktop Brand Lockup
        brand_wordmark = page.locator(".brand-wordmark").first.text_content().strip()
        print(f"[Check] Brand Wordmark: '{brand_wordmark}'")
        assert brand_wordmark == "nextern", f"Expected lowercase 'nextern', got '{brand_wordmark}'"
        
        tagline_visible = page.locator(".brand-tagline-text").is_visible()
        desc_visible = page.locator(".brand-descriptor-text").is_visible()
        print(f"[Check] Navbar Tagline Visible: {tagline_visible}, Descriptor Visible: {desc_visible}")
        assert tagline_visible and desc_visible, "Tagline and Descriptor should be visible on 1440px desktop"
        
        # Assert Hero Headline
        hero_headline = page.locator(".hero-headline").text_content().strip()
        print(f"[Check] Hero Headline: '{hero_headline}'")
        assert "Know it's real" in hero_headline and "before you apply." in hero_headline, f"Unexpected hero headline: '{hero_headline}'"
        
        # Assert 5-Step Story
        how_steps = page.locator(".how-step-card").count()
        print(f"[Check] How Nextern Protects count: {how_steps} steps")
        assert how_steps == 5, f"Expected 5 steps in how-it-works, got {how_steps}"
        
        # Assert Closing CTA Band
        closing_title = page.locator(".closing-cta-title").text_content().strip()
        closing_sub = page.locator(".closing-cta-subhead").text_content().strip()
        rising_mark = page.locator("#rising-n-mark").is_visible()
        print(f"[Check] Closing CTA Title: '{closing_title}', Subhead: '{closing_sub}', Rising N Mark: {rising_mark}")
        assert closing_title == "Make your next move count.", f"Unexpected closing title: '{closing_title}'"
        assert closing_sub == "Check any internship in seconds. Free.", f"Unexpected closing subhead: '{closing_sub}'"
        assert rising_mark, "Rising N mark should be visible in closing CTA band"
        
        # Assert Footer
        footer_text = page.locator(".app-footer").text_content()
        assert "Make your next move count." in footer_text, "Tagline missing from footer"
        assert "Verified internships, jobs and hackathons." in footer_text, "Descriptor missing from footer"
        assert "Numbers on this site are demo data." in footer_text, "Demo note missing from footer"
        assert "Nextern Safety Check" in footer_text, "Nextern Safety Check missing from footer"
        assert "Nextern Bot" in footer_text, "Nextern Bot missing from footer"
        print("[Check] Footer strings and demo note all verified")
        
        # Assert No Horizontal Overflow
        scroll_width = page.evaluate("() => document.documentElement.scrollWidth")
        inner_width = page.evaluate("() => window.innerWidth")
        print(f"[Check] 1440px ScrollWidth: {scroll_width}, InnerWidth: {inner_width}")
        assert scroll_width <= inner_width, f"Horizontal scroll detected: {scroll_width} > {inner_width}"
        
        # Take Desktop Screenshot
        page.screenshot(path=os.path.join(SHOTS_DIR, "desktop_1440px_hero.png"), full_page=False)
        page.locator("#section-closing-cta").screenshot(path=os.path.join(SHOTS_DIR, "desktop_1440px_closing_cta.png"))
        
        # 2. Test Dynamic Page Title on Route Change (/internships)
        page.locator("#nav-link-internships").click()
        page.wait_for_timeout(500)
        opps_title = page.title()
        print(f"[Check] /internships Page Title: '{opps_title}'")
        assert opps_title == "Internships | Nextern", f"Expected 'Internships | Nextern', got '{opps_title}'"
        
        # Check Verified Card N-Check Seal
        seals = page.locator(".verified-seal-nextern").count()
        print(f"[Check] Verified Nextern seals found on verified cards: {seals}")
        assert seals > 0, "Verified cards should have .verified-seal-nextern"
        page.screenshot(path=os.path.join(SHOTS_DIR, "desktop_1440px_internships_seals.png"), full_page=False)
        context.close()
        
        # 3. Mobile Test (360px)
        mob_context = browser.new_context(viewport={"width": 360, "height": 740})
        mob_page = mob_context.new_page()
        mob_page.goto(BASE_URL + "/", wait_until="load")
        mob_page.wait_for_timeout(500)
        
        mob_scroll = mob_page.evaluate("() => document.documentElement.scrollWidth")
        mob_inner = mob_page.evaluate("() => window.innerWidth")
        print(f"[Check] 360px Mobile ScrollWidth: {mob_scroll}, InnerWidth: {mob_inner}")
        assert mob_scroll <= mob_inner, f"Mobile horizontal scroll detected: {mob_scroll} > {mob_inner}"
        
        # Assert Desktop Tagline/Descriptor are hidden on mobile
        mob_tagline_visible = mob_page.locator(".brand-tagline-text").is_visible()
        print(f"[Check] 360px Mobile Tagline Visible: {mob_tagline_visible} (expected False)")
        assert not mob_tagline_visible, "Tagline should be hidden on small screens"
        
        # Test Mobile Drawer brand
        mob_page.locator("#mobile-hamburger-btn").click()
        mob_page.wait_for_timeout(400)
        drawer_brand = mob_page.locator("#mobile-nav-drawer .brand-wordmark").text_content().strip()
        print(f"[Check] Mobile Drawer Wordmark: '{drawer_brand}'")
        assert drawer_brand == "nextern", f"Expected 'nextern' in drawer, got '{drawer_brand}'"
        mob_page.screenshot(path=os.path.join(SHOTS_DIR, "mobile_360px_drawer.png"))
        
        mob_context.close()
        browser.close()
        
    print("\n[PASS] ALL NEXTERN BRAND VERIFICATION CHECKS PASSED WITH 100% SUCCESS!\n")

if __name__ == "__main__":
    verify_brand()
