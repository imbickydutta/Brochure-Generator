#!/usr/bin/env python3
"""Vietnam Diwali Special 2026 — One-Page Trip Summary.
Single A4 page: day-wise overview + pricing. Client-shareable.
"""
import asyncio, os
from pathlib import Path
from playwright.async_api import async_playwright
import generate_kenya_a4 as ka4

BASE = "/Users/bickydutta/Brochure Generator"
OUT  = f"{BASE}/output/vietnam/Vietnam_Diwali_Special_2026_Overview.pdf"
OUT_IMG = f"{BASE}/output/vietnam/Vietnam_Diwali_Special_2026_Overview.png"
TMP  = "/private/tmp/vietnam_diwali_summary.html"
LOGO = f"{BASE}/images/kenya/logov3_nobg_600.png"
FNTS = f"{BASE}/fonts"
IMGS = f"{BASE}/images/vietnam/pages"

DAYS = [
    ("00", "Nov 09", "Kolkata → Da Nang",
     "Depart Kolkata &mdash; the Diwali Special Vietnam expedition officially begins"),
    ("01", "Nov 10", "Da Nang",
     "Lady Buddha &amp; Linh Ung Pagoda &nbsp;·&nbsp; Dragon Bridge riverside walk"),
    ("02", "Nov 11", "Hoi An",
     "My Khe Beach &nbsp;·&nbsp; Marble Mountains &nbsp;·&nbsp; Cam Thanh &nbsp;·&nbsp; Hoai River lanterns"),
    ("03", "Nov 12", "Ba Na Hills",
     "Golden Bridge above the clouds &nbsp;·&nbsp; French Village &nbsp;·&nbsp; Fantasy Park"),
    ("04", "Nov 13", "Da Nang → Hanoi",
     "Old Quarter cyclo tour &nbsp;·&nbsp; Grand Voyage live show at Mega Grand World"),
    ("05", "Nov 14", "Ninh Binh",
     "Incense Village &nbsp;·&nbsp; Hoa Lu Ancient Capital &nbsp;·&nbsp; Trang An UNESCO sampan"),
    ("06", "Nov 15", "Halong Bay",
     "5&#9733; luxury overnight cruise &nbsp;·&nbsp; Kayaking &nbsp;·&nbsp; Sunset deck &nbsp;·&nbsp; Night squid fishing"),
    ("07", "Nov 16", "Halong Bay → Hanoi",
     "Sunrise Tai Chi &nbsp;·&nbsp; Farewell brunch &nbsp;·&nbsp; Hoan Kiem Lake &nbsp;·&nbsp; Train Street"),
    ("08", "Nov 17", "Departure",
     "Transfer to Noi Bai International Airport &mdash; until we meet again"),
]


