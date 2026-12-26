import os
import json
import asyncio
from playwright.async_api import async_playwright

os.makedirs("screenshots/reference", exist_ok=True)

async def study():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        
        widths = [1440, 1024, 390]
        results = {}
        
        for width in widths:
            context = await browser.new_context(viewport={"width": width, "height": 900})
            page = await context.new_page()
            print(f"Loading https://attendohr.com/ at {width}px...")
            try:
                await page.goto("https://attendohr.com/", wait_until="networkidle", timeout=30000)
            except Exception as e:
                print(f"Warning on navigation: {e}")
                # Wait a bit if networkidle timed out
                await page.wait_for_timeout(3000)

            # Full page screenshot
            await page.screenshot(path=f"screenshots/reference/attendohr_full_{width}.png", full_page=True)
            print(f"Saved full page screenshot at {width}px")

            # Extract metrics from page
            metrics = await page.evaluate('''() => {
                const getComp = (el) => window.getComputedStyle(el);
                
                // Header
                const header = document.querySelector('header') || document.querySelector('nav');
                const headerStyle = header ? getComp(header) : null;
                
                // Containers
                const containers = Array.from(document.querySelectorAll('.container, [class*="container"], [class*="max-w-"], section > div'));
                const containerMetrics = containers.slice(0, 10).map(c => {
                    const s = getComp(c);
                    return {
                        class: c.className,
                        maxWidth: s.maxWidth,
                        paddingLeft: s.paddingLeft,
                        paddingRight: s.paddingRight,
                        width: s.width
                    };
                });

                // Sections
                const sections = Array.from(document.querySelectorAll('section, main > div, header + div'));
                const sectionMetrics = sections.map((sec, idx) => {
                    const s = getComp(sec);
                    const h = sec.querySelector('h1, h2, h3');
                    return {
                        idx,
                        tag: sec.tagName,
                        class: sec.className,
                        paddingTop: s.paddingTop,
                        paddingBottom: s.paddingBottom,
                        marginTop: s.marginTop,
                        marginBottom: s.marginBottom,
                        heading: h ? h.textContent.trim().substring(0, 60) : null
                    };
                });

                // Headings
                const h1 = document.querySelector('h1');
                const h2 = document.querySelector('h2');
                const h3 = document.querySelector('h3');
                const p = document.querySelector('p');
                const btn = document.querySelector('button, a[class*="btn"], a[class*="button"]');

                const typo = {
                    h1: h1 ? {
                        fontSize: getComp(h1).fontSize,
                        fontWeight: getComp(h1).fontWeight,
                        lineHeight: getComp(h1).lineHeight,
                        letterSpacing: getComp(h1).letterSpacing,
                        fontFamily: getComp(h1).fontFamily
                    } : null,
                    h2: h2 ? {
                        fontSize: getComp(h2).fontSize,
                        fontWeight: getComp(h2).fontWeight,
                        lineHeight: getComp(h2).lineHeight,
                        fontFamily: getComp(h2).fontFamily
                    } : null,
                    h3: h3 ? {
                        fontSize: getComp(h3).fontSize,
                        fontWeight: getComp(h3).fontWeight,
                        lineHeight: getComp(h3).lineHeight
                    } : null,
                    body: p ? {
                        fontSize: getComp(p).fontSize,
                        fontWeight: getComp(p).fontWeight,
                        lineHeight: getComp(p).lineHeight,
                        fontFamily: getComp(p).fontFamily
                    } : null
                };

                // Cards
                const cards = Array.from(document.querySelectorAll('[class*="card"], [class*="rounded"], [class*="shadow"]'));
                const cardMetrics = cards.slice(0, 5).map(c => {
                    const s = getComp(c);
                    return {
                        borderRadius: s.borderRadius,
                        boxShadow: s.boxShadow,
                        border: s.border,
                        backgroundColor: s.backgroundColor
                    };
                });

                // Buttons
                const btnMetrics = btn ? {
                    padding: getComp(btn).padding,
                    borderRadius: getComp(btn).borderRadius,
                    fontSize: getComp(btn).fontSize,
                    fontWeight: getComp(btn).fontWeight,
                    height: getComp(btn).height
                } : null;

                return {
                    header: headerStyle ? {
                        height: headerStyle.height,
                        position: headerStyle.position,
                        top: headerStyle.top,
                        backgroundColor: headerStyle.backgroundColor,
                        boxShadow: headerStyle.boxShadow
                    } : null,
                    containerMetrics,
                    sectionMetrics,
                    typo,
                    cardMetrics,
                    btnMetrics
                };
            }''')
            results[str(width)] = metrics
            await context.close()

        await browser.close()
        
        with open("screenshots/reference/reference_metrics.json", "w") as f:
            json.dump(results, f, indent=2)
        print("Reference metrics extracted and written to screenshots/reference/reference_metrics.json")

if __name__ == "__main__":
    asyncio.run(study())
