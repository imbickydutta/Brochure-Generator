#!/usr/bin/env python3
"""South Africa A4 v2 — Light "Golden Savanna" theme.
Thin wrapper around generate_southafrica_a4.py.
Injects a light-theme CSS block that overrides the dark mahogany palette:
  - Info pages: warm ivory #F5EDDF with dark text
  - Day cards: cream semi-transparent with dark body text
  - Cover: no gradient, dark forest-green + amber ink text
  - Intro: ivory body, amber ornaments, dark quote/paragraph
All itinerary content is identical to v1.
"""
import asyncio, os
from pathlib import Path
from playwright.async_api import async_playwright
import generate_southafrica_a4 as sa4
import generate_kenya_a4 as ka4

BASE = "/Users/bickydutta/Brochure Generator"
OUT  = f"{BASE}/output/southafrica/South_Africa_A4_v2.pdf"
TMP  = "/private/tmp/southafrica_a4_v2.html"
W, H = ka4.W, ka4.H

# ─── Light theme overrides ────────────────────────────────────────────────────
#   #F5EDDF  Warm Ivory     — page/info background
#   #1B4332  Deep Forest    — headings, dark accents (Cape Winelands green)
#   #B45309  Warm Amber     — secondary accents, bullets (savanna/sunset)
#   #5C3507  Dark Amber     — cover title, dates (aged safari leather)
#   rgba(30,20,5,…)  Near-black warm  — body text
LIGHT_CSS = """

/* ══════════════════════════════════════════════════════
   COVER — no gradient, dark ink text, bigger sizes
   ══════════════════════════════════════════════════════ */
.cv-grad { background: transparent !important; }

/* Frame borders: deep forest green */
.cv-f1 { border-color: rgba(27,67,50,0.45) !important; }
.cv-f2 { border-color: rgba(27,67,50,0.20) !important; }
.cv-f1::before, .cv-f1::after { border-color: rgba(27,67,50,0.68) !important; }

/* Brand: "Bidesh & Beyond" */
.cv-brand {
  color: #1B4332 !important;
  font-size: 17pt !important;
  letter-spacing: .38em !important;
}

/* Pre-title: "Durga Puja Special 2026" */
.cv-pre {
  color: #5C3507 !important;
  font-size: 15pt !important;
  letter-spacing: .26em !important;
}

/* Main title: "SOUTH AFRICA" */
.cv-title {
  color: #F5EFE6 !important;
  font-size: 48pt !important;
  letter-spacing: .08em !important;
  text-shadow: none !important;
}

/* Sub: "Safaris, Winelands & the Cape" */
.cv-sub {
  color: #5C3507 !important;
  font-size: 14pt !important;
}

/* Rule */
.cv-rule { background: linear-gradient(to right, transparent, rgba(27,67,50,0.55), transparent) !important; }

/* Destination string */
.cv-dest {
  color: #1B4332 !important;
  font-size: 10.5pt !important;
  letter-spacing: .14em !important;
  text-shadow: none !important;
}

/* Dates */
.cv-dates {
  color: #5C3507 !important;
  font-size: 15pt !important;
  letter-spacing: .18em !important;
}

/* Host line */
.cv-host {
  color: #1B4332 !important;
  font-size: 18pt !important;
}

/* ══════════════════════════════════════════════════════
   DAY PAGES — light cream card, dark text inside
   ══════════════════════════════════════════════════════ */

/* Day page fallback background (shows if image missing) */
.page.day  { background: #C8A870 !important; }
.d-bg      { background-color: #C8A870 !important; }

/* Day number: keep classic gold */
.d-num {
  color: #D4AF37 !important;
  -webkit-text-fill-color: #D4AF37 !important;
  text-shadow: 2px 2px 0 rgba(0,0,0,0.65), -1px -1px 0 rgba(0,0,0,0.35) !important;
}

/* Date label: white on dark pill */
.d-lbl {
  color: rgba(255,255,255,0.95) !important;
}

/* Title: white on photo background */
.d-title {
  color: #FFFFFF !important;
  text-shadow: 1px 1px 0 rgba(0,0,0,0.55), -1px -1px 0 rgba(0,0,0,0.25) !important;
}

/* Card: keep dark mahogany from v1 — white text on photos stays readable */
/* (No override — v1 EXTRA_CSS dark card rules apply) */

/* Bottom brand line: white on photo */
.d-brd { color: rgba(255,255,255,0.65) !important;
         text-shadow: 1px 1px 0 rgba(0,0,0,0.40) !important; }

/* ══════════════════════════════════════════════════════
   INTRO PAGE — ivory background, dark text
   ══════════════════════════════════════════════════════ */
.intro { background: #F5EDDF !important; }

/* Image overlay: removed — let the helicopter photo speak for itself */
.in-img-ov { background: transparent !important; }

/* Ornament: amber */
.in-orn-l { background: linear-gradient(to right, transparent, #B45309) !important; }
.in-orn-r { background: linear-gradient(to left,  transparent, #B45309) !important; }
.in-orn-d { background: #B45309 !important; }
.in-orn   { margin-bottom: 3mm !important; }

/* Label + text: dark on ivory */
.in-lbl { color: #1B4332 !important; margin-bottom: 4mm !important; }
.in-q   { color: rgba(30,20,5,0.90) !important; font-size: 20pt !important; margin-bottom: 5mm !important; }
.in-p   { color: rgba(30,20,5,0.78) !important; font-size: 16pt !important; }

/* Stats: amber numbers, muted dark labels, green borders */
.in-stat   { border-color: rgba(27,67,50,0.22) !important; }
.in-stat-n { color: #B45309 !important; }
.in-stat-l { color: rgba(30,20,5,0.75) !important; }

/* Image caption label: stays white — it sits on the photo */
.in-img-lbl {
  color: rgba(255,255,255,0.92) !important;
  text-shadow: 1px 1px 0 rgba(0,0,0,0.55), -1px -1px 0 rgba(0,0,0,0.28) !important;
}

/* ══════════════════════════════════════════════════════
   INFO PAGES — ivory background, dark typography
   ══════════════════════════════════════════════════════ */
.pricing { background: #F5EDDF !important; }
.inc     { background: #F5EDDF !important; }
.canc    { background: #F5EDDF !important; }
.notes   { background: #F5EDDF !important; }

/* Pricing page */
.pr-pg-title { color: #1B4332 !important; }
.pr-pg-rule  { background: linear-gradient(to right, rgba(180,83,9,0.55), transparent) !important; }
.pr-sec      { border-bottom-color: rgba(27,67,50,0.18) !important; }
.pr-sec-lbl  { color: #1B4332 !important; }
.pr-sec-txt  { color: rgba(30,20,5,0.88) !important; }

/* Cancellation page */
.canc-h, .canc-sub { color: #1B4332 !important; }
.canc-rule { background: linear-gradient(to right, transparent, rgba(180,83,9,0.55), transparent) !important; }

/* Section headings */
.inc-h, .notes-h { color: #1B4332 !important; }
.inc-sub          { color: #1C1005 !important; }

/* Rule below sub-heading */
.inc-rule { background: linear-gradient(to right, transparent, rgba(180,83,9,0.55), transparent) !important; }

/* Column title divider */
.inc-col-t {
  color: #1B4332 !important;
  border-bottom-color: rgba(27,67,50,0.28) !important;
}

/* Inclusion star bullet */
.it { color: #B45309 !important; }

/* List items: dark warm text */
.inc-list { gap: 3mm !important; }
.inc-list li { font-size: 14pt !important; color: rgba(30,20,5,0.88) !important; }

/* Exclusion dash */
.ix { color: #B45309 !important; }

/* Notes list items */
.nl li {
  border-left-color: rgba(27,67,50,0.35) !important;
  background: rgba(27,67,50,0.05) !important;
}
.nl li strong { color: #1B4332 !important; }
.nl li p      { color: rgba(30,20,5,0.82) !important; }

/* Contact box */
.ct   { border-color: rgba(27,67,50,0.35) !important; }
.ct-l { color: #1B4332 !important; }
.ct-n { color: rgba(30,20,5,0.90) !important; }
.ct-s { color: rgba(30,20,5,0.50) !important; }

/* ══════════════════════════════════════════════════════
   FOOTER — keep dark green; anchors the light pages
   ══════════════════════════════════════════════════════ */
.v2-footer { background: rgba(27,67,50,0.97) !important; border-top-color: rgba(180,83,9,0.55) !important; }
"""


def build():
    html = sa4.build()
    return html.replace("</head>", f"<style>{LIGHT_CSS}</style></head>", 1)


async def main():
    print("Building South Africa A4 v2 (light theme) HTML…")
    html = build()
    Path(TMP).write_text(html, encoding="utf-8")
    print("Rendering PDF…")
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page   = await browser.new_page(viewport={"width": 794, "height": 1123})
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
