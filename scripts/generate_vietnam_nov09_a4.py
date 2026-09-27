#!/usr/bin/env python3
"""Vietnam Nov 09 — 2026 Group Tour.
Wrapper over generate_vietnam_a4.py — same design, same itinerary.
Day 0 = 09 Nov 2026.  Pricing updated: ₹75,000 advance + $530 USD.
New Step 1 / Step 2 / Breakdown pricing page + 3-tier cancellation table.
"""
import asyncio, os, re
from pathlib import Path
from playwright.async_api import async_playwright
import generate_vietnam_a4 as vn
import generate_kenya_a4 as ka4

BASE = "/Users/bickydutta/Brochure Generator"
LOGO = f"{BASE}/images/kenya/logov3_nobg_600.png"
OUT  = f"{BASE}/output/vietnam/Vietnam_Nov09_A4.pdf"
TMP  = "/private/tmp/vietnam_nov09_a4.html"

# ─── Date shift: Oct → Nov ────────────────────────────────────────────────────
REPLACEMENTS = [
    # ── Day 03: Ba Na Hills → day trip, overnight in Da Nang ─────────────────
    # Body: remove "overnight at altitude", add return to Da Nang
    ("Overnight at altitude for the rare magic of Ba Na Hills after the crowds are gone.",
     "Descend via cable car in the evening and return to your hotel in Da Nang &mdash; "
     "a comfortable overnight after a day above the clouds."),
    # Activity 4: Overnight → Return
    ("<b>Overnight:</b> Stay at Mercure Danang French Village Ba Na Hills &mdash; "
     "experience the mountain at night.",
     "<b>Return:</b> Descend via cable car back to Da Nang &mdash; "
     "overnight at your beachside hotel."),

    # ── Day 04: Golden Bridge now requires cable car up from Da Nang ─────────
    # Body: add "take the first cable car up" + remove "descend via cable car"
    ("Rise before dawn for the ethereal Golden Bridge &mdash; suspended between two "
     "colossal stone hands high above the clouds, bathed in the first light of morning. "
     "After breakfast, descend via cable car and fly to Hanoi",
     "Rise before dawn and take the first cable car up to Ba Na Hills for the ethereal "
     "Golden Bridge &mdash; suspended between two colossal stone hands high above the "
     "clouds, bathed in the first light of morning. After breakfast, descend and fly to Hanoi"),
    # Activity 1: add cable car context
    ("<b>Golden Bridge:</b> Sunrise on Vietnam&rsquo;s most photographed landmark "
     "&mdash; no crowds, cinematic light.",
     "<b>Golden Bridge:</b> First cable car of the day for sunrise on Vietnam&rsquo;s "
     "most iconic landmark &mdash; no crowds, pure light."),

    # ── Inclusions: Da Nang 2 nights → 3 nights ──────────────────────────────
    ("Da Nang (2 nights) and Hanoi (3 nights)",
     "Da Nang (3 nights) and Hanoi (3 nights)"),
    # Remove Ba Na Hills overnight line entirely
    ("<li><span class=\"it\">&#10022;</span>Overnight stay in the French Village "
     "at Ba Na Hills (1 night).</li>",
     ""),

    # ── Cover dates + subtitle ────────────────────────────────────────────────
    ("Oct 16 &ndash; Oct 24, 2026 &nbsp;&middot;&nbsp; 9 Days",
     "Nov 09 &ndash; Nov 17, 2026 &nbsp;&middot;&nbsp; 9 Days"),
    # Intro image label
    ("Vietnam &nbsp;&middot;&nbsp; October 2026",
     "Vietnam &nbsp;&middot;&nbsp; November 2026"),
    # Day labels (date_lbl per day)
    ("Oct 16, 2026", "Nov 09, 2026"),
    ("Oct 17, 2026", "Nov 10, 2026"),
    ("Oct 18, 2026", "Nov 11, 2026"),
    ("Oct 19, 2026", "Nov 12, 2026"),
    ("Oct 20, 2026", "Nov 13, 2026"),
    ("Oct 21, 2026", "Nov 14, 2026"),
    ("Oct 22, 2026", "Nov 15, 2026"),
    ("Oct 23, 2026", "Nov 16, 2026"),
    ("Oct 24, 2026", "Nov 17, 2026"),
    # Cover sub-title label
    ("Durga Puja Special 2026", "November 2026"),
    # WhatsApp number in contact box — WA on top, same 26pt size, centred
    ('<div class="ct-n">+91 70037 99172</div>',
     '<div style="display:flex;align-items:center;justify-content:center;gap:3mm;margin-bottom:3mm;'
     'font-family:\'Cinzel\',serif;font-size:26pt;font-weight:700;color:#F5EFE6;letter-spacing:.03em;">'
     '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="28" height="28"'
     ' style="flex-shrink:0;position:relative;top:2px;">'
     '<path fill="#25D366" d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15'
     '-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475'
     '-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52'
     '.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207'
     '-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372'
     '-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 '
     '5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 '
     '1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347'
     'm-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648'
     '-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 '
     '5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884'
     'm8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 '
     '4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 '
     '11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/>'
     '</svg>'
     '+84 38 215 4314</div>'
     '<div class="ct-n">+91 70037 99172</div>'),
]