def build():
    rows_html = ""
    for i, (num, date, loc, hi) in enumerate(DAYS):
        bg = "rgba(255,255,255,.04)" if i % 2 == 0 else "rgba(0,0,0,.14)"
        rows_html += (
            f'<tr style="background:{bg}">'
            f'<td class="it-day">{num}</td>'
            f'<td class="it-date">{date}</td>'
            f'<td class="it-loc">{loc}</td>'
            f'<td class="it-hi">{hi}</td>'
            f'</tr>\n'
        )

    return f"""<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8">
<title>Vietnam Diwali Special 2026 — Overview</title>
<style>
@font-face {{ font-family:'Cinzel'; font-weight:400;
  src:url('file://{FNTS}/cinzel-400.woff2') format('woff2'); }}
@font-face {{ font-family:'Cinzel'; font-weight:700;
  src:url('file://{FNTS}/cinzel-700.woff2') format('woff2'); }}
@font-face {{ font-family:'Cinzel Decorative'; font-weight:700;
  src:url('file://{FNTS}/cinzel-decorative-700.woff2') format('woff2'); }}
@font-face {{ font-family:'EB Garamond'; font-weight:400; font-style:normal;
  src:url('file://{FNTS}/EB_Garamond_normal_400.woff2') format('woff2'); }}
@font-face {{ font-family:'EB Garamond'; font-weight:400; font-style:italic;
  src:url('file://{FNTS}/EB_Garamond_italic_400.woff2') format('woff2'); }}
@font-face {{ font-family:'Cormorant'; font-weight:400; font-style:italic;
  src:url('file://{FNTS}/cormorant-400i.woff2') format('woff2'); }}

* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{
  width:210mm; height:297mm; background:#1A6B4A;
  -webkit-print-color-adjust:exact; print-color-adjust:exact;
}}
.page {{
  width:210mm; height:297mm; background:#1A6B4A;
  padding:8mm 13mm 8mm;
  display:flex; flex-direction:column; position:relative;
}}

/* ── Logo watermark ── */
.s-wm {{
  position:absolute; top:50%; left:50%;
  transform:translate(-50%,-50%);
  width:110mm; height:110mm; object-fit:contain;
  opacity:0.06; pointer-events:none;
}}
.s-logo-tr {{
  position:absolute; top:9mm; right:12mm;
  width:15mm; height:15mm; object-fit:contain; opacity:.40;
}}

/* ── Header ── */
.s-header {{ text-align:center; margin-bottom:3mm; }}
.s-brand {{
  font-family:'Cinzel',serif; font-size:7.5pt; letter-spacing:.42em;
  color:rgba(244,211,94,.75); text-transform:uppercase; margin-bottom:1.5mm;
}}
.s-title {{
  font-family:'Cinzel Decorative',serif; font-size:28pt; font-weight:700;
  color:#EDE9DF; letter-spacing:.05em; line-height:1; margin-bottom:1.5mm;
}}
.s-tagline {{
  font-family:'Cormorant',serif; font-size:13pt; font-style:italic;
  color:rgba(240,108,155,.90); letter-spacing:.02em; margin-bottom:2mm;
}}
.s-rule {{
  width:100%; height:.5px; margin-bottom:2mm;
  background:linear-gradient(to right,transparent,rgba(244,211,94,.55),transparent);
}}
.s-dates {{
  font-family:'Cinzel',serif; font-size:8pt; letter-spacing:.15em;
  color:rgba(237,233,223,.72); text-transform:uppercase;
}}

/* ── Section header ── */
.s-sec {{
  font-family:'Cinzel',serif; font-size:8.5pt; font-weight:700;
  letter-spacing:.32em; color:#F4D35E; text-transform:uppercase;
  margin-top:3.5mm; margin-bottom:1.5mm;
}}
.s-rule-thin {{
  width:100%; height:.5px; margin-bottom:2mm;
  background:linear-gradient(to right,rgba(244,211,94,.45),transparent);
}}

/* ── Itinerary table ── */
.s-itin {{ width:100%; border-collapse:collapse; }}
.it-day {{
  font-family:'Cinzel',serif; font-size:9.5pt; font-weight:700;
  color:rgba(244,211,94,.88); text-align:center;
  padding:4.3mm 2mm 4.3mm 1mm; width:11mm;
  border-right:.5px solid rgba(244,211,94,.12);
}}
.it-date {{
  font-family:'Cinzel',serif; font-size:9pt;
  color:rgba(240,108,155,.82); padding:4.3mm 2.5mm; width:17mm;
  border-right:.5px solid rgba(244,211,94,.12);
}}
.it-loc {{
  font-family:'Cinzel',serif; font-size:9.5pt; font-weight:700;
  color:#EDE9DF; padding:4.3mm 2.5mm; width:42mm;
  border-right:.5px solid rgba(244,211,94,.12);
}}
.it-hi {{
  font-family:'EB Garamond',serif; font-size:12.5pt; font-style:italic;
  color:rgba(255,255,255,.80); padding:4.3mm 2mm 4.3mm 3.5mm;
  line-height:1.1; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;
}}

/* ── Pricing ── */
.pr-steps {{
  display:grid; grid-template-columns:1fr 1fr; gap:3mm; margin-bottom:3mm;
}}
.pr-step {{
  background:rgba(0,0,0,.20); border:.5px solid rgba(244,211,94,.18);
  padding:3mm 4mm;
}}
.pr-step-lbl {{
  font-family:'Cinzel',serif; font-size:7pt; font-weight:700;
  letter-spacing:.18em; color:#F4D35E; text-transform:uppercase;
  margin-bottom:1mm;
}}
.pr-step-amt {{
  font-family:'EB Garamond',serif; font-size:19pt;
  color:#EDE9DF; line-height:1.1;
}}
.pr-step-note {{
  font-family:'EB Garamond',serif; font-size:9.5pt; font-style:italic;
  color:rgba(255,255,255,.48); margin-top:1mm;
}}
.pr-breakdown {{
  background:rgba(0,0,0,.16); border:.5px solid rgba(244,211,94,.14);
  padding:2.5mm 4mm;
}}
.pr-row {{
  display:flex; justify-content:space-between; align-items:baseline;
  font-family:'EB Garamond',serif; font-size:13pt;
  color:rgba(255,255,255,.80); padding:.7mm 0;
  border-bottom:.5px solid rgba(255,255,255,.05);
}}
.pr-row:last-child {{ border-bottom:none; }}
.pr-total {{
  display:flex; justify-content:space-between; align-items:baseline;
  font-family:'EB Garamond',serif; font-size:19pt; font-weight:600;
  color:#EDE9DF; padding-top:1.5mm; margin-top:1mm;
  border-top:.5px solid rgba(244,211,94,.28);
}}
.pr-total span:last-child {{ color:#F4D35E; }}
.pr-note {{
  font-family:'EB Garamond',serif; font-size:10pt; font-style:italic;
  color:rgba(255,255,255,.45); margin-top:1.5mm;
}}

/* ── Footer ── */
.s-footer {{
  margin-top:3mm; padding-top:2.5mm;
  border-top:.5px solid rgba(244,211,94,.20);
  display:flex; justify-content:space-between; align-items:center;
}}
.s-ft-copy {{
  font-family:'Cormorant',serif; font-size:11pt; font-style:italic;
  color:rgba(255,255,255,.42);
}}
.s-ft-contact {{
  font-family:'Cinzel',serif; font-size:8pt; font-weight:700;
  letter-spacing:.10em; color:rgba(244,211,94,.78); text-align:right;
}}
</style>
</head>
<body>
<div class="page">
  <img class="s-wm"     src="file://{LOGO}" alt="">
  <img class="s-logo-tr" src="file://{LOGO}" alt="">

  <!-- Header -->
  <div class="s-header">
    <div class="s-brand">Bidesh &amp; Beyond &nbsp;&mdash;&nbsp; Curated Travel</div>
    <div class="s-title">VIETNAM</div>
    <div class="s-tagline">Diwali Special 2026 &nbsp;&mdash;&nbsp; Golden Bridges &amp; Emerald Waters</div>
    <div class="s-rule"></div>
    <div class="s-dates">
      09 Nov &ndash; 17 Nov 2026 &nbsp;&middot;&nbsp; 9 Days &nbsp;&middot;&nbsp;
      Da Nang &nbsp;&middot;&nbsp; Ba Na Hills &nbsp;&middot;&nbsp; Hoi An &nbsp;&middot;&nbsp;
      Hanoi &nbsp;&middot;&nbsp; Halong Bay &nbsp;&middot;&nbsp; Ninh Binh
    </div>
  </div>

  <!-- Itinerary -->
  <div class="s-sec">Itinerary at a Glance</div>
  <div class="s-rule-thin"></div>
  <table class="s-itin">
{rows_html}
  </table>

  <!-- Pricing -->
  <div class="s-sec">Pricing &amp; Booking</div>
  <div class="s-rule-thin"></div>

  <div class="pr-steps">
    <div class="pr-step">
      <div class="pr-step-lbl">Step 1 &mdash; Booking Confirmation</div>
      <div class="pr-step-amt">&#8377;60,000 <span style="font-size:13pt;color:rgba(255,255,255,.48)">per person</span></div>
      <div class="pr-step-note">Includes &#8377;25,000 non-refundable seat reservation.<br>&#8377;35,000 balance refundable per cancellation policy.</div>
    </div>
    <div class="pr-step">
      <div class="pr-step-lbl">Step 2 &mdash; Final Payment &nbsp;<span style="font-weight:400;letter-spacing:.06em;color:rgba(255,255,255,.38)">30 days before departure</span></div>
      <div class="pr-step-amt">$530 <span style="font-size:13pt;color:rgba(255,255,255,.48)">USD per person</span></div>
      <div class="pr-step-note">Via authorised forex partner.<br>5% GST &amp; 2% TCS payable in INR.</div>
    </div>
  </div>

  <div class="pr-breakdown">
    <div class="pr-row">
      <span>Land Package &nbsp;<span style="font-size:12pt;color:rgba(255,255,255,.40)">(&#8377;60,000 + $530 &times; &#8377;96)</span></span>
      <span>&#8377;1,10,880</span>
    </div>
    <div class="pr-row">
      <span>GST 5%</span><span>&#8377;5,544</span>
    </div>
    <div class="pr-row">
      <span>TCS 2% &nbsp;<span style="font-size:12pt;color:rgba(255,255,255,.40)">(refundable via ITR filing)</span></span>
      <span>&#8377;2,218</span>
    </div>
    <div class="pr-total">
      <span>Grand Total</span><span>&#8377;1,18,642</span>
    </div>
  </div>
  <div class="pr-note">
    Tips &amp; gratuities: $40 USD per person &mdash; payable on ground to local guides, drivers &amp; cruise staff.
    &nbsp;&middot;&nbsp; Breakdown is indicative at &#8377;96&nbsp;/&nbsp;USD.
  </div>

  <!-- Footer -->
  <div class="s-footer">
    <div class="s-ft-copy">Curated exclusively for you by Bidesh &amp; Beyond</div>
    <div class="s-ft-contact">
      +91 70037 99172 &nbsp;&middot;&nbsp; +84 38 215 4314 (WhatsApp)
    </div>
  </div>
</div>
</body></html>"""


