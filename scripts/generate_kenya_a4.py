#!/usr/bin/env python3
"""Kenya Safari Brochure — A4 portrait (210×297mm).
Shares all content & page-builder HTML with generate_kenya_pdf.py.
Only the CSS (sizes, spacing, proportions) is overridden for A4 print/desktop.
"""
import asyncio, os
from pathlib import Path
from playwright.async_api import async_playwright
import generate_kenya_pdf as g

OUT  = "/Users/bickydutta/Brochure Generator/Kenya_A4.pdf"
TMP  = "/private/tmp/kenya_a4.html"
FNTS = g.FNTS
W, H = "210mm", "297mm"

CSS = f"""
@import url('file://{FNTS}/fonts.css');

*, *::before, *::after {{
  box-sizing:border-box; margin:0; padding:0;
  -webkit-print-color-adjust:exact !important;
  print-color-adjust:exact !important;
}}
@page {{ size:{W} {H} portrait; margin:0; }}
html, body {{ width:{W}; background:#1A1A1A; font-family:'EB Garamond',serif; }}

.page {{
  width:{W}; height:{H};
  position:relative; overflow:hidden;
  page-break-after:always; page-break-inside:avoid;
}}
.last {{ page-break-after:auto; }}

/* ── Shared watermark logo ── */
.pg-logo {{
  position:absolute; top:5mm; right:5mm; z-index:20;
  width:12mm; height:12mm; object-fit:contain; opacity:0.28;
}}

/* ── Cover ── */
.cv-bg   {{ position:absolute; inset:0; }}
.cv-grad {{
  position:absolute; inset:0;
  background:linear-gradient(to bottom,
    rgba(5,3,0,0.90)  0%,
    rgba(5,3,0,0.82) 14%,
    rgba(5,3,0,0.52) 30%,
    rgba(5,3,0,0.18) 44%,
    rgba(5,3,0,0.04) 55%,
    rgba(5,3,0,0.00) 65%,
    rgba(5,3,0,0.00) 100%);
}}
.cv-f1 {{ position:absolute; inset:6mm;  border:.6px solid rgba(212,175,55,.40); }}
.cv-f2 {{ position:absolute; inset:9mm;  border:.3px solid rgba(212,175,55,.18); }}
.cv-f1::before,.cv-f1::after {{
  content:''; position:absolute;
  border-color:rgba(212,175,55,.75); border-style:solid;
}}
.cv-f1::before {{ top:-1.5px;left:-1.5px; width:10mm;height:10mm; border-width:1.5px 0 0 1.5px; }}
.cv-f1::after  {{ bottom:-1.5px;right:-1.5px; width:10mm;height:10mm; border-width:0 1.5px 1.5px 0; }}
.cv-cnt {{
  position:absolute; inset:0; z-index:10;
  display:flex; flex-direction:column; align-items:center;
  justify-content:flex-start; padding:15mm 16mm 0; text-align:center;
}}
.cv-logo-tr {{ position:absolute; top:14mm; right:14mm; z-index:20; width:18mm; height:18mm; object-fit:contain; opacity:0.85; }}
.cv-brand  {{ font-family:'Cinzel',serif; font-size:9pt; letter-spacing:.55em; color:rgba(212,175,55,.82); text-transform:uppercase; margin-bottom:4mm; }}
.cv-pre    {{ font-family:'Cinzel',serif; font-size:8pt; letter-spacing:.35em; color:rgba(212,175,55,.60); text-transform:uppercase; margin-bottom:3.5mm; }}
.cv-title  {{ font-family:'Cinzel Decorative',serif; font-size:52pt; font-weight:900; color:#F5EFE6; letter-spacing:.06em; line-height:1; margin-bottom:3mm; }}
.cv-sub    {{ font-family:'Cinzel',serif; font-size:12pt; letter-spacing:.18em; color:#D4AF37; text-transform:uppercase; margin-bottom:6mm; }}
.cv-rule   {{ width:40mm; height:.5px; background:linear-gradient(to right,transparent,rgba(212,175,55,.7),transparent); margin:0 auto 6mm; }}
.cv-dest   {{ font-family:'Cinzel',serif; font-size:8pt; letter-spacing:.38em; color:rgba(240,228,205,.82); text-transform:uppercase; text-shadow:0 1px 6px rgba(0,0,0,.85); margin-bottom:6mm; }}
.cv-dates  {{ font-family:'Manrope',sans-serif; font-size:10.5pt; letter-spacing:.22em; color:rgba(240,228,205,.95); text-transform:uppercase; margin-bottom:3.5mm; }}
.cv-host   {{ font-family:'Manrope',sans-serif; font-size:9.5pt; font-weight:300; font-style:italic; color:rgba(212,175,55,.72); }}

/* ── unused in A4 but referenced in cv-mid HTML ── */
.cv-mid {{ display:none; }}

/* ── Intro ── */
.intro {{ display:flex; flex-direction:column; background:#1A1A1A; }}
.in-img  {{ height:128mm; flex-shrink:0; position:relative; }}
.in-img-ov {{ position:absolute; inset:0; background:linear-gradient(to bottom,rgba(26,26,26,.10) 0%,rgba(26,26,26,.65) 70%,rgba(26,26,26,1) 100%); }}
.in-img-lbl {{ position:absolute; bottom:6mm; left:0; right:0; text-align:center; font-family:'Cinzel',serif; font-size:7pt; letter-spacing:.45em; color:rgba(212,175,55,.55); text-transform:uppercase; }}
.in-body {{ flex:1; padding:8mm 15mm 10mm; display:flex; flex-direction:column; justify-content:space-between; }}
.in-orn {{ display:flex; align-items:center; gap:4mm; margin-bottom:5mm; }}
.in-orn-l {{ flex:1; height:.5px; background:linear-gradient(to right,transparent,#D4AF37); }}
.in-orn-r {{ flex:1; height:.5px; background:linear-gradient(to left,transparent,#D4AF37); }}
.in-orn-d {{ width:5px; height:5px; background:#D4AF37; transform:rotate(45deg); flex-shrink:0; }}
.in-lbl {{ font-family:'Cinzel',serif; font-size:13pt; letter-spacing:.40em; color:#D4AF37; text-transform:uppercase; text-align:center; margin-bottom:6mm; }}
.in-q   {{ font-family:'EB Garamond',serif; font-size:24pt; font-weight:400; font-style:italic; color:#F5EFE6; line-height:1.65; text-align:center; margin-bottom:7mm; }}
.in-p   {{ font-family:'EB Garamond',serif; font-size:18pt; font-weight:400; color:rgba(232,220,196,.85); line-height:1.78; text-align:center; }}
.in-stats {{ display:flex; padding-top:0; }}
.in-stat  {{ flex:1; text-align:center; padding:6mm 2mm; border:.5px solid rgba(212,175,55,.22); }}
.in-stat+.in-stat {{ border-left:none; }}
.in-stat-n {{ font-family:'Cinzel Decorative',serif; font-size:26pt; font-weight:700; color:#D4AF37; line-height:1; margin-bottom:3mm; }}
.in-stat-l {{ font-family:'Manrope',sans-serif; font-size:11pt; letter-spacing:.12em; color:rgba(232,220,196,.45); text-transform:uppercase; line-height:1.5; }}

/* ── Day pages ── */
.day {{ position:relative; }}
.d-bg {{ position:absolute; inset:0; background-size:cover !important; background-position:center 40% !important; }}
.d-grad {{
  position:absolute; inset:0;
  background:linear-gradient(to top,
    rgba(26,26,26,0.98)  0%,
    rgba(26,26,26,0.88) 38%,
    rgba(26,26,26,0.68) 65%,
    rgba(26,26,26,0.52) 100%);
}}
.d-cnt {{ position:absolute; top:0; bottom:0; left:0; right:0; padding:8mm 16mm; display:flex; flex-direction:column; justify-content:center; align-items:stretch; }}
.d-num-row {{ display:flex; align-items:center; gap:4mm; margin-bottom:4mm; }}
.d-num {{ font-family:'Cinzel',serif; font-weight:700; font-size:72pt; line-height:1; color:rgba(212,175,55,0.28); flex-shrink:0; }}
.d-gold-rule {{ flex:1; height:.5px; background:rgba(212,175,55,0.35); }}
.d-lbl {{ font-family:'Manrope',sans-serif; font-size:10.5pt; letter-spacing:.18em; color:#D4AF37; text-transform:uppercase; margin-bottom:4mm; }}
.d-title {{ font-weight:700; font-size:34pt; color:#F5EFE6; line-height:1.18; margin-bottom:5mm; text-transform:uppercase; font-family:'Cinzel Decorative',serif; }}
.d-card {{ background:rgba(26,26,26,0.72); border:.5px solid rgba(212,175,55,0.22); padding:6mm 7mm; max-width:96%; margin-left:auto; margin-right:auto; }}
.d-body {{ font-family:'EB Garamond',serif; font-weight:400; font-size:16pt; color:rgba(232,220,196,.90); line-height:1.70; margin-bottom:5mm; }}
.d-body-only {{ margin-bottom:0; }}
.d-acts {{ list-style:none; display:flex; flex-direction:column; gap:4.5mm; }}
.d-acts li {{ display:flex; align-items:flex-start; gap:3.5mm; font-family:'EB Garamond',serif; font-size:17pt; color:rgba(232,220,196,.82); line-height:1.58; }}
.d-dot {{ color:#D4AF37; flex-shrink:0; font-size:17pt; margin-top:-.5mm; }}
.d-acts li b {{ color:#F5EFE6; font-weight:700; font-family:'Cinzel',serif; font-size:14pt; letter-spacing:.04em; }}
.d-brd {{ margin-top:5mm; font-family:'Cinzel',serif; font-size:6pt; letter-spacing:.50em; color:rgba(212,175,55,.22); text-transform:uppercase; text-align:center; }}

/* ── Pricing ── */
.pricing {{ background:#1A1A1A; display:flex; flex-direction:column; align-items:center; justify-content:center; padding:0 14mm; position:relative; }}
.pr-wm  {{ position:absolute; inset:0; opacity:.06; background-size:cover !important; }}
.pr-cnt {{ position:relative; z-index:1; width:100%; text-align:center; }}
.pr-pre {{ font-family:'Cinzel',serif; font-size:11pt; letter-spacing:.55em; color:#D4AF37; text-transform:uppercase; margin-bottom:13mm; }}
.pr-amt {{ font-family:'Cinzel',serif; font-size:58pt; font-weight:700; color:#F5EFE6; line-height:1; margin-bottom:5mm; }}
.pr-usd {{ font-family:'Manrope',sans-serif; font-size:26pt; font-weight:300; color:#E8DCC4; margin-bottom:3mm; }}
.pr-pp  {{ font-family:'Manrope',sans-serif; font-size:11pt; letter-spacing:.35em; color:rgba(232,220,196,.45); text-transform:uppercase; margin-bottom:14mm; }}
.pr-rule {{ width:46mm; height:.5px; background:linear-gradient(to right,transparent,rgba(212,175,55,.7),transparent); margin:0 auto 14mm; }}
.pr-tbl {{ width:100%; border-collapse:collapse; margin-bottom:13mm; }}
.pr-tbl td {{ padding:8mm 0; border-bottom:.5px solid rgba(212,175,55,.12); font-family:'EB Garamond',serif; font-size:20pt; }}
.pr-tbl td:first-child {{ color:rgba(232,220,196,.65); text-align:left; }}
.pr-tbl td:last-child  {{ color:#F5EFE6; font-weight:600; text-align:right; }}
.pr-note {{ font-family:'EB Garamond',serif; font-size:18pt; color:rgba(212,175,55,.70); line-height:1.72; margin-bottom:12mm; }}
.pr-box  {{ border:.5px solid rgba(212,175,55,.28); padding:10mm 11mm; font-family:'EB Garamond',serif; font-size:18pt; color:rgba(232,220,196,.65); line-height:1.72; }}
.pr-box strong {{ color:#F5EFE6; font-family:'Manrope',sans-serif; font-size:16pt; }}

/* ── Inclusions / Exclusions ── */
.inc {{ background:#1A1A1A; padding:12mm 14mm 12mm; display:flex; flex-direction:column; }}
.inc-h   {{ font-family:'Cinzel',serif; font-size:10pt; letter-spacing:.45em; color:#D4AF37; text-transform:uppercase; text-align:center; margin-bottom:3mm; }}
.inc-sub {{ font-family:'Cinzel Decorative',serif; font-size:26pt; font-weight:700; color:#F5EFE6; text-align:center; margin-bottom:5mm; }}
.inc-rule {{ width:30mm; height:.5px; background:linear-gradient(to right,transparent,rgba(212,175,55,.7),transparent); margin:0 auto 8mm; }}
.inc-col-t {{ font-family:'Cinzel',serif; font-size:11pt; letter-spacing:.25em; color:#D4AF37; text-transform:uppercase; padding-bottom:4mm; margin-bottom:5mm; border-bottom:.5px solid rgba(212,175,55,.28); }}
.inc-list {{ list-style:none; display:flex; flex-direction:column; gap:9mm; flex:1; }}
.inc-list li {{ display:flex; gap:4mm; align-items:flex-start; font-family:'EB Garamond',serif; font-size:18pt; color:rgba(232,220,196,.82); line-height:1.58; }}
.it {{ color:#D4AF37; flex-shrink:0; font-size:18pt; margin-top:.5mm; }}
.ix {{ color:rgba(180,120,30,.65); flex-shrink:0; font-size:18pt; margin-top:.5mm; line-height:1; }}

/* ── Cancellation Policy ── */
.canc {{ background:#111; padding:12mm 14mm 8mm; display:flex; flex-direction:column; }}
.canc-h   {{ font-family:'Cinzel',serif; font-size:10pt; letter-spacing:.45em; color:#D4AF37; text-transform:uppercase; text-align:center; margin-bottom:3mm; }}
.canc-sub {{ font-family:'Cinzel Decorative',serif; font-size:24pt; font-weight:700; color:#F5EFE6; text-align:center; margin-bottom:3mm; }}
.canc-rule {{ width:30mm; height:.5px; background:linear-gradient(to right,transparent,rgba(212,175,55,.7),transparent); margin:0 auto 7mm; }}
.canc-note {{ font-family:'EB Garamond',serif; font-size:16pt; color:rgba(232,220,196,.55); line-height:1.68; text-align:center; margin-bottom:10mm; }}
.canc-tiers {{ display:flex; flex-direction:column; gap:7mm; flex:1; justify-content:flex-start; }}
.canc-tier  {{ padding:11mm 11mm; border-left:3px solid; background:rgba(245,239,230,.022); }}
.canc-tier.green {{ border-color:rgba(80,180,100,.65); }}
.canc-tier.gold  {{ border-color:rgba(212,175,55,.75); }}
.canc-tier.red   {{ border-color:rgba(200,60,60,.55); }}
.canc-tier-hd {{ display:flex; align-items:center; gap:3mm; margin-bottom:3.5mm; }}
.canc-icon {{ font-size:17pt; flex-shrink:0; line-height:1; }}
.canc-icon.green {{ color:rgba(80,200,110,.90); }}
.canc-icon.gold  {{ color:#D4AF37; }}
.canc-icon.red   {{ color:rgba(210,70,70,.85); }}
.canc-window {{ font-family:'Manrope',sans-serif; font-size:14pt; font-weight:600; color:#F5EFE6; }}
.canc-refund {{ font-family:'Cinzel',serif; font-size:23pt; font-weight:700; color:rgba(232,220,196,.92); line-height:1.3; margin-bottom:3mm; }}
.canc-desc   {{ font-family:'EB Garamond',serif; font-size:16pt; color:rgba(232,220,196,.55); line-height:1.62; }}

/* ── Notes pages ── */
.notes {{ background:#111; padding:12mm; display:flex; flex-direction:column; }}
.notes-h {{ font-family:'Cinzel',serif; font-size:13pt; letter-spacing:.45em; color:#D4AF37; text-transform:uppercase; text-align:center; margin-bottom:9mm; }}
.nl {{ list-style:none; display:flex; flex-direction:column; gap:7mm; flex:1; }}
.nl li {{ padding:7mm 8mm; border-left:2px solid rgba(212,175,55,.30); background:rgba(212,175,55,.022); }}
.nl li strong {{ display:block; margin-bottom:3mm; font-family:'Manrope',sans-serif; font-size:14pt; font-weight:600; color:#F5EFE6; letter-spacing:.04em; }}
.nl li p {{ font-family:'EB Garamond',serif; font-size:16pt; color:rgba(232,220,196,.70); line-height:1.72; }}
.ct {{ border:.5px solid rgba(212,175,55,.30); padding:7mm; text-align:center; margin-top:7mm; }}
.ct-l {{ font-family:'Cinzel',serif; font-size:10pt; letter-spacing:.40em; color:#D4AF37; text-transform:uppercase; margin-bottom:3.5mm; }}
.ct-n {{ font-family:'Cinzel',serif; font-size:26pt; font-weight:700; color:#F5EFE6; letter-spacing:.03em; margin-bottom:2.5mm; }}
.ct-s {{ font-family:'Manrope',sans-serif; font-size:9pt; letter-spacing:.18em; color:rgba(232,220,196,.35); text-transform:uppercase; }}
"""


def build():
    pages = [g.cover(), g.intro()]
    for row in g.DAYS:
        pages.append(g.day_page(*row))
    pages += [g.pricing(), g.inclusions(), g.exclusions(),
              g.cancellation(), g.safari_notes(), g.notes()]
    return f"""<!DOCTYPE html><html lang="en"><head>
<meta charset="utf-8">
<title>Kenya Safari 2025 &mdash; A4</title>
<style>{CSS}</style>
</head><body>{"".join(pages)}</body></html>"""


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
