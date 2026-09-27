#!/usr/bin/env python3
"""Vietnam Nov 09 — No Daily Meals version.
Wraps generate_vietnam_nov09_a4 (Nov dates + Ba Na Hills day trip already applied).
Meals removed EXCEPT:
  Day 03 Ba Na Hills  : Lunch included (far from city)
  Day 06 Halong Cruise: Lunch + Dinner on board
  Day 07 Halong Cruise: Brunch on board (already in body text)
Pricing: ₹65,000 + $530 USD  |  GST 5% + TCS 2%  |  ₹96 / USD
"""
import asyncio, os
from pathlib import Path
from playwright.async_api import async_playwright
import generate_vietnam_nov09_a4 as nov09
import generate_kenya_a4 as ka4

BASE = "/Users/bickydutta/Brochure Generator"
LOGO = f"{BASE}/images/kenya/logov3_nobg_600.png"
OUT  = f"{BASE}/output/vietnam/Vietnam_Nov09_NoMeals_A4.pdf"
TMP  = "/private/tmp/vietnam_nov09_nomeal_a4.html"

# ─── Branding + customised-trip edits ────────────────────────────────────────
# These run on the HTML produced by nov09.build() which itself builds on vn.build()
REPLACEMENTS = [
    # Cover host line — remove "group journey with Bidhan Bar Vlogs"
    ('A curated group journey with Bidhan Bar Vlogs',
     'Curated by Bidesh &amp; Beyond'),

    # Intro paragraph — customised trip framing, no "Join us" group language
    ('Join Bidhan Bar Vlogs on an exclusive 9-day Durga Puja Special '
     'through Vietnam&rsquo;s most spectacular destinations',
     'Discover Vietnam on this exclusive 9-day curated itinerary by Bidesh &amp; Beyond'),

    # Intro stat: Expert Guide → Online Support
    ('<div class="in-stat-n" style="font-size:13pt;line-height:1.3">Expert<br>Guide</div>',
     '<div class="in-stat-n" style="font-size:13pt;line-height:1.3">Online<br>Support</div>'),

    # Day 03 Fantasy Park activity — remove "whole group" phrasing
    ('Vietnam&rsquo;s largest indoor amusement centre &mdash; thrills for the whole group.',
     'Vietnam&rsquo;s largest indoor amusement centre &mdash; rides, attractions &amp; fun for everyone.'),

    # Inclusions — replace dedicated trip leader with online support
    ('<li><span class="it">&#10022;</span>'
     'Dedicated trip leader throughout the entire tour.</li>',
     '<li><span class="it">&#10022;</span>'
     'Online travel support by Bidesh &amp; Beyond throughout your journey.</li>'),

    # Notes — replace Durga Puja Timing note with November travel tips (rain note added)
    ('<strong>Durga Puja Timing</strong>',
     '<strong>November Travel Tips</strong>'),
    ('The tour is timed to coincide with the Durga Puja festive season, adding a celebratory '
     'atmosphere to the journey. Some popular sites may have more visitors during this period; '
     'early morning visits (Golden Bridge, Ba Na Hills) are recommended and planned accordingly.',
     'November is a great time to explore Vietnam. Da Nang and Hoi An may see brief light '
     'showers early in the month &mdash; a compact umbrella is handy, though it rarely affects '
     'sightseeing plans. Halong Bay enjoys calm seas, ideal for cruising. Pack a light jacket '
     'for Ba Na Hills as summit temperatures are noticeably cooler than the coast.'),

    # Cover pre-title — Diwali Special
    ('<div class="cv-pre">November 2026</div>',
     '<div class="cv-pre">Diwali Special 2026</div>'),

    # Day 00 body — Diwali Special (base generator says "Durga Puja Special Vietnam Expedition")
    ('Durga Puja Special Vietnam Expedition',
     'Diwali Special Vietnam Expedition'),
    # Intro image label — Diwali Special
    ('Vietnam &nbsp;&middot;&nbsp; November 2026',
     'Vietnam &nbsp;&middot;&nbsp; Diwali Special 2026'),

    # ── Content fixes ──────────────────────────────────────────────────────────

    # Day 01 body — Dragon Bridge cruise → Riverside Walk
    ("before boarding a Han River cruise to witness the iconic Dragon Bridge "
     "breathe fire and water into the night sky.",
     "followed by an evening riverside walk along the Han River promenade "
     "to admire the iconic Dragon Bridge."),

    # Day 01 activity — Dragon Bridge cruise → Riverside Walk
    ('<b>Dragon Bridge:</b> Han River cruise with a spectacular fire &amp; water show '
     'from the city&rsquo;s iconic symbol.',
     '<b>Dragon Bridge:</b> Evening riverside walk along the Han River promenade '
     '&mdash; Da Nang&rsquo;s iconic bridge illuminated at night.'),

    # Day 03 body — add Golden Bridge + make concise (6 activities need room)
    ('At the summit, the fairytale Mercure Danang French Village awaits &mdash; '
     'cobblestone streets, cool mountain air, and breathtaking views. '
     'Descend via cable car in the evening and return to your hotel in Da Nang '
     '&mdash; a comfortable overnight after a day above the clouds.',
     'Cross the iconic Golden Bridge &mdash; two stone hands cradling a walkway '
     'above the clouds &mdash; then roam the cobblestone French Village and enjoy '
     'Fantasy Park. Descend via cable car in the evening and return to Da Nang.'),

    # Day 03 Cable Car activity — shorten
    ('World&rsquo;s longest non-stop cable car &mdash; panoramic views of forests and waterfalls below.',
     'World&rsquo;s longest cable car &mdash; forest and waterfall panoramas below.'),

    # Day 03 French Village activity — shorten
    ('Charming cobblestone streets, European architecture &amp; beautiful mountain gardens.',
     'Cobblestone streets, European architecture &amp; mountain gardens.'),

    # Day 03 activities — insert Golden Bridge between French Village and Fantasy Park
    ('<b>French Village:</b> Cobblestone streets, European architecture &amp; mountain gardens.</span></li>\n',
     '<b>French Village:</b> Cobblestone streets, European architecture &amp; mountain gardens.</span></li>\n'
     '<li><span class="d-dot">&#8226;</span><span>'
     '<b>Golden Bridge:</b> Walk across Vietnam&rsquo;s most iconic landmark '
     '&mdash; two stone hands above the clouds.</span></li>\n'),

    # Day 04 body — remove Golden Bridge (now on Day 03), fly direct to Hanoi
    ('Rise before dawn and take the first cable car up to Ba Na Hills for the '
     'ethereal Golden Bridge &mdash; suspended between two colossal stone hands '
     'high above the clouds, bathed in the first light of morning. After breakfast, '
     'descend and fly to Hanoi for an Old Quarter Cyclo Tour and the spectacular '
     'Grand Voyage show at Mega Grand World.',
     'Fly from Da Nang to Hanoi, Vietnam&rsquo;s vibrant capital where ancient '
     'traditions meet modern energy. Explore the atmospheric Old Quarter on a '
     'traditional cyclo tour, then experience the spectacular Grand Voyage live '
     'show at Mega Grand World.'),

    # Day 04 activity — remove Golden Bridge (moved to Day 03)
    ('<li><span class="d-dot">&#8226;</span><span>'
     '<b>Golden Bridge:</b> First cable car of the day for sunrise on '
     'Vietnam&rsquo;s most iconic landmark &mdash; no crowds, pure light.'
     '</span></li>\n',
     ''),

    # Day 04 d-lbl — update location label
    ('Nov 13, 2026 &nbsp;|&nbsp; Golden Bridge · Hanoi',
     'Nov 13, 2026 &nbsp;|&nbsp; Da Nang → Hanoi'),

    # Day 05 body — remove Ho Chi Minh Mausoleum, add Hoa Lu
    ('From the solemn grandeur of the Ho Chi Minh Mausoleum to the vibrant riot '
     'of colour at the Incense Village, the morning traces Hanoi&rsquo;s soul.',
     'The morning traces Hanoi&rsquo;s soul with a vibrant visit to the Incense '
     'Village &mdash; Vietnam&rsquo;s most colourful hidden gem.'),

    # Day 05 activity — remove Ho Chi Minh Mausoleum
    ('<li><span class="d-dot">&#8226;</span><span>'
     '<b>Ho Chi Minh Mausoleum:</b> Vietnam&rsquo;s most revered national landmark, '
     'surrounded by manicured gardens.'
     '</span></li>\n',
     ''),

    # Day 05 activity — replace Mua Cave with Hoa Lu Ancient Capital
    ('<li><span class="d-dot">&#8226;</span><span>'
     '<b>Mua Cave Viewpoint:</b> Climb 500 steps for one of the most panoramic views in all of Vietnam.'
     '</span></li>\n',
     '<li><span class="d-dot">&#8226;</span><span>'
     '<b>Hoa Lu:</b> Vietnam&rsquo;s first feudal capital &mdash; ancient temples and '
     'royal tombs set dramatically amid limestone karsts.'
     '</span></li>\n'),

    # Notes — update Physical Activity note (Mua Cave removed)
    ('Mua Cave requires climbing approximately 500 stone steps. '
     'The tour includes moderate walking at historic sites, bamboo basket boat rides, '
     'and optional kayaking.',
     'The tour includes moderate walking at historic sites including Hoa Lu Ancient Capital, '
     'bamboo basket boat rides, and optional kayaking on Halong Bay.'),

    # Day 07 title — remove "Farewell Gala" (body + activity already removed)
    ('Sunrise Serenity &amp; Farewell Gala',
     'Sunrise Serenity'),

    # Inclusions — Dragon Bridge cruise → Riverside Walk
    ('<li><span class="it">&#10022;</span>'
     'Dragon Bridge Han River cruise &amp; fire and water show.</li>',
     '<li><span class="it">&#10022;</span>'
     'Dragon Bridge riverside walk &mdash; an evening stroll along the Han River promenade.</li>'),

    # ── Meal edits ─────────────────────────────────────────────────────────────
    # Day 01 body — remove "Indian lunch" mention
    ("our local guides whisk you to an Indian lunch, then to your sea-view hotel",
     "our local guides whisk you directly to your sea-view hotel"),

    # Day 01 activity — remove Dinner
    ('<li><span class="d-dot">&#8226;</span><span>'
     '<b>Dinner:</b> Lavish Indian buffet dinner specially arranged for the group.'
     '</span></li>\n',
     ""),

    # Day 03 — insert Lunch activity BEFORE the Return activity
    # (Return was set by nov09 when overnight Ba Na Hills was changed to day trip)
    ('<b>Return:</b> Descend via cable car back to Da Nang &mdash; overnight at your beachside hotel.',
     '<b>Lunch:</b> Included at Ba Na Hills &mdash; served at the summit restaurant above the clouds.'
     '</span></li>\n'
     '<li><span class="d-dot">&#8226;</span><span>'
     '<b>Return:</b> Descend via cable car back to Da Nang &mdash; overnight at your beachside hotel.'),

    # Day 06 — add Meals on Board activity after Night Squid Fishing
    ('<b>Night Squid Fishing:</b> A cherished Vietnamese tradition &mdash; fish for squid under a star-filled sky.',
     '<b>Night Squid Fishing:</b> A cherished Vietnamese tradition &mdash; fish for squid under a star-filled sky.'
     '</span></li>\n'
     '<li><span class="d-dot">&#8226;</span><span>'
     '<b>Meals on Board:</b> Lunch &amp; dinner included &mdash; fresh seafood cuisine served aboard the cruise.'),

    # Day 07 body — remove "Grand Farewell Gala Dinner" from the sentence
    ("return to Hanoi for an evening at the iconic Hoan Kiem Lake, "
     "a visit to the legendary Train Street, "
     "and a Grand Farewell Gala Dinner celebrating an extraordinary Vietnamese adventure.",
     "return to Hanoi for an evening at the iconic Hoan Kiem Lake "
     "and a visit to the legendary Train Street."),

    # Day 07 activity — remove Farewell Gala Dinner
    ('<li><span class="d-dot">&#8226;</span><span>'
     '<b>Farewell Gala Dinner:</b> Celebrate unforgettable friendships at a grand farewell dinner in Hanoi.'
     '</span></li>\n',
     ""),

    # Day 08 body — remove "After a final breakfast in Vietnam"
    ("After a final breakfast in Vietnam, take a quiet moment",
     "Take a quiet moment"),

    # Inclusions — replace daily meals with specific included meals
    ('<li><span class="it">&#10022;</span>'
     'Daily Indian buffet breakfast, lunch &amp; dinner throughout.</li>',
     '<li><span class="it">&#10022;</span>'
     'Meals on Ba Na Hills (lunch) and Halong Bay Cruise (lunch, dinner &amp; '
     'next-day brunch on board) &mdash; all other meals are at your own expense.</li>'),

    # Day 03 Lunch — shorten (runs after Lunch insertion above)
    ('Included at Ba Na Hills &mdash; served at the summit restaurant above the clouds.',
     'Included &mdash; summit restaurant above the clouds.'),

    # Day 03 Return — shorten (runs after Lunch insertion above so no ordering conflict)
    ('<b>Return:</b> Descend via cable car back to Da Nang &mdash; overnight at your beachside hotel.',
     '<b>Return:</b> Cable car descent back to Da Nang.'),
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


# ─── New pricing page — ₹65,000 + $530 USD ───────────────────────────────────
# Land: ₹65,000 + (530 × 96 = ₹50,880) = ₹1,15,880
# GST 5%: ₹5,794  |  TCS 2%: ₹2,318  |  Grand Total: ₹1,23,992
def new_pricing_html():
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

        f'<div class="pr-sec">'
        f'<div class="pr-sec-lbl">Step 1 &mdash; Booking Confirmation</div>'
        f'<div class="pr-sec-txt">&#8377;60,000 per person &nbsp;&middot;&nbsp; Payable at booking</div>'
        f'<div class="pr-sec-note" style="color:rgba(255,255,255,.55);">'
        f'Includes &#8377;25,000 non-refundable seat reservation. '
        f'&#8377;35,000 balance is refundable per cancellation policy.</div>'
        f'</div>'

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

        f'<div class="pr-sec">'
        f'<div class="pr-sec-lbl">Approximate Breakdown'
        f'&nbsp;<span style="font-size:11pt;letter-spacing:.06em;font-weight:400;'
        f'color:rgba(255,255,255,.40);">at &#8377;96 / USD &nbsp;&middot;&nbsp; indicative only</span></div>'
        f'<div class="pr-sec-txt" style="font-size:16pt;line-height:1.70;">'
        f'<span style="display:flex;justify-content:space-between;max-width:165mm;">'
        f'<span>Land Package &nbsp;<span style="font-size:12pt;color:rgba(255,255,255,.45)">'
        f'(&#8377;60,000 + $530 USD)</span></span>'
        f'<span>&#8377;1,10,880</span></span>'
        f'<span style="display:flex;justify-content:space-between;max-width:165mm;">'
        f'<span>5% GST</span><span>&#8377;5,544</span></span>'
        f'<span style="display:flex;justify-content:space-between;max-width:165mm;">'
        f'<span>2% TCS</span><span>&#8377;2,218</span></span>'
        f'<span style="display:flex;justify-content:space-between;max-width:165mm;'
        f'font-size:18pt;font-weight:700;margin-top:1.5mm;padding-top:2mm;'
        f'border-top:.5px solid rgba(244,211,94,.35);">'
        f'<span>Grand Total</span>'
        f'<span style="color:#F4D35E;">&#8377;1,18,642</span></span>'
        f'</div>'
        f'<div class="pr-sec-note" style="color:rgba(255,255,255,.50);">'
        f'TCS is refundable / adjustable against tax liability via ITR filing.</div>'
        f'</div>'

        f'<div class="pr-sec">'
        f'<div class="pr-sec-lbl">Tips &amp; Gratuities'
        f'&nbsp;<span style="font-size:11pt;letter-spacing:.06em;font-weight:400;'
        f'color:rgba(255,255,255,.42);">Not included &mdash; payable on ground</span></div>'
        f'<div class="pr-sec-txt">&#10551;&nbsp; $40 USD per person &nbsp;&middot;&nbsp; $5 per day'
        f' &mdash; for guides, drivers &amp; cruise staff</div>'
        f'<div class="pr-sec-note" style="color:rgba(255,255,255,.50);">'
        f'No GST or TCS applicable. Cash paid directly on tour.</div>'
        f'</div>'

        f'<div class="pr-sec">'
        f'<div class="pr-sec-lbl">To Book</div>'
        f'<div class="pr-sec-txt" style="font-size:17pt;">'
        f'Send a scanned copy of your passport (front &amp; back) along with the booking amount.<br>'
        f'<strong style="color:#F4D35E;">+91 70037 99172</strong>'
        f'</div>'
        f'</div>'

        f'</div></div></div>'
    )