async def main():
    print("Building Vietnam Diwali Special 2026 — Overview…")
    html = build()
    Path(TMP).write_text(html, encoding="utf-8")

    # A4 at 96dpi base: 794×1123px. Scale ×3 → ~288dpi crisp output.
    SCALE = 3
    W_PX, H_PX = 794, 1123

    async with async_playwright() as p:
        browser = await p.chromium.launch()

        print("Rendering PDF…")
        page = await browser.new_page(viewport={"width": W_PX, "height": H_PX})
        await page.emulate_media(media="print")
        await page.goto(f"file://{TMP}", wait_until="domcontentloaded")
        await page.wait_for_timeout(1500)
        await page.pdf(path=OUT, width=ka4.W, height=ka4.H,
                       landscape=False, print_background=True,
                       margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        size = os.path.getsize(OUT)
        print(f"PDF  → {OUT}  ({size // 1024} KB)")

        print("Rendering PNG…")
        img_page = await browser.new_page(
            viewport={"width": W_PX, "height": H_PX},
            device_scale_factor=SCALE,
        )
        await img_page.emulate_media(media="screen")
        await img_page.goto(f"file://{TMP}", wait_until="domcontentloaded")
        await img_page.wait_for_timeout(1500)
        await img_page.screenshot(
            path=OUT_IMG,
            clip={"x": 0, "y": 0, "width": W_PX, "height": H_PX},
            full_page=False,
        )
        size_img = os.path.getsize(OUT_IMG)
        print(f"PNG  → {OUT_IMG}  ({size_img // 1024} KB)  [{W_PX*SCALE}×{H_PX*SCALE}px]")

        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
