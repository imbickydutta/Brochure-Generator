#!/usr/bin/env python3
"""Kenya Safari Brochure — A4 v2.
Identical to Kenya_A4.pdf (generate_kenya_a4.py) — same layout, same typography,
same everything — except the dark gradient overlay on day page photos is removed
so the photos show through vibrant and unobscured.

Original Kenya_A4.pdf and generate_kenya_a4.py are NOT modified.
"""
import asyncio, os
from pathlib import Path
from playwright.async_api import async_playwright
import generate_kenya_a4 as a4

OUT = "/Users/bickydutta/Brochure Generator/Kenya_A4_v2.pdf"
TMP = "/private/tmp/kenya_a4_v2.html"


def build():
    html = a4.build()
    # CSS overrides: remove gradient, make day text readable without it.
    override = """<style>
.d-grad { display:none !important; }

/* Remove cancellation page — policy is now stated on the investment page */
.page.canc { display:none !important; }

/* New pricing page classes — dark gold theme (A4 CSS doesn't define these) */
.pricing { padding:14mm 16mm !important; justify-content:center !important;
  align-items:stretch !important; }
.pr-pg-title { font-family:'Cinzel Decorative',serif; font-size:19pt; font-weight:700;
  color:#F5EFE6; margin-bottom:3mm; }
.pr-pg-rule { width:100%; height:.5px;
  background:linear-gradient(to right,rgba(212,175,55,.70),transparent); margin-bottom:6mm; }
.pr-sections { display:flex; flex-direction:column; width:100%; }
.pr-sec { padding:5mm 0; border-bottom:.5px solid rgba(212,175,55,.18); }
.pr-sec:last-child { border-bottom:none; padding-bottom:0; }
.pr-sec-lbl { font-family:'Cinzel',serif; font-size:9pt; font-weight:700;
  letter-spacing:.14em; color:#D4AF37; text-transform:uppercase; margin-bottom:2mm; }
.pr-sec-txt { font-family:'EB Garamond',serif; font-size:14.5pt;
  color:rgba(232,220,196,.82); line-height:1.58; }

/* Notes (last) page — tighten spacing so booking box doesn't clip at bottom */
.notes { padding:10mm 14mm !important; }
.notes .notes-h { margin-bottom:7mm !important; }
.nl { gap:3.5mm !important; }
.nl li { padding:4mm 7mm !important; }
.ct { margin-top:5mm !important; }

/* Cover logo — bigger and more visible */
.cv-logo-tr { width:24mm !important; height:24mm !important; opacity:1.0 !important; }

/* Day number: solid gold with shadow */
.d-num { color:rgba(212,175,55,0.92) !important;
         text-shadow:0 2px 12px rgba(0,0,0,0.70), 0 0 30px rgba(0,0,0,0.40) !important; }

/* Date label: switch to Cinzel so arrow glyph renders cleanly */
.d-lbl { font-family:'Cinzel',serif !important; color:#FFD966 !important;
         text-shadow:1px 1px 0 rgba(0,0,0,0.40), -1px -1px 0 rgba(0,0,0,0.25) !important; }

/* Title: zero-blur multi-directional — kept light so it blends like the day number glow */
.d-title { color:#FFFFFF !important;
           text-shadow:
             2px  2px 0 rgba(0,0,0,0.38),
            -1px -1px 0 rgba(0,0,0,0.25),
             2px -1px 0 rgba(0,0,0,0.20),
            -1px  2px 0 rgba(0,0,0,0.20) !important; }

/* Footer — fixed position repeats on every PDF page */
.v2-footer {
  position:fixed; bottom:0; left:0; right:0; height:9mm; z-index:200;
  display:flex; align-items:center; justify-content:space-between;
  padding:0 12mm;
  background:rgba(14,8,2,0.92);
  border-top:.5px solid rgba(155,123,26,0.45);
}
.v2-ft-brand {
  font-family:'Cinzel',serif; font-size:6.5pt; letter-spacing:.32em;
  color:rgba(212,175,55,0.88); text-transform:uppercase;
}
.v2-ft-phones {
  font-family:'Manrope',sans-serif; font-size:8pt; font-weight:600;
  letter-spacing:.04em; color:rgba(255,255,255,0.92);
  display:flex; align-items:center; gap:3mm;
}
.v2-ft-sep { color:rgba(212,175,55,0.45); }
.v2-ft-wa  { color:rgba(212,175,55,0.72); font-size:7pt; font-weight:400; }
</style>"""
    footer_html = (
        '<div class="v2-footer">'
        '<span class="v2-ft-brand">Bidesh &amp; Beyond</span>'
        '<span class="v2-ft-phones">'
        '+917001347896'
        '<span class="v2-ft-sep">&nbsp;&middot;&nbsp;</span>'
        '+84 38 215 4314&nbsp;<span class="v2-ft-wa">(WhatsApp)</span>'
        '</span>'
        '</div>'
    )
    html = html.replace("</head>", override + "</head>", 1)
    html = html.replace("</body>", footer_html + "</body>", 1)
    # Swap logo to v3
    IMGS = "/Users/bickydutta/Brochure Generator/images/kenya"
    html = html.replace(f"file://{IMGS}/logo.jpg", f"file://{IMGS}/logov3_nobg.png")
    # Fix arrow character — &rarr; falls back to system font with dark rectangle artifact
    html = html.replace('&rarr;', '&#x203A;')
    return html


async def main():
    Path(TMP).write_text(build(), encoding="utf-8")
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 794, "height": 1123})
        await page.emulate_media(media="print")
        await page.goto(f"file://{TMP}", wait_until="domcontentloaded")
        await page.wait_for_timeout(500)
        await page.pdf(path=OUT, width=a4.W, height=a4.H,
                       landscape=False, print_background=True,
                       margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        await browser.close()
        size = os.path.getsize(OUT)
        print(f"Done → {OUT}  ({size // 1024} KB)")


if __name__ == "__main__":
    asyncio.run(main())
