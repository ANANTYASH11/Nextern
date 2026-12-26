import os
import sys
import time
from playwright.sync_api import sync_playwright

BASE_URL = "http://127.0.0.1:8000"
OUTPUT_DIR = os.path.abspath("screenshots/qa_matrix")
os.makedirs(OUTPUT_DIR, exist_ok=True)

WIDTHS = [1440, 1280, 1100, 1024, 768, 414, 360]
ROUTES = [
    ("/", "home"),
    ("/internships", "internships"),
    ("/jobs", "jobs"),
    ("/hackathons", "hackathons"),
    ("/check", "check"),
    ("/prep", "prep"),
]
THEMES = ["light", "dark"]

def run_tests():
    results = {}
    console_errors = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        
        for width in WIDTHS:
            height = 900 if width >= 1024 else 800
            results[width] = {"passed": True, "details": []}
            print(f"\n================ Testing Width: {width}px ================")
            
            for theme in THEMES:
                for path, name in ROUTES:
                    context = browser.new_context(
                        viewport={"width": width, "height": height},
                        device_scale_factor=1
                    )
                    page = context.new_page()
                    
                    page_errors = []
                    page.on("console", lambda msg: page_errors.append(msg.text) if msg.type == "error" else None)
                    page.on("pageerror", lambda err: page_errors.append(str(err)))

                    url = f"{BASE_URL}{path}"
                    try:
                        page.goto(url, wait_until="networkidle", timeout=15000)
                    except Exception as e:
                        # Fallback to load
                        page.goto(url, wait_until="load", timeout=15000)
                    
                    # Set theme
                    page.evaluate(f"""
                        () => {{
                            currentTheme = '{theme}';
                            localStorage.setItem('p24_theme', '{theme}');
                            applyTheme();
                        }}
                    """)
                    page.wait_for_timeout(350)

                    # 1. Assert no horizontal scroll: scrollWidth <= innerWidth
                    scroll_info = page.evaluate("""
                        () => ({
                            scrollWidth: document.documentElement.scrollWidth,
                            innerWidth: window.innerWidth,
                            bodyScrollWidth: document.body.scrollWidth
                        })
                    """)
                    sw = scroll_info["scrollWidth"]
                    iw = scroll_info["innerWidth"]
                    if sw > iw:
                        results[width]["passed"] = False
                        msg = f"[{theme} {name}] Horizontal scroll overflow: scrollWidth={sw} > innerWidth={iw}"
                        results[width]["details"].append(msg)
                        print(f"  FAIL: {msg}")

                    # 2. Assert drawer visibility rules
                    if width >= 1100:
                        drawer_visible = page.evaluate("""
                            () => {
                                const drawer = document.getElementById('mobile-nav-drawer');
                                if (!drawer) return false;
                                const style = window.getComputedStyle(drawer);
                                return style.display !== 'none' && style.visibility !== 'hidden' && !style.transform.includes('-100%');
                            }
                        """)
                        if drawer_visible:
                            results[width]["passed"] = False
                            msg = f"[{theme} {name}] Mobile drawer is visible on desktop (>=1100px)!"
                            results[width]["details"].append(msg)
                            print(f"  FAIL: {msg}")
                    else:
                        # For <1100px, test opening drawer by clicking hamburger
                        if name == "home":
                            hamburger = page.locator("#mobile-hamburger-btn")
                            if hamburger.is_visible():
                                hamburger.click()
                                page.wait_for_timeout(250)
                                drawer_open = page.evaluate("""
                                    () => {
                                        const drawer = document.getElementById('mobile-nav-drawer');
                                        return drawer && drawer.classList.contains('open') && drawer.getAttribute('aria-hidden') === 'false';
                                    }
                                """)
                                if not drawer_open:
                                    results[width]["passed"] = False
                                    msg = f"[{theme} {name}] Mobile drawer failed to open on hamburger click at {width}px"
                                    results[width]["details"].append(msg)
                                    print(f"  FAIL: {msg}")
                                # Close drawer
                                page.evaluate("() => closeAllDrawers()")
                                page.wait_for_timeout(150)

                    # 3. Assert no nav label wraps (single line height for each nav item)
                    if width >= 1100:
                        nav_wrap_check = page.evaluate("""
                            () => {
                                const items = document.querySelectorAll('#primary-nav-links .nav-link, .brand-title, #btn-nav-post');
                                const wrapped = [];
                                items.forEach(el => {
                                    const rect = el.getBoundingClientRect();
                                    const computed = window.getComputedStyle(el);
                                    const text = el.innerText.trim();
                                    // Check line-height vs actual height (wrapping causes height > 40px or multiple lines)
                                    if (rect.height > 44 && !el.classList.contains('dropdown-toggle')) {
                                        wrapped.push({ text, height: rect.height });
                                    }
                                    if (computed.whiteSpace !== 'nowrap') {
                                        wrapped.push({ text, reason: 'white-space is not nowrap' });
                                    }
                                });
                                return wrapped;
                            }
                        """)
                        if nav_wrap_check:
                            results[width]["passed"] = False
                            msg = f"[{theme} {name}] Nav items wrapped: {nav_wrap_check}"
                            results[width]["details"].append(msg)
                            print(f"  FAIL: {msg}")

                    # 4. Assert zero console errors
                    # Filter out any non-fatal warnings
                    fatal_errors = [e for e in page_errors if not "favicon" in e.lower()]
                    if fatal_errors:
                        results[width]["passed"] = False
                        msg = f"[{theme} {name}] Console errors: {fatal_errors}"
                        results[width]["details"].append(msg)
                        console_errors.extend(fatal_errors)
                        print(f"  FAIL: {msg}")

                    # 5. Capture full-page screenshot
                    shot_path = os.path.join(OUTPUT_DIR, f"{theme}_{width}px_{name}.png")
                    page.screenshot(path=shot_path, full_page=True)

                    context.close()
            
            status_str = "PASS" if results[width]["passed"] else "FAIL"
            print(f"Width {width}px: {status_str}")

        browser.close()

    print("\n" + "=" * 60)
    print("           RESPONSIVE QA MATRIX SUMMARY")
    print("=" * 60)
    print(f"{'Width':<10} | {'Status':<10} | {'Issues'}")
    print("-" * 60)
    for w in WIDTHS:
        stat = "PASS" if results[w]["passed"] else "FAIL"
        issues = "; ".join(results[w]["details"]) if results[w]["details"] else "All checks passed (No scroll, 0 errors, drawer verified)"
        print(f"{str(w) + 'px':<10} | {stat:<10} | {issues}")
    print("=" * 60)

if __name__ == "__main__":
    run_tests()
