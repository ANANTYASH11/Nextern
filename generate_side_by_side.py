import os
import asyncio
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw, ImageFont

os.makedirs("screenshots/side_by_side", exist_ok=True)
os.makedirs("screenshots/reference_sections", exist_ok=True)

SECTIONS = [
    {"id": "header", "name": "Global Header", "nex_sel": "#main-site-header", "ref_sel": "header"},
    {"id": "hero", "name": "Hero Section", "nex_sel": "#section-hero", "ref_idx": 1},
    {"id": "marquee", "name": "Marquee Band", "nex_sel": "#section-marquee", "ref_idx": 2},
    {"id": "pain_points", "name": "Pain Points", "nex_sel": "#section-pain-points", "ref_idx": 3},
    {"id": "pipeline", "name": "The Pipeline", "nex_sel": "#section-pipeline", "ref_idx": 4},
    {"id": "features", "name": "6 Features Grid", "nex_sel": "#section-features", "ref_idx": 5},
    {"id": "tools", "name": "Our Tools", "nex_sel": "#section-tools", "ref_idx": 6},
    {"id": "both_sides", "name": "Built for Both Sides", "nex_sel": "#section-both-sides", "ref_idx": 7},
    {"id": "reviews", "name": "Reviews Row", "nex_sel": "#section-reviews", "ref_idx": 8},
    {"id": "faq", "name": "FAQ Accordion", "nex_sel": "#section-faq", "ref_idx": 9},
    {"id": "cta_band", "name": "CTA Band", "nex_sel": "#section-cta-band", "ref_idx": 10},
    {"id": "verify_form", "name": "Verification Form", "nex_sel": "#section-verify-form", "ref_idx": 11},
    {"id": "footer", "name": "Global Footer", "nex_sel": "#nx-global-footer", "ref_sel": "footer"},
]

def make_side_by_side(ref_path, nex_path, out_path, title):
    if not os.path.exists(ref_path) or not os.path.exists(nex_path):
        print(f"Skipping {out_path}: missing input ({ref_path} or {nex_path})")
        return
    
    img_ref = Image.open(ref_path).convert("RGB")
    img_nex = Image.open(nex_path).convert("RGB")
    
    # Scale reference or nex if widths differ significantly, or keep their natural width
    target_w = max(img_ref.width, img_nex.width)
    
    # Resize both to same width keeping aspect ratio
    def resize_to_w(img, w):
        h = int(img.height * (w / img.width))
        return img.resize((w, h), Image.Resampling.LANCZOS)
    
    ref_resized = resize_to_w(img_ref, target_w)
    nex_resized = resize_to_w(img_nex, target_w)
    
    max_h = max(ref_resized.height, nex_resized.height)
    header_h = 60
    border = 2
    gap = 20
    
    total_w = target_w * 2 + gap + border * 4
    total_h = max_h + header_h + 40
    
    canvas = Image.new("RGB", (total_w, total_h), color=(248, 250, 252))
    draw = ImageDraw.Draw(canvas)
    
    # Title bar
    draw.rectangle([(0, 0), (total_w, header_h)], fill=(15, 23, 42))
    draw.text((24, 18), title, fill=(255, 255, 255))
    
    # Labels
    label_y = header_h + 10
    draw.text((24, label_y), "REFERENCE: attendohr.com (Layout & Rhythm Source)", fill=(71, 85, 105))
    draw.text((target_w + gap + 24, label_y), "NEXTERN REBUILT (Original Brand, Copy & SVGs)", fill=(29, 78, 216))
    
    # Paste images
    content_y = header_h + 35
    canvas.paste(ref_resized, (border, content_y))
    canvas.paste(nex_resized, (target_w + gap + border, content_y))
    
    # Divider line
    div_x = target_w + gap // 2
    draw.line([(div_x, header_h), (div_x, total_h)], fill=(226, 232, 240), width=2)
    
    canvas.save(out_path, quality=90)
    print(f"Generated side-by-side: {out_path}")

async def run():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        widths = [1440, 1024, 390]
        
        for w in widths:
            print(f"--- Processing width {w}px ---")
            # 1. Reference page (only load over network if files missing)
            ref_ctx = None
            ref_page = None
            ref_sections = []
            if not os.path.exists(f"screenshots/reference/attendohr_full_{w}.png"):
                ref_ctx = await browser.new_context(viewport={"width": w, "height": 900})
                ref_page = await ref_ctx.new_page()
                try:
                    await ref_page.goto("https://attendohr.com/", wait_until="networkidle", timeout=30000)
                except Exception:
                    await ref_page.wait_for_timeout(3000)
                ref_sections = await ref_page.query_selector_all("header, section, footer")
            
            # 2. Nextern page
            nex_ctx = await browser.new_context(viewport={"width": w, "height": 900})
            nex_page = await nex_ctx.new_page()
            await nex_page.goto("http://127.0.0.1:8000/", wait_until="networkidle")
            await nex_page.wait_for_timeout(1000)
            
            ref_full_path = f"screenshots/reference/attendohr_full_{w}.png"
            nex_full_path = f"screenshots/nextern/nextern_full_{w}.png"
            await nex_page.screenshot(path=nex_full_path, full_page=True)
            out_full_sbs = f"screenshots/side_by_side/sbs_full_page_{w}.png"
            make_side_by_side(ref_full_path, nex_full_path, out_full_sbs, f"Full Page Parity Comparison ({w}px)")
            
            for sec in SECTIONS:
                s_id = sec["id"]
                s_name = sec["name"]
                
                # Capture reference section if not present
                ref_sec_file = f"screenshots/reference_sections/ref_{s_id}_{w}.png"
                if not os.path.exists(ref_sec_file) and ref_page:
                    try:
                        if "ref_sel" in sec:
                            ref_el = await ref_page.query_selector(sec["ref_sel"])
                        else:
                            idx = sec["ref_idx"]
                            ref_el = ref_sections[idx] if idx < len(ref_sections) else None
                        
                        if ref_el:
                            await ref_el.screenshot(path=ref_sec_file)
                    except Exception as e:
                        print(f"Error capturing ref {s_id} at {w}: {e}")
                
                # Capture Nextern section
                nex_sec_file = f"screenshots/nextern/nextern_{s_id}_{w}.png"
                try:
                    nex_el = await nex_page.query_selector(sec["nex_sel"])
                    if nex_el:
                        await nex_el.screenshot(path=nex_sec_file)
                except Exception as e:
                    print(f"Error capturing nex {s_id} at {w}: {e}")
                
                out_sbs = f"screenshots/side_by_side/sbs_{s_id}_{w}.png"
                make_side_by_side(ref_sec_file, nex_sec_file, out_sbs, f"{s_name} - Parity Comparison ({w}px)")
            
            if ref_ctx:
                await ref_ctx.close()
            await nex_ctx.close()
            
        await browser.close()
    print("All side-by-side screenshots generated successfully!")

if __name__ == "__main__":
    asyncio.run(run())
