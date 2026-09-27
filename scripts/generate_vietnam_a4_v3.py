#!/usr/bin/env python3
"""Vietnam A4 v3 — shiny metallic gold day numbers.
Thin wrapper around v2; injects a background-clip:text gradient on .d-num
to replace the flat saffron yellow with a polished gold sheen.
All other pages (cover, day content, info pages, archive) are identical to v2.
"""
import asyncio, os
from pathlib import Path
from playwright.async_api import async_playwright
import generate_vietnam_a4_v2 as v2
import generate_kenya_a4 as ka4

BASE = "/Users/bickydutta/Brochure Generator"
OUT  = f"{BASE}/output/vietnam/Vietnam_A4_v3.pdf"
TMP  = "/private/tmp/vietnam_a4_v3.html"
W, H = ka4.W, ka4.H

# Flat classic gold — richer antique tone vs the saffron-yellow in v1/v2
SHINY_GOLD_CSS = """
.d-num {
  color: #D4AF37 !important;
  -webkit-text-fill-color: #D4AF37 !important;
  background: none !important;
  -webkit-background-clip: unset !important;
  background-clip: unset !important;
  text-shadow: 2px 2px 0 rgba(0,0,0,0.60), -1px -1px 0 rgba(0,0,0,0.32) !important;
}
"""


def build():
    html = v2.build()
    return html.replace("</head>", f"<style>{SHINY_GOLD_CSS}</style></head>", 1)


async def main():
    print("Building Vietnam A4 v3 HTML…")
    html = build()
    Path(TMP).write_text(html, encoding="utf-8")
    print("Rendering PDF…")
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 794, "height": 1123})
        await page.emulate_media(media="print")
        await page.goto(f"file://{TMP}", wait_until="domcontentloaded")
        await page.wait_for_timeout(2000)
        await page.pdf(path=OUT, width=W, height=H,
                       landscape=False, print_background=True,
                       margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        await browser.close()
        size = os.path.getsize(OUT)
        print(f"Done → {OUT}  ({size // 1024} KB)")


if __name__ == "__main__":
    asyncio.run(main())