# ─── Page-find helper ─────────────────────────────────────────────────────────
def _find_page_end(html, start_pos):
    depth, i = 0, start_pos
    while i < len(html):
        if html[i:i+4] == '<div':
            depth += 1
            i = html.index('>', i) + 1
        elif html[i:i+6] == '</div>':
            depth -= 1
            i += 6
            if depth == 0:
                return i
        else:
            i += 1
    return len(html)


# ─── New pricing page ─────────────────────────────────────────────────────────
def new_pricing_html():
    # Saffron gold accent (#F4D35E) on jade background (#1A6B4A)
    TH = ("font-family:'Cinzel',serif;font-size:11pt;font-weight:700;letter-spacing:.08em;"
          "color:#1A1208;padding:4mm 5mm;text-align:left;background:#F4D35E;")
    TD = ("font-family:'EB Garamond',serif;font-size:16pt;color:rgba(255,255,255,.90);"
          "padding:4.5mm 5mm;vertical-align:top;line-height:1.42;")
    return (
        f'<div class="page pricing">'
        f'<img class="pg-logo" src="file://{LOGO}" alt="">'
        f'<img class="logo-wm" src="file://{LOGO}" alt="">'
        f'<div class="pr-wm" style="background:url(\'file://{BASE}/images/vietnam/pages/d06.jpg\')'
        f' center / cover no-repeat; opacity:.05"></div>'
        f'<div class="pr-cnt">'
        f'<div class="pr-pg-title">Booking &amp; Pricing</div>'
        f'<div class="pr-pg-rule"></div>'
        f'<div class="pr-sections">'

        # Step 1
        f'<div class="pr-sec">'
        f'<div class="pr-sec-lbl">Step 1 &mdash; Booking Confirmation</div>'
        f'<div class="pr-sec-txt">&#8377;75,000 per person &nbsp;&middot;&nbsp; Payable at booking</div>'
        f'<div class="pr-sec-note" style="color:rgba(255,255,255,.55);">'
        f'Includes &#8377;25,000 non-refundable seat reservation. '
        f'&#9888;&nbsp; The advance is <strong style="color:#F4D35E;">non-refundable</strong>.</div>'
        f'</div>'

        # Step 2
        f'<div class="pr-sec">'
        f'<div class="pr-sec-lbl">Step 2 &mdash; Final Payment'
        f'&nbsp;<span style="font-size:11pt;letter-spacing:.06em;font-weight:400;'
        f'color:rgba(255,255,255,.42);">Due 30 days before departure</span></div>'
        f'<div class="pr-sec-txt">'
        f'<span style="display:block;margin-bottom:1.5mm;">&#10551;&nbsp; $530 USD per person'
        f' &mdash; via authorised forex partner</span>'
        f'<span style="display:block;">&#10551;&nbsp; 5% GST + 2% TCS on full package value'
        f' &mdash; payable in INR</span>'
        f'</div>'
        f'</div>'

        # Breakdown
        f'<div class="pr-sec">'
        f'<div class="pr-sec-lbl">Approximate Breakdown'
        f'&nbsp;<span style="font-size:11pt;letter-spacing:.06em;font-weight:400;'
        f'color:rgba(255,255,255,.40);">at &#8377;96 / USD &nbsp;&middot;&nbsp; indicative only</span></div>'
        f'<div class="pr-sec-txt" style="font-size:16pt;line-height:1.70;">'
        f'<span style="display:flex;justify-content:space-between;max-width:165mm;">'
        f'<span>Land Package &nbsp;<span style="font-size:12pt;color:rgba(255,255,255,.45)">'
        f'(&#8377;75,000 + $530 USD)</span></span>'
        f'<span>&#8377;1,25,880</span></span>'
        f'<span style="display:flex;justify-content:space-between;max-width:165mm;">'
        f'<span>5% GST</span><span>&#8377;6,294</span></span>'
        f'<span style="display:flex;justify-content:space-between;max-width:165mm;">'
        f'<span>2% TCS</span><span>&#8377;2,518</span></span>'
        f'<span style="display:flex;justify-content:space-between;max-width:165mm;'
        f'font-size:18pt;font-weight:700;margin-top:1.5mm;padding-top:2mm;'
        f'border-top:.5px solid rgba(244,211,94,.35);">'
        f'<span>Grand Total</span>'
        f'<span style="color:#F4D35E;">&#8377;1,34,692</span></span>'
        f'</div>'
        f'<div class="pr-sec-note" style="color:rgba(255,255,255,.50);">'
        f'TCS is refundable / adjustable against tax liability via ITR filing.</div>'
        f'</div>'

        # Tips
        f'<div class="pr-sec">'
        f'<div class="pr-sec-lbl">Tips &amp; Gratuities'
        f'&nbsp;<span style="font-size:11pt;letter-spacing:.06em;font-weight:400;'
        f'color:rgba(255,255,255,.42);">Not included &mdash; payable on ground</span></div>'
        f'<div class="pr-sec-txt">&#10551;&nbsp; $40 USD per person &nbsp;&middot;&nbsp; $5 per day'
        f' &mdash; for guides, drivers &amp; cruise staff</div>'
        f'<div class="pr-sec-note" style="color:rgba(255,255,255,.50);">'
        f'No GST or TCS applicable. Cash paid directly on tour.</div>'
        f'</div>'

        # To Book
        f'<div class="pr-sec">'
        f'<div class="pr-sec-lbl">To Book</div>'
        f'<div class="pr-sec-txt" style="font-size:17pt;">'
        f'Send a scanned copy of your passport (front &amp; back) along with the booking amount.<br>'
        f'<strong style="color:#F4D35E;">+91 70037 99172</strong>'
        f'</div>'
        f'</div>'

        f'</div></div></div>'
    )


