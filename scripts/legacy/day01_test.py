#!/usr/bin/env python3
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

OUT  = "/Users/bickydutta/Brochure Generator/day01_test.pdf"
TMP  = "/private/tmp/day01_test.html"
IMGS = "/Users/bickydutta/Brochure Generator/images"
FNTS = "/Users/bickydutta/Brochure Generator/fonts"

HTML = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
@import url('file://{FNTS}/fonts.css');

*, *::before, *::after {{
  box-sizing: border-box; margin: 0; padding: 0;
  -webkit-print-color-adjust: exact !important;
  print-color-adjust: exact !important;
}}
@page {{ size: A4 portrait; margin: 0; }}
html, body {{ width: 210mm; height: 297mm; background: #1A1A1A; }}

.page {{
  width: 210mm; height: 297mm;
  position: relative; overflow: hidden;
}}

/* Full-bleed image */
.bg {{
  position: absolute; inset: 0;
  background: url('file://{IMGS}/d01.jpg') center 35% / cover no-repeat;
}}

/* Gradient — heavy from 40% down so card reads clearly */
.grad {{
  position: absolute; inset: 0;
  background: linear-gradient(to bottom,
    rgba(26,26,26,0.10)  0%,
    rgba(26,26,26,0.25) 30%,
    rgba(26,26,26,0.72) 48%,
    rgba(26,26,26,0.93) 60%,
    rgba(26,26,26,0.98) 72%,
    rgba(26,26,26,1.00) 100%);
}}

/* Content centred in lower 65% of page */
.cnt {{
  position: absolute;
  top: 35%; bottom: 0; left: 0; right: 0;
  padding: 6mm 12mm 10mm;
  display: flex; flex-direction: column; justify-content: center;
}}

/* ── DAY NUMBER row (huge faded + gold rule) ── */
.num-row {{
  display: flex; align-items: center; gap: 5mm;
  margin-bottom: 5mm;
}}
.day-num {{
  font-family: 'Cinzel', serif; font-weight: 700;
  font-size: 68pt; line-height: 1;
  color: rgba(212,175,55,0.28); flex-shrink: 0;
  letter-spacing: 0.04em;
}}
.gold-rule {{
  flex: 1; height: 0.5px;
  background: rgba(212,175,55,0.35);
}}

/* ── Date / location label ── */
.date-lbl {{
  font-family: 'Manrope', sans-serif;
  font-size: 9pt; letter-spacing: 0.22em;
  color: #D4AF37; text-transform: uppercase;
  margin-bottom: 4mm;
}}

/* ── Title ── */
.title {{
  font-family: 'Cinzel Decorative', serif; font-weight: 700;
  font-size: 26pt; color: #F5EFE6;
  line-height: 1.20; margin-bottom: 6mm;
}}

/* ── Dark card (replaces backdrop-blur) ── */
.card {{
  background: rgba(26,26,26,0.82);
  border: 0.5px solid rgba(212,175,55,0.25);
  padding: 7mm 8mm;
}}

/* ── Body paragraph ── */
.body-p {{
  font-family: 'Manrope', sans-serif; font-weight: 300;
  font-size: 11pt; color: rgba(232,220,196,0.90);
  line-height: 1.75; margin-bottom: 6mm;
}}

/* ── Activity bullets ── */
.acts {{ list-style: none; display: flex; flex-direction: column; gap: 4mm; }}
.acts li {{
  display: flex; align-items: flex-start; gap: 3mm;
  font-family: 'Manrope', sans-serif;
  font-size: 10.5pt; color: rgba(232,220,196,0.82); line-height: 1.55;
}}
.dot {{ color: #D4AF37; flex-shrink: 0; font-size: 12pt; margin-top: -0.5mm; }}
.acts li b {{ color: #F5EFE6; font-weight: 600; }}

/* ── Branding ── */
.brd {{
  margin-top: 6mm;
  font-family: 'Cinzel', serif; font-size: 5.5pt;
  letter-spacing: 0.50em; color: rgba(212,175,55,0.22);
  text-transform: uppercase; text-align: center;
}}
</style>
</head>
<body>
<div class="page">
  <div class="bg"></div>
  <div class="grad"></div>
  <div class="cnt">
    <div class="num-row">
      <span class="day-num">01</span>
      <div class="gold-rule"></div>
    </div>
    <div class="date-lbl">Sept 29, 2026 &nbsp;|&nbsp; Arrival &amp; Alexandria</div>
    <h2 class="title">Arrival in Egypt</h2>
    <div class="card">
      <p class="body-p">Arrive at Cairo International Airport around 9:30&nbsp;AM via Mumbai. After immigration, we drive straight to Alexandria — a scenic 3-hour journey along the Mediterranean coast.</p>
      <ul class="acts">
        <li><span class="dot">•</span><span><b>Lunch:</b> Indian cuisine en route.</span></li>
        <li><span class="dot">•</span><span><b>Check-in:</b> Sea-facing hotel in Alexandria.</span></li>
        <li><span class="dot">•</span><span><b>Dinner:</b> Authentic seafood at a charming harbour-side restaurant.</span></li>
        <li><span class="dot">•</span><span><b>Overnight:</b> Alexandria.</span></li>
      </ul>
    </div>
    <div class="brd">Bidesh &amp; Beyond &nbsp;&middot;&nbsp; Egypt 2026</div>
  </div>
</div>
</body>
</html>"""

async def main():
    Path(TMP).write_text(HTML, encoding="utf-8")
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 794, "height": 1123})
        await page.emulate_media(media="print")
        await page.goto(f"file://{TMP}", wait_until="domcontentloaded")
        await page.wait_for_timeout(500)
        await page.pdf(path=OUT, format="A4", landscape=False,
                       print_background=True,
                       margin={"top":"0","right":"0","bottom":"0","left":"0"})
        await browser.close()
        print(f"Done → {OUT}")

asyncio.run(main())
