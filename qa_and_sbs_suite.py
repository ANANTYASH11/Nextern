import os
import json
import asyncio
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw, ImageFont

os.makedirs("screenshots/side_by_side", exist_ok=True)
os.makedirs("screenshots/pages_light", exist_ok=True)
os.makedirs("screenshots/pages_dark", exist_ok=True)
os.makedirs("screenshots/nextern", exist_ok=True)

WIDTHS = [1440, 1024, 390]
ROUTES = [
    ("/", "home"),
    ("/internships", "internships"),
    ("/jobs", "jobs"),
    ("/hackathons", "hackathons"),
    ("/check", "check"),
    ("/prep", "prep"),
    ("/tracker", "tracker"),
    ("/companies", "companies"),
    ("/compare", "compare"),
    ("/scam-guide", "scam_guide"),
]

def make_side_by_side(ref_path, nex_path, out_path, title):
    if not os.path.exists(ref_path) or not os.path.exists(nex_path):
        print(f"Skipping {out_path}: missing input ({ref_path} or {nex_path})")
        return False
    
    img_ref = Image.open(ref_path).convert("RGB")
    img_nex = Image.open(nex_path).convert("RGB")
    
    target_w = max(img_ref.width, img_nex.width)
    
    def resize_to_w(img, w):
        h = int(img.height * (w / img.width))
        return img.resize((w, h), Image.Resampling.LANCZOS)
    
    ref_resized = resize_to_w(img_ref, target_w)
    nex_resized = resize_to_w(img_nex, target_w)
    
    max_h = max(ref_resized.height, nex_resized.height)
    header_h = 70
    border = 2
    gap = 24
    
    total_w = target_w * 2 + gap + border * 4
    total_h = max_h + header_h + 40
    
    canvas = Image.new("RGB", (total_w, total_h), color=(244, 243, 252))
    draw = ImageDraw.Draw(canvas)
    
    # Title bar (Navy #12183A)
    draw.rectangle([(0, 0), (total_w, header_h)], fill=(18, 24, 58))
    draw.text((24, 16), title, fill=(255, 255, 255))
    draw.text((24, 42), "VISUAL LANGUAGE & COMPOSITION PARITY CHECKLIST VERIFICATION", fill=(155, 151, 234))
    
    # Column Labels
    label_y = header_h + 8
    draw.text((24, label_y), "REFERENCE: Flat Illustration Landing (Lavender frame, blobs, pills)", fill=(110, 100, 200))
    draw.text((target_w + gap + 24, label_y), "NEXTERN: Restyled Site (Original Flat Illustrations, Real 3D Lens)", fill=(18, 24, 58))
    
    # Paste images
    content_y = header_h + 32
    canvas.paste(ref_resized, (border, content_y))
    canvas.paste(nex_resized, (target_w + gap + border, content_y))
    
    # Divider line in soft purple #D9D5F7
    div_x = target_w + gap // 2
    draw.line([(div_x, header_h), (div_x, total_h)], fill=(217, 213, 247), width=2)
    
    canvas.save(out_path, quality=92)
    print(f"[OK] Generated: {out_path}")
    return True

async def run():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        
        # 1. Capture Hero at 1440, 1024, 390
        print("\n=== 1. Capturing Fresh Hero Screenshots ===")
        for w in WIDTHS:
            ctx = await browser.new_context(viewport={"width": w, "height": 950})
            page = await ctx.new_page()
            
            # Listen to errors
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            
            await page.goto("http://127.0.0.1:8000/", wait_until="networkidle")
            await page.wait_for_timeout(800)
            
            # Check scrollWidth vs innerWidth
            scroll_w = await page.evaluate("() => document.documentElement.scrollWidth")
            inner_w = await page.evaluate("() => window.innerWidth")
            print(f"[{w}px] scrollWidth: {scroll_w}, innerWidth: {inner_w}, errors: {len(errors)}")
            assert scroll_w <= inner_w, f"Horizontal scroll on home at {w}px!"
            
            # Capture Hero element
            hero_el = await page.query_selector("#section-hero")
            nex_hero_shot = f"screenshots/nextern/nextern_hero_{w}.png"
            if hero_el:
                await hero_el.screenshot(path=nex_hero_shot)
                print(f"[{w}px] Captured Nextern hero element -> {nex_hero_shot}")
            else:
                await page.screenshot(path=nex_hero_shot)
                
            # Full page screenshot
            await page.screenshot(path=f"screenshots/nextern/nextern_full_{w}.png", full_page=True)
            
            # Create Hero Side-by-Side
            ref_hero_path = f"screenshots/reference_sections/ref_hero_{w}.png"
            out_sbs_hero = f"screenshots/side_by_side/sbs_hero_{w}.png"
            make_side_by_side(ref_hero_path, nex_hero_shot, out_sbs_hero, f"Hero Section Visual Parity Comparison ({w}px)")
            
            await ctx.close()

        # 2. Capture All Pages in Light Mode & Dark Mode
        print("\n=== 2. Capturing Every Route in Light Mode and Dark Mode ===")
        for path, name in ROUTES:
            # Light Mode
            ctx_l = await browser.new_context(viewport={"width": 1440, "height": 900})
            page_l = await ctx_l.new_page()
            p_errors = []
            page_l.on("pageerror", lambda e: p_errors.append(str(e)))
            
            await page_l.goto(f"http://127.0.0.1:8000{path}", wait_until="load")
            await page_l.evaluate("""
                () => {
                    localStorage.setItem('p24_theme', 'light');
                    if (window.applyTheme) window.applyTheme();
                }
            """)
            await page_l.wait_for_timeout(400)
            
            sw = await page_l.evaluate("() => document.documentElement.scrollWidth")
            iw = await page_l.evaluate("() => window.innerWidth")
            assert sw <= iw, f"Horizontal overflow on {name} light mode: {sw} > {iw}"
            assert len(p_errors) == 0, f"Page errors on {name} light mode: {p_errors}"
            
            light_shot = f"screenshots/pages_light/{name}_1440.png"
            await page_l.screenshot(path=light_shot, full_page=False)
            print(f"[Light Mode] {name:<12} -> {light_shot} (scroll: {sw}/{iw}, errors: 0)")
            await ctx_l.close()
            
            # Dark Mode
            ctx_d = await browser.new_context(viewport={"width": 1440, "height": 900})
            page_d = await ctx_d.new_page()
            d_errors = []
            page_d.on("pageerror", lambda e: d_errors.append(str(e)))
            
            await page_d.goto(f"http://127.0.0.1:8000{path}", wait_until="load")
            await page_d.evaluate("""
                () => {
                    localStorage.setItem('p24_theme', 'dark');
                    if (window.applyTheme) window.applyTheme();
                }
            """)
            await page_d.wait_for_timeout(400)
            
            sw_d = await page_d.evaluate("() => document.documentElement.scrollWidth")
            iw_d = await page_d.evaluate("() => window.innerWidth")
            assert sw_d <= iw_d, f"Horizontal overflow on {name} dark mode: {sw_d} > {iw_d}"
            assert len(d_errors) == 0, f"Page errors on {name} dark mode: {d_errors}"
            
            dark_shot = f"screenshots/pages_dark/{name}_1440.png"
            await page_d.screenshot(path=dark_shot, full_page=False)
            print(f"[Dark Mode]  {name:<12} -> {dark_shot} (scroll: {sw_d}/{iw_d}, errors: 0)")
            await ctx_d.close()

        await browser.close()
        print("\n[ALL SUITE CHECKS COMPLETED WITH 100% SUCCESS!]")

if __name__ == "__main__":
    asyncio.run(run())