# ─── New cancellation page (3-tier table) ─────────────────────────────────────
def new_cancellation_html():
    # Saffron on jade background
    TH   = ("font-family:'Cinzel',serif;font-size:12pt;font-weight:700;letter-spacing:.08em;"
            "color:#1A1208;padding:4.5mm 5mm;text-align:left;background:#F4D35E;")
    TD   = ("font-family:'EB Garamond',serif;font-size:16pt;color:rgba(255,255,255,.90);"
            "padding:5mm 5mm;vertical-align:top;line-height:1.44;")
    TR_A = "background:rgba(244,211,94,.06);"
    TR_B = "background:rgba(0,0,0,.18);"
    SUB  = ("font-family:'EB Garamond',serif;font-size:13pt;font-style:italic;"
            "color:rgba(255,255,255,.45);display:block;margin-top:0.8mm;")
    C_RED  = "color:#F06C9B;font-weight:700;"      # lotus rose for "no refund"
    C_GOLD = "color:#F4D35E;font-weight:700;"       # saffron for "no obligation"
    C_GRN  = "color:#7ADE88;font-weight:700;"       # green for "refundable"
    PROV   = ("font-family:'EB Garamond',serif;font-size:14.5pt;"
              "color:rgba(255,255,255,.80);line-height:1.46;")
    return (
        f'<div class="page canc">'
        f'<img class="pg-logo" src="file://{LOGO}" alt="">'
        f'<img class="logo-wm" src="file://{LOGO}" alt="">'
        f'<div class="canc-h" style="color:#F4D35E;">Terms &amp; Conditions</div>'
        f'<div class="canc-sub" style="color:rgba(255,255,255,.60);">Cancellation &amp; Refund Policy</div>'
        f'<div class="canc-rule" style="background:linear-gradient(to right,'
        f'rgba(244,211,94,.65),transparent);"></div>'
        f'<p style="font-family:\'EB Garamond\',serif;font-size:13.5pt;'
        f'color:rgba(255,255,255,.72);line-height:1.45;margin:0 0 5mm;">'
        f'The following policy applies from the date of written cancellation received by '
        f'Bidesh &amp; Beyond. The &#8377;25,000 seat reservation is non-refundable under '
        f'all circumstances.</p>'

        f'<table style="width:100%;border-collapse:collapse;margin-bottom:5.5mm;">'
        f'<thead><tr>'
        f'<th style="{TH}border-radius:3px 0 0 0;width:38%;">Cancellation Window</th>'
        f'<th style="{TH}text-align:center;width:29%;white-space:nowrap;">&#8377;75,000 Advance</th>'
        f'<th style="{TH}text-align:center;white-space:nowrap;border-radius:0 3px 0 0;">'
        f'$530 USD Final Payment</th>'
        f'</tr></thead>'
        f'<tbody>'

        f'<tr style="{TR_A}">'
        f'<td style="{TD}font-weight:600;">More than 45 days prior</td>'
        f'<td style="{TD}text-align:center;">'
        f'<span style="{C_RED}white-space:nowrap;">&#8377;25,000 Non-Refundable</span>'
        f'<span style="{SUB}">&#8377;50,000 balance fully refundable</span></td>'
        f'<td style="{TD}text-align:center;{C_GOLD}">No obligation'
        f'<span style="{SUB}">Not yet due &mdash; nothing collected</span></td>'
        f'</tr>'

        f'<tr style="{TR_B}">'
        f'<td style="{TD}font-weight:600;">30 to 44 days prior</td>'
        f'<td style="{TD}text-align:center;">'
        f'<span style="{C_RED}white-space:nowrap;">&#8377;25,000 Non-Refundable</span>'
        f'<span style="{SUB}">&#8377;50,000 balance 50% refundable</span></td>'
        f'<td style="{TD}text-align:center;{C_GRN}">50% Refundable'
        f'<span style="{SUB}">~$265 refundable (conversion charges apply)</span></td>'
        f'</tr>'

        f'<tr style="{TR_A}">'
        f'<td style="{TD}font-weight:600;">Less than 30 days<br>'
        f'<span style="font-size:12pt;font-weight:400;color:rgba(255,255,255,.42);">'
        f'incl. no-show</span></td>'
        f'<td style="{TD}text-align:center;{C_RED}white-space:nowrap;">Non-Refundable</td>'
        f'<td style="{TD}text-align:center;{C_RED}">No refund'
        f'<span style="{SUB}">All hotel &amp; cruise commitments confirmed</span></td>'
        f'</tr>'

        f'</tbody></table>'

        f'<div style="border-top:1px solid rgba(244,211,94,.35);padding-top:4mm;">'
        f'<div style="font-family:\'Cinzel\',serif;font-size:10pt;font-weight:700;'
        f'letter-spacing:.20em;color:#F4D35E;text-transform:uppercase;margin-bottom:3mm;">'
        f'Other Provisions</div>'
        f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:5mm 7mm;">'
        f'<div style="{PROV}"><strong style="color:#F4D35E;">Force Majeure</strong>'
        f' &mdash; No refund if the tour is disrupted by natural events, airline delays, '
        f'government orders, civil unrest, pandemics, or any event beyond our control.</div>'
        f'<div style="{PROV}"><strong style="color:#F4D35E;">Itinerary Changes</strong>'
        f' &mdash; Bidesh &amp; Beyond reserves the right to alter, substitute or omit any '
        f'part of the itinerary for safety or operational reasons without liability.</div>'
        f'<div style="{PROV}"><strong style="color:#F4D35E;">Processing &amp; Conversion</strong>'
        f' &mdash; Any transaction, currency conversion or gateway fees incurred will be '
        f'deducted from applicable refund amounts.</div>'
        f'<div style="{PROV}"><strong style="color:#F4D35E;">Refund Timeline</strong>'
        f' &mdash; Approved refunds are processed within 14&ndash;21 working days, subject '
        f'to banking and payment processing timelines.</div>'
        f'</div></div>'

        f'<div style="margin-top:5mm;border-top:.5px solid rgba(244,211,94,.22);'
        f'padding-top:4mm;display:flex;justify-content:space-between;align-items:center;">'
        f'<div style="font-family:\'EB Garamond\',serif;font-size:14pt;'
        f'color:rgba(255,255,255,.55);font-style:italic;">'
        f'To initiate a cancellation, submit a written request to Bidesh &amp; Beyond.<br>'
        f'Verbal requests are not accepted and will not be processed.</div>'
        f'<div style="text-align:right;flex-shrink:0;margin-left:8mm;">'
        f'<div style="font-family:\'Cinzel\',serif;font-size:9pt;letter-spacing:.18em;'
        f'color:#F4D35E;text-transform:uppercase;margin-bottom:1mm;">Contact</div>'
        f'<div style="font-family:\'Cinzel Decorative\',serif;font-size:15pt;'
        f'font-weight:700;color:#F5EFE6;">+91 70037 99172</div>'
        f'</div></div>'
        f'</div>'
    )


# ─── Build ─────────────────────────────────────────────────────────────────────
def build():
    html = vn.build()

    # String patches
    for old, new in REPLACEMENTS:
        count = html.count(old)
        if count == 0:
            print(f"  Warning: not found — '{old[:60]}'")
        else:
            html = html.replace(old, new)
            print(f"  Replaced {count}× '{old[:60]}'")

    # Replace pricing page
    pricing_start = html.find('<div class="page pricing">')
    pricing_end   = _find_page_end(html, pricing_start)
    html = html[:pricing_start] + new_pricing_html() + html[pricing_end:]
    print("  Replaced pricing page")

    # Replace cancellation page (keep same class name — Vietnam CSS already styles .canc)
    canc_start = html.find('<div class="page canc">')
    canc_end   = _find_page_end(html, canc_start)
    html = html[:canc_start] + new_cancellation_html() + html[canc_end:]
    print("  Replaced cancellation page")

    return html


async def main():
    print("Building Vietnam Nov 09 HTML…")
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
