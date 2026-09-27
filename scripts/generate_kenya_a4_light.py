#!/usr/bin/env python3
"""Kenya Safari Brochure — A4 Light v2.
Day pages: negligible dark gradient at bottom only — photos pop fully.
Text pages: warm parchment (ivory) backgrounds, dark text, gold accents.
Every page: visible footer with brand name + phone number.
"""
import asyncio, os
from pathlib import Path
from playwright.async_api import async_playwright
import generate_kenya_pdf as g

OUT  = "/Users/bickydutta/Brochure Generator/Kenya_A4_Light.pdf"
TMP  = "/private/tmp/kenya_a4_light.html"
FNTS = g.FNTS
W, H = "210mm", "297mm"

# ── Footer injected into every page ──────────────────────────────────────────
FOOTER = (
    '<div class="pg-footer">'
    '<span class="pg-footer-brand">Bidesh &amp; Beyond</span>'
    '<span class="pg-footer-phone">+91 70037 99172</span>'
    '</div>'
)

def with_footer(html):
    """Insert footer before the closing </div> of the outermost .page div."""
    idx = html.rfind('</div>')
    return html[:idx] + FOOTER + html[idx:]


CSS = f"""
@import url('file://{FNTS}/fonts.css');

*, *::before, *::after {{
  box-sizing:border-box; margin:0; padding:0;
  -webkit-print-color-adjust:exact !important;
  print-color-adjust:exact !important;
}}
@page {{ size:{W} {H} portrait; margin:0; }}
html, body {{ width:{W}; background:#F0E8D4; font-family:'EB Garamond',serif; }}

.page {{
  width:{W}; height:{H};
  position:relative; overflow:hidden;
  page-break-after:always; page-break-inside:avoid;
}}
.last {{ page-break-after:auto; }}

/* ── Footer (all pages) ── */
.pg-footer {{
  position:absolute; bottom:0; left:0; right:0; height:9mm; z-index:30;
  display:flex; align-items:center; justify-content:space-between;
  padding:0 12mm;
  background:rgba(20,12,4,0.86);
  border-top:.5px solid rgba(155,123,26,0.50);
}}
.pg-footer-brand {{
  font-family:'Cinzel',serif; font-size:6.5pt; letter-spacing:.32em;
  color:rgba(212,175,55,0.90); text-transform:uppercase;
}}
.pg-footer-phone {{
  font-family:'Manrope',sans-serif; font-size:8.5pt; font-weight:700;
  letter-spacing:.06em; color:rgba(255,255,255,0.94);
}}

/* ── Watermark logo ── */
.pg-logo {{
  position:absolute; top:5mm; right:5mm; z-index:20;
  width:12mm; height:12mm; object-fit:contain; opacity:0.32;
}}

/* ══════════════════════════════════════════════════════════
   COVER — lighter overlay, full lion + vibrant sky visible
   ══════════════════════════════════════════════════════════ */
.cv-bg   {{ position:absolute; inset:0; }}
.cv-grad {{
  position:absolute; inset:0;
  background:linear-gradient(to bottom,
    rgba(5,3,0,0.70)  0%,
    rgba(5,3,0,0.55) 14%,
    rgba(5,3,0,0.24) 30%,
    rgba(5,3,0,0.05) 44%,
    rgba(5,3,0,0.00) 54%,
    rgba(5,3,0,0.00) 100%);
}}
.cv-f1 {{ position:absolute; inset:6mm;  border:.6px solid rgba(255,215,80,.55); }}
.cv-f2 {{ position:absolute; inset:9mm;  border:.3px solid rgba(255,215,80,.28); }}
.cv-f1::before,.cv-f1::after {{
  content:''; position:absolute; border-color:rgba(255,215,80,.88); border-style:solid;
}}
.cv-f1::before {{ top:-1.5px;left:-1.5px; width:10mm;height:10mm; border-width:1.5px 0 0 1.5px; }}
.cv-f1::after  {{ bottom:-1.5px;right:-1.5px; width:10mm;height:10mm; border-width:0 1.5px 1.5px 0; }}
.cv-cnt {{
  position:absolute; inset:0; z-index:10;
  display:flex; flex-direction:column; align-items:center;
  justify-content:flex-start; padding:14mm 16mm 0; text-align:center;
}}
.cv-logo-tr {{ position:absolute; top:14mm; right:14mm; z-index:20; width:26mm; height:26mm; object-fit:contain; opacity:1.0; }}
.cv-brand  {{ font-family:'Cinzel',serif; font-size:9pt; letter-spacing:.55em; color:rgba(255,240,150,.92); text-transform:uppercase; margin-bottom:4mm; }}
.cv-pre    {{ font-family:'Cinzel',serif; font-size:8pt; letter-spacing:.35em; color:rgba(255,235,140,.72); text-transform:uppercase; margin-bottom:3.5mm; }}
.cv-title  {{ font-family:'Cinzel Decorative',serif; font-size:52pt; font-weight:900; color:#FFFFFF; letter-spacing:.06em; line-height:1; margin-bottom:3mm; text-shadow:0 2px 18px rgba(0,0,0,.18); }}
.cv-sub    {{ font-family:'Cinzel',serif; font-size:12pt; letter-spacing:.18em; color:#FFE566; text-transform:uppercase; margin-bottom:6mm; }}
.cv-rule   {{ width:40mm; height:.5px; background:linear-gradient(to right,transparent,rgba(255,220,80,.88),transparent); margin:0 auto 6mm; }}
.cv-dest   {{ font-family:'Cinzel',serif; font-size:8pt; letter-spacing:.38em; color:rgba(255,248,225,.92); text-transform:uppercase; text-shadow:0 1px 6px rgba(0,0,0,.55); margin-bottom:6mm; }}
.cv-dates  {{ font-family:'Manrope',sans-serif; font-size:10.5pt; letter-spacing:.22em; color:#FFFFFF; text-transform:uppercase; margin-bottom:3.5mm; }}
.cv-host   {{ font-family:'Manrope',sans-serif; font-size:9.5pt; font-weight:300; font-style:italic; color:rgba(255,235,150,.88); }}
.cv-mid {{ display:none; }}

/* ══════════════════════════════════════════════════════════
   INTRO — photo fades into warm parchment body
   ══════════════════════════════════════════════════════════ */
.intro {{ display:flex; flex-direction:column; background:#F0E8D4; }}
.in-img  {{ height:128mm; flex-shrink:0; position:relative; }}
.in-img-ov {{ position:absolute; inset:0; background:linear-gradient(to bottom,
  rgba(240,232,212,0)    0%,
  rgba(240,232,212,0.60) 70%,
  rgba(240,232,212,1.00) 100%); }}
.in-img-lbl {{ position:absolute; bottom:6mm; left:0; right:0; text-align:center;
  font-family:'Cinzel',serif; font-size:7pt; letter-spacing:.45em;
  color:#7A5C10; text-transform:uppercase; }}
.in-body {{ flex:1; padding:7mm 14mm 18mm; display:flex; flex-direction:column; justify-content:space-between; }}
.in-orn {{ display:flex; align-items:center; gap:4mm; margin-bottom:5mm; }}
.in-orn-l {{ flex:1; height:.5px; background:linear-gradient(to right,transparent,#9B7B1A); }}
.in-orn-r {{ flex:1; height:.5px; background:linear-gradient(to left,transparent,#9B7B1A); }}
.in-orn-d {{ width:5px; height:5px; background:#9B7B1A; transform:rotate(45deg); flex-shrink:0; }}
.in-lbl {{ font-family:'Cinzel',serif; font-size:13pt; letter-spacing:.40em; color:#9B7B1A; text-transform:uppercase; text-align:center; margin-bottom:5mm; }}
.in-q   {{ font-family:'EB Garamond',serif; font-size:23pt; font-weight:400; font-style:italic; color:#1A1208; line-height:1.65; text-align:center; margin-bottom:6mm; }}
.in-p   {{ font-family:'EB Garamond',serif; font-size:17pt; font-weight:400; color:#3A2C14; line-height:1.78; text-align:center; }}
.in-stats {{ display:flex; padding-top:0; }}
.in-stat  {{ flex:1; text-align:center; padding:5mm 2mm; border:.5px solid rgba(130,95,20,.30); background:#E8D9BE; }}
.in-stat+.in-stat {{ border-left:none; }}
.in-stat-n {{ font-family:'Cinzel Decorative',serif; font-size:24pt; font-weight:700; color:#8A6210; line-height:1; margin-bottom:2.5mm; }}
.in-stat-l {{ font-family:'Manrope',sans-serif; font-size:10pt; letter-spacing:.10em; color:#5A4222; text-transform:uppercase; line-height:1.5; }}

/* ══════════════════════════════════════════════════════════
   DAY PAGES — Magazine 2-zone layout, no dark overlays
   ① Photo: full-width top strip (52%) — pure, zero overlay
   ② Cream zone: full-width bottom (48%)
      Left: large "DAY / 03" number in warm brown
      Right: day title in dark serif
      Below: thin rule → date label → body text → activities
   ══════════════════════════════════════════════════════════ */
.day {{ background:#F2EAD6; }}
.day::after {{ display:none; }}

/* Full-width photo, top 52% only — not cropped, no overlay */
.d-bg {{
  position:absolute; top:0; left:0; right:0; height:52%;
  background-size:cover !important; background-position:center 30% !important;
}}
.d-grad {{ display:none; }}

.day .pg-logo {{ top:5mm; right:5mm; opacity:0.38; }}

.d-cnt {{
  position:absolute; top:0; bottom:9mm; left:0; right:0;
  z-index:5;
}}

/* Thin warm rule at the photo / cream boundary */
.d-cnt::before {{
  content:''; position:absolute;
  top:52%; left:0; right:0; height:.5px;
  background:rgba(123,92,62,0.18); z-index:1;
}}

/* Large day number — left anchor of the cream zone */
.d-num-row {{
  position:absolute;
  top:calc(52% + 5mm); left:12mm; width:52mm;
  display:flex; flex-direction:column; align-items:flex-start;
}}
.d-num {{
  font-family:'Cinzel',serif; font-weight:700; font-size:80pt;
  line-height:0.85; color:#7B5C3E;
  background:transparent; text-shadow:none;
}}
.d-num::before {{
  content:'DAY';
  display:block; font-family:'Cinzel',serif;
  font-size:8pt; font-weight:400; letter-spacing:.55em;
  color:#9A7550; margin-bottom:1.5mm;
}}
.d-gold-rule {{ display:none; }}

/* Day title — right portion of the cream zone header */
.d-title {{
  position:absolute;
  top:calc(52% + 13mm); left:68mm; right:12mm;
  font-family:'Cinzel Decorative',serif; font-size:20pt; font-weight:700;
  color:#2E1A08; line-height:1.25; text-transform:uppercase;
  text-shadow:none; margin:0;
}}

/* Date / route label */
.d-lbl {{
  position:absolute;
  top:calc(52% + 44mm); left:12mm; right:12mm;
  font-family:'Cinzel',serif; font-size:8pt; letter-spacing:.22em;
  color:#9A7550; text-transform:uppercase;
  background:transparent; text-shadow:none;
  padding-bottom:3mm;
  border-bottom:.5px solid rgba(123,92,62,0.20);
}}

/* Body text + activities */
.d-card {{
  position:absolute;
  top:calc(52% + 54mm); bottom:3mm;
  left:12mm; right:12mm;
  background:transparent; border:none; padding:0; overflow:hidden;
}}
.d-body {{
  font-family:'EB Garamond',serif; font-size:13pt;
  color:#2A1E08; line-height:1.65; margin-bottom:3mm;
}}
.d-body-only {{ margin-bottom:0; }}
.d-acts {{ list-style:none; display:flex; flex-direction:column; gap:2.5mm; }}
.d-acts li {{
  display:flex; align-items:flex-start; gap:3mm;
  font-family:'EB Garamond',serif; font-size:13pt;
  color:#3A2C10; line-height:1.50;
}}
.d-dot {{ color:#7B5C3E; flex-shrink:0; font-size:13pt; margin-top:-.2mm; }}
.d-acts li b {{
  color:#1A1208; font-weight:700;
  font-family:'Cinzel',serif; font-size:11.5pt; letter-spacing:.04em;
}}
.d-brd {{ display:none; }}

/* ══════════════════════════════════════════════════════════
   TEXT PAGES — warm parchment, not white
   Thin gold accent at top; dark warm text throughout.
   ══════════════════════════════════════════════════════════ */

/* Gold stripe at top of every text page */
.pricing::before, .inc::before, .notes::before {{
  content:'';
  position:absolute; top:0; left:0; right:0; height:2.5mm; z-index:5;
  background:linear-gradient(to right, #6B4C10, #C4A030, #6B4C10);
}}

/* ── Trip Price & Booking Details ── */
.pricing {{ background:linear-gradient(150deg,#F5EDD8 0%,#E8D9BE 100%);
  display:flex; flex-direction:column; justify-content:center;
  padding:14mm 16mm; position:relative; }}
.pr-wm  {{ position:absolute; inset:0; opacity:.04; background-size:cover !important; filter:grayscale(60%); }}
.pr-cnt {{ position:relative; z-index:1; width:100%; }}
.pr-pg-title {{ font-family:'Cinzel Decorative',serif; font-size:19pt; font-weight:700;
  color:#1A1208; margin-bottom:3mm; }}
.pr-pg-rule {{ width:100%; height:.5px;
  background:linear-gradient(to right,rgba(130,95,20,.70),transparent); margin-bottom:6mm; }}
.pr-sections {{ display:flex; flex-direction:column; width:100%; }}
.pr-sec {{ padding:5mm 0; border-bottom:.5px solid rgba(130,95,20,.22); }}
.pr-sec:last-child {{ border-bottom:none; padding-bottom:0; }}
.pr-sec-lbl {{ font-family:'Cinzel',serif; font-size:9pt; font-weight:700;
  letter-spacing:.14em; color:#7A5C10; text-transform:uppercase; margin-bottom:2mm; }}
.pr-sec-txt {{ font-family:'EB Garamond',serif; font-size:14.5pt;
  color:#3A2C14; line-height:1.58; }}

/* ── Inclusions / Exclusions ── */
.inc {{ background:linear-gradient(150deg,#F0E9D5 0%,#E2D5BC 100%);
  padding:12mm 13mm 18mm; display:flex; flex-direction:column; position:relative; }}
.inc-h   {{ font-family:'Cinzel',serif; font-size:10pt; letter-spacing:.45em;
  color:#7A5C10; text-transform:uppercase; text-align:center; margin-bottom:3mm; margin-top:3mm; }}
.inc-sub {{ font-family:'Cinzel Decorative',serif; font-size:25pt; font-weight:700;
  color:#1A1208; text-align:center; margin-bottom:4mm; }}
.inc-rule {{ width:30mm; height:.5px; background:linear-gradient(to right,transparent,rgba(130,95,20,.60),transparent); margin:0 auto 7mm; }}
.inc-col-t {{ font-family:'Cinzel',serif; font-size:10.5pt; letter-spacing:.22em;
  color:#7A5C10; text-transform:uppercase; padding-bottom:3.5mm; margin-bottom:5mm;
  border-bottom:.5px solid rgba(130,95,20,.30); }}
.inc-list {{ list-style:none; display:flex; flex-direction:column; gap:7mm; flex:1; }}
.inc-list li {{ display:flex; gap:4mm; align-items:flex-start;
  font-family:'EB Garamond',serif; font-size:17.5pt; color:#3A2C14; line-height:1.55; }}
.it {{ color:#7A5C10; flex-shrink:0; font-size:17.5pt; margin-top:.5mm; }}
.ix {{ color:#8B2020; flex-shrink:0; font-size:18pt; margin-top:.3mm; line-height:1; font-weight:700; }}

/* ── Cancellation ── */
.canc {{ background:linear-gradient(150deg,#F0E9D5 0%,#E2D5BC 100%);
  padding:12mm 13mm 18mm; display:flex; flex-direction:column; position:relative; }}
.canc-h   {{ font-family:'Cinzel',serif; font-size:10pt; letter-spacing:.45em;
  color:#7A5C10; text-transform:uppercase; text-align:center; margin-bottom:3mm; margin-top:3mm; }}
.canc-sub {{ font-family:'Cinzel Decorative',serif; font-size:24pt; font-weight:700;
  color:#1A1208; text-align:center; margin-bottom:3mm; }}
.canc-rule {{ width:30mm; height:.5px; background:linear-gradient(to right,transparent,rgba(130,95,20,.60),transparent); margin:0 auto 6mm; }}
.canc-note {{ font-family:'EB Garamond',serif; font-size:15pt; color:#5A4222;
  line-height:1.68; text-align:center; margin-bottom:8mm; }}
.canc-tiers {{ display:flex; flex-direction:column; gap:6mm; flex:1; justify-content:flex-start; }}
.canc-tier  {{ padding:9mm 10mm; border-left:3px solid; }}
.canc-tier.green {{ border-color:rgba(34,140,74,.88); background:#E8F5EC; }}
.canc-tier.gold  {{ border-color:rgba(130,95,20,.88); background:#F0E6CC; }}
.canc-tier.red   {{ border-color:rgba(160,42,30,.75); background:#F5E8E6; }}
.canc-tier-hd {{ display:flex; align-items:center; gap:3mm; margin-bottom:3mm; }}
.canc-icon {{ font-size:16pt; flex-shrink:0; line-height:1; }}
.canc-icon.green {{ color:rgba(34,140,74,.95); }}
.canc-icon.gold  {{ color:#8A6210; }}
.canc-icon.red   {{ color:rgba(160,42,30,.95); }}
.canc-window {{ font-family:'Manrope',sans-serif; font-size:13pt; font-weight:600; color:#1A1208; }}
.canc-refund {{ font-family:'Cinzel',serif; font-size:22pt; font-weight:700;
  color:#1A1208; line-height:1.3; margin-bottom:2.5mm; }}
.canc-desc   {{ font-family:'EB Garamond',serif; font-size:15pt; color:#3A2C14; line-height:1.60; }}

/* ── Notes pages ── */
.notes {{ background:linear-gradient(150deg,#F0E9D5 0%,#E2D5BC 100%);
  padding:12mm 12mm 20mm; display:flex; flex-direction:column; position:relative; }}
.notes-h {{ font-family:'Cinzel',serif; font-size:12pt; letter-spacing:.45em;
  color:#7A5C10; text-transform:uppercase; text-align:center; margin-bottom:7mm; margin-top:3mm; }}
.nl {{ list-style:none; display:flex; flex-direction:column; gap:5mm; flex:1; }}
.nl li {{ padding:6mm 8mm; border-left:2px solid rgba(130,95,20,.45); background:#E4D5B8; }}
.nl li strong {{ display:block; margin-bottom:2.5mm; font-family:'Manrope',sans-serif;
  font-size:13pt; font-weight:600; color:#1A1208; letter-spacing:.04em; }}
.nl li p {{ font-family:'EB Garamond',serif; font-size:15pt; color:#3A2C14; line-height:1.68; }}
.ct {{ border:.5px solid rgba(130,95,20,.40); padding:6mm; text-align:center; margin-top:6mm; background:#DFD0B0; }}
.ct-l {{ font-family:'Cinzel',serif; font-size:10pt; letter-spacing:.40em;
  color:#7A5C10; text-transform:uppercase; margin-bottom:3mm; }}
.ct-n {{ font-family:'Cinzel',serif; font-size:28pt; font-weight:700;
  color:#1A1208; letter-spacing:.03em; margin-bottom:2mm; }}
.ct-s {{ font-family:'Manrope',sans-serif; font-size:9pt; letter-spacing:.18em;
  color:#5A4222; text-transform:uppercase; }}
"""