# ─── New cancellation page — ₹65K advance, ₹40K balance ──────────────────────
def new_cancellation_html():
    TH   = ("font-family:'Cinzel',serif;font-size:12pt;font-weight:700;letter-spacing:.08em;"
            "color:#1A1208;padding:4.5mm 5mm;text-align:left;background:#F4D35E;")
    TD   = ("font-family:'EB Garamond',serif;font-size:16pt;color:rgba(255,255,255,.90);"
            "padding:5mm 5mm;vertical-align:top;line-height:1.44;")
    TR_A = "background:rgba(244,211,94,.06);"
    TR_B = "background:rgba(0,0,0,.18);"
    SUB  = ("font-family:'EB Garamond',serif;font-size:13pt;font-style:italic;"
            "color:rgba(255,255,255,.45);display:block;margin-top:0.8mm;")
    C_RED  = "color:#F06C9B;font-weight:700;"
    C_GOLD = "color:#F4D35E;font-weight:700;"
    C_GRN  = "color:#7ADE88;font-weight:700;"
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
        f'<th style="{TH}text-align:center;width:29%;white-space:nowrap;">&#8377;60,000 Advance</th>'
        f'<th style="{TH}text-align:center;white-space:nowrap;border-radius:0 3px 0 0;">'
        f'$530 USD Final Payment</th>'
        f'</tr></thead>'
        f'<tbody>'

        f'<tr style="{TR_A}">'
        f'<td style="{TD}font-weight:600;">More than 45 days prior</td>'
        f'<td style="{TD}text-align:center;">'
        f'<span style="{C_RED}white-space:nowrap;">&#8377;25,000 Non-Refundable</span>'
        f'<span style="{SUB}">&#8377;35,000 balance fully refundable</span></td>'
        f'<td style="{TD}text-align:center;{C_GOLD}">No obligation'
        f'<span style="{SUB}">Not yet due &mdash; nothing collected</span></td>'
        f'</tr>'

        f'<tr style="{TR_B}">'
        f'<td style="{TD}font-weight:600;">30 to 44 days prior</td>'
        f'<td style="{TD}text-align:center;">'
        f'<span style="{C_RED}white-space:nowrap;">&#8377;25,000 Non-Refundable</span>'
        f'<span style="{SUB}">&#8377;35,000 balance 50% refundable</span></td>'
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
    html = nov09.build()

    for old, new in REPLACEMENTS:
        count = html.count(old)
        if count == 0:
            print(f"  Warning: not found — '{old[:70]}'")
        else:
            html = html.replace(old, new)
            print(f"  Replaced {count}× '{old[:70]}'")

    # Inject v2 cover theme — no dark gradient, dark ink text (transparent cv-grad)
    V2_COVER_CSS = (
        ".cv-grad{background:transparent !important;}"
        ".cv-f1{border-color:rgba(80,50,0,.48) !important;}"
        ".cv-f2{border-color:rgba(80,50,0,.22) !important;}"
        ".cv-f1::before,.cv-f1::after{border-color:rgba(80,50,0,.72) !important;}"
        ".cv-brand{color:#0E3D24 !important;}"
        ".cv-pre{color:#7A1040 !important;}"
        ".cv-title{color:#5A3A00 !important;text-shadow:none !important;}"
        ".cv-sub{color:#7A1040 !important;}"
        ".cv-rule{background:linear-gradient(to right,transparent,rgba(80,50,0,.60),transparent) !important;}"
        ".cv-dest{color:#0E3D24 !important;text-shadow:none !important;}"
        ".cv-dates{color:#5A3A00 !important;}"
        ".cv-host{color:#7A1040 !important;}"
    )
    html = html.replace("</head>", f"<style>{V2_COVER_CSS}</style></head>", 1)
    print("  Injected v2 cover theme CSS")

    # Replace pricing page (nov09 built ₹75K version — swap to ₹65K)
    pricing_start = html.find('<div class="page pricing">')
    pricing_end   = _find_page_end(html, pricing_start)
    html = html[:pricing_start] + new_pricing_html() + html[pricing_end:]
    print("  Replaced pricing page (₹65,000 + $530 USD)")

    # Replace cancellation page (update advance column to ₹65K / ₹40K balance)
    canc_start = html.find('<div class="page canc">')
    canc_end   = _find_page_end(html, canc_start)
    html = html[:canc_start] + new_cancellation_html() + html[canc_end:]
    print("  Replaced cancellation page")

    return html


async def main():
    print("Building Vietnam Nov 09 — No Meals…")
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
