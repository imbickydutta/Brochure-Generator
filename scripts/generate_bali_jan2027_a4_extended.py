#!/usr/bin/env python3
"""Bali with Nusa Penida — January 2027 copy.
Same brochure as the current Bali extended version, with dates shifted to
22 Jan 2027 through 30 Jan 2027.
"""
import asyncio, os
from pathlib import Path
from playwright.async_api import async_playwright

import generate_bali_a4_extended as ext
import generate_kenya_a4 as a4

BASE = "/Users/bickydutta/Brochure Generator"
OUT  = f"{BASE}/output/bali/Bali with Nusa Penida Jan 2027 - Bidesh and Beyond.pdf"
TMP  = "/private/tmp/bali_jan2027_a4_ext.html"

REPLACEMENTS = [
    ("Oct 25, 2026", "Jan 22, 2027"),
    ("Oct 26, 2026", "Jan 23, 2027"),
    ("Oct 27, 2026", "Jan 24, 2027"),
    ("Oct 28, 2026", "Jan 25, 2027"),
    ("Oct 29, 2026", "Jan 26, 2027"),
    ("Oct 30, 2026", "Jan 27, 2027"),
    ("Oct 31, 2026", "Jan 28, 2027"),
    ("Nov 01, 2026", "Jan 29, 2027"),
    ("Nov 02, 2026", "Jan 30, 2027"),
    ("Oct 25 &ndash; Nov 02, 2026", "Jan 22 &ndash; Jan 30, 2027"),
    ("Oct 25 &ndash; Jan 30, 2027", "Jan 22 &ndash; Jan 30, 2027"),
    ("Oct &ndash; Nov 2026", "Jan 2027"),
    ("October 2026", "January 2027"),
    ("Group Tour 2026", "Group Tour 2027"),
    ("Bali 2026", "Bali 2027"),
    ("Bali 2026 — Bidesh &amp; Beyond", "Bali 2027 — Bidesh &amp; Beyond"),
    (
        "October&ndash;November is Bali&rsquo;s shoulder season with occasional afternoon showers.",
        "January is Bali&rsquo;s wet season with occasional tropical showers.",
    ),
    (
        "5% GST + 2% TCS on full package value &mdash; payable in INR",
        "5% GST + 2% TCS on package value inclusive of GST &mdash; payable in INR",
    ),
    ("at &#8377;96 / USD", "at &#8377;97.5 / USD"),
    ("&#8377;82,800", "&#8377;83,625"),
    ("&#8377;4,140", "&#8377;4,181"),
    ("<span>2% TCS</span><span>&#8377;1,656</span>", "<span>2% TCS <span style=\"font-size:12pt;color:rgba(5,40,55,0.58)\">(incl. GST)</span></span><span>&#8377;1,756</span>"),
    ("&#8377;88,596", "&#8377;89,562"),
]


def build():
    html = ext.build()
    for old, new in REPLACEMENTS:
        html = html.replace(old, new)
    return html


async def main():
    html = build()
    Path(TMP).write_text(html, encoding="utf-8")
    print("Rendering Bali with Nusa Penida Jan 2027 PDF...")
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 794, "height": 1123})
        await page.emulate_media(media="print")
        await page.goto(f"file://{TMP}", wait_until="domcontentloaded")
        await page.wait_for_timeout(2000)
        await page.pdf(
            path=OUT,
            width=a4.W,
            height=a4.H,
            landscape=False,
            print_background=True,
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
        )
        await browser.close()
        size = os.path.getsize(OUT)
        print(f"Done -> {OUT}  ({size // 1024} KB)")


if __name__ == "__main__":
    asyncio.run(main())
