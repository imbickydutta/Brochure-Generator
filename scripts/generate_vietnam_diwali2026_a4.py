#!/usr/bin/env python3
"""Vietnam Diwali Special 2026 — Client Copy (with Archive Pages).
Wraps generate_vietnam_nov09_nomeal_a4.py and injects the same 'From Our Archives'
postcard pages as Vietnam_A4_Extended, sourced from generate_vietnam_a4_extended.py.
Output PDF name is clean and suitable for sharing with the client.
"""
import asyncio, os
from pathlib import Path
from playwright.async_api import async_playwright
import generate_vietnam_nov09_nomeal_a4 as nomeal
import generate_vietnam_a4_extended as ext
import generate_kenya_a4 as ka4

OUT = "/Users/bickydutta/Brochure Generator/output/vietnam/Vietnam_Diwali_Special_2026.pdf"
TMP = "/private/tmp/vietnam_diwali2026_client.html"


def build():
    html = nomeal.build()

    # Inject archive CSS (emerald theme postcard styles)
    html = html.replace("</head>", f"<style>{ext.ARCHIVE_CSS}</style></head>", 1)

    # Prepare + resize archive photos (cached in /tmp/vietnam_archive_cache_v1/)
    print("Preparing archive photos…")
    photo_paths = ext.prep_photos()

    # Build archive pages and inject after the same day numbers as the extended PDF
    arc_pages = {
        day: ext.make_archive_page(subtitle, rows, photo_paths)
        for subtitle, day, rows in ext.ARCHIVE_PAGES
    }
    for day in sorted(arc_pages.keys(), reverse=True):
        html = ext.inject_after_day(html, day, arc_pages[day])

    return html


async def main():
    print("Building Vietnam Diwali Special 2026…")
    html = build()
    Path(TMP).write_text(html, encoding="utf-8")
    print("Rendering PDF…")
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page   = await browser.new_page(viewport={"width": 794, "height": 1123})
        await page.emulate_media(media="print")
        await page.goto(f"file://{TMP}", wait_until="domcontentloaded")
        await page.wait_for_timeout(2000)
        await page.pdf(path=OUT, width=ka4.W, height=ka4.H,
                       landscape=False, print_background=True,
                       margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        await browser.close()
        size = os.path.getsize(OUT)
        print(f"Done → {OUT}  ({size // 1024} KB)")


if __name__ == "__main__":
    asyncio.run(main())