def build():
    pages = [
        with_footer(g.cover()),
        with_footer(g.intro()),
    ]
    for row in g.DAYS:
        pages.append(with_footer(g.day_page(*row)))
    pages += [
        with_footer(g.pricing()),
        with_footer(g.inclusions()),
        with_footer(g.exclusions()),
        with_footer(g.safari_notes()),
        with_footer(g.notes()),
    ]
    html = f"""<!DOCTYPE html><html lang="en"><head>
<meta charset="utf-8">
<title>Kenya Safari 2025 &mdash; A4 Light</title>
<style>{CSS}</style>
</head><body>{"".join(pages)}</body></html>"""
    # Replace arrow entity with a separator that stays within Cinzel font
    # &rarr; (→) falls back to system font and renders with dark patches
    html = html.replace('&rarr;', '&#x203A;')   # › single right angle quote
    return html


async def main():
    Path(TMP).write_text(build(), encoding="utf-8")
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 794, "height": 1123})
        await page.emulate_media(media="print")
        await page.goto(f"file://{TMP}", wait_until="domcontentloaded")
        await page.wait_for_timeout(500)
        await page.pdf(path=OUT, width=W, height=H,
                       landscape=False, print_background=True,
                       margin={"top":"0","right":"0","bottom":"0","left":"0"})
        await browser.close()
        size = os.path.getsize(OUT)
        print(f"Done → {OUT}  ({size//1024} KB)")


if __name__ == "__main__":
    asyncio.run(main())
