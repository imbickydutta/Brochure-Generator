#!/usr/bin/env python3
"""Kenya Safari — 27 Oct – 04 Nov, 2026 batch.
Thin wrapper around generate_kenya_a4_v2_extended.
All dates and pricing are patched via string substitution on the built HTML.
No frozen files are modified.
"""
import asyncio, os, re
from pathlib import Path
from playwright.async_api import async_playwright
import generate_kenya_a4_v2_extended as ext
import generate_kenya_a4 as ka4

OUT         = "/Users/bickydutta/Brochure Generator/output/kenya/Kenya_27Oct_4Nov.pdf"
TMP         = "/private/tmp/kenya_27oct_a4.html"
LOGO        = "/Users/bickydutta/Brochure Generator/images/kenya/logov3_nobg.png"
HOTEL_DIR   = "/Users/bickydutta/Brochure Generator/images/kenya/hotels"
HOTEL_CACHE = "/private/tmp/kenya_hotel_cache_v1"

HOTEL_IMGS = [
    "Nairobi - 1.png", "Nairobi - 2.png", "Nairobi - 3.png",
    "Amboseli - 1.png", "Amboseli - 2.png", "Amboseli - 3.png",
    "Lake Naivasha - 1.png", "Lake Naivasha - 2.png", "Lake Naivasha - 3.png",
    "Masai Mara.png", "Masai Mara - 2.png", "Masai Mara - 3.png",
]


def prep_hotel_photos(hotel_dir=HOTEL_DIR, cache=HOTEL_CACHE, images=HOTEL_IMGS):
    from PIL import Image as PILImage
    os.makedirs(cache, exist_ok=True)
    paths = {}
    for fname in images:
        jpg_name = os.path.splitext(fname)[0] + ".jpg"
        dst = f"{cache}/{jpg_name}"
        source = Path(hotel_dir) / fname
        if not os.path.exists(dst) or source.stat().st_mtime > os.path.getmtime(dst):
            with PILImage.open(source) as original:
                img = original.convert("RGB")
            img.thumbnail((1000, 1000), PILImage.LANCZOS)
            img.save(dst, "JPEG", quality=65, optimize=True)
            print(f"  Cached {fname} ({os.path.getsize(dst)//1024} KB)")
        paths[fname] = dst
    return paths

# ── Extra CSS injected after the v2 overrides ─────────────────────────────────
HOTEL_CSS = """
/* Hotel stay pages — Kenya dark gold theme */
.ht-k {
  background:#0E0C09;
  display:flex; flex-direction:column;
  padding:8mm 12mm 10mm;
  position:relative; overflow:hidden;
}
.ht-k-logo {
  position:absolute; top:8mm; right:12mm;
  width:14mm; height:14mm; object-fit:contain; opacity:0.18;
}
.ht-k-brow {
  font-family:'Cinzel',serif; font-size:10pt;
  letter-spacing:.40em; color:#D4AF37;
  text-transform:uppercase; text-align:center; margin-bottom:3mm;
}
.ht-k-rule {
  width:35mm; height:.5px; margin:0 auto 4mm;
  background:linear-gradient(to right,transparent,rgba(212,175,55,0.55),transparent);
}
.ht-k-title {
  font-family:'Cinzel Decorative',serif; font-size:22pt; font-weight:700;
  color:#F5EFE6; text-align:center; letter-spacing:.04em;
  line-height:1.15; margin-bottom:2mm;
}
.ht-k-sub {
  font-family:'EB Garamond',serif; font-size:14pt; font-style:italic;
  color:rgba(232,220,196,.60); text-align:center;
  line-height:1.45; margin-bottom:4mm;
}
.ht-k-hero {
  width:100%; height:108mm; object-fit:cover;
  display:block; margin-bottom:3mm;
}
.ht-k-row { display:flex; gap:3mm; overflow:hidden; }
.ht-k-img { flex:1; min-width:0; width:0; height:80mm; object-fit:cover; display:block; }
.ht-k-brand {
  flex:1; display:flex; flex-direction:column;
  justify-content:center; align-items:center;
  padding:3mm 0;
}
.ht-k-brand-rule {
  width:100%; height:.5px;
  background:linear-gradient(to right,transparent,rgba(212,175,55,0.35),transparent);
}
.ht-k-attrs {
  font-family:'Cinzel',serif; font-size:13pt; font-weight:700;
  letter-spacing:.22em; color:#D4AF37;
  text-transform:uppercase; text-align:center;
  padding-top:2mm;
}
"""

NEW_CSS = HOTEL_CSS + """
/* Cover — make brand name bigger */
.cv-brand { font-size:17pt !important; letter-spacing:.28em !important; margin-bottom:5mm !important; }
/* Pricing page — bigger fonts for mobile readability */
.pr-pg-title { font-size:26pt !important; }
.pr-sec-lbl  { font-size:13pt !important; letter-spacing:.12em !important; }
.pr-sec-txt  { font-size:19pt !important; }
.pr-sec-note { font-family:'EB Garamond',serif !important; font-size:14pt !important;
               color:rgba(232,220,196,.58) !important; margin-top:1.5mm !important; line-height:1.4 !important; }
.pr-sec-note-warn { color:rgba(212,175,55,.90) !important; font-style:italic !important; }
/* New cancellation page */
.new-canc { background:#1A1A1A !important; padding:9mm 13mm 12mm !important; }
"""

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

def _inject_after_day(html, day_num, new_html):
    pattern = re.compile(r'class="d-num[^"]*"[^>]*>\s*' + re.escape(day_num) + r'\s*<')
    m = pattern.search(html)
    if not m:
        print(f"  Warning: day {day_num} not found — skipping hotel page")
        return html
    page_start = html.rfind('<div class="page', 0, m.start())
    end = _find_page_end(html, page_start)
    return html[:end] + new_html + html[end:]


_hotel_photo_paths = {}   # populated by prep_hotel_photos() before build


def _hotel_page(eyebrow, title, sub, img1, img2, img3, place_name,
                pos1="center center", pos2="center center", pos3="center center",
                *, logo_uri=None, image_uri=None, year=2026):
    logo_uri = logo_uri or f"file://{LOGO}"

    def photo(fname, css_class, position):
        if fname is None:
            return f'<div class="{css_class} ht-k-placeholder" aria-hidden="true"></div>'
        if image_uri:
            src = image_uri(fname)
        else:
            src = f"file://{_hotel_photo_paths.get(fname, f'{HOTEL_DIR}/{fname}')}"
        return f'<img class="{css_class}" src="{src}" alt="" style="object-position:{position}">'

    branding = (
        '<div class="ht-k-brand">'
        '<div class="ht-k-brand-rule"></div>'
        f'<img src="{logo_uri}" style="width:15mm;height:15mm;object-fit:contain;'
        f'opacity:0.55;display:block;margin:4mm auto 3mm;">'
        '<div style="font-family:\'Cinzel Decorative\',serif;font-size:14pt;font-weight:700;'
        'color:#F5EFE6;letter-spacing:.05em;text-align:center;margin-bottom:1.5mm;">'
        'Bidesh &amp; Beyond</div>'
        '<div style="font-family:\'Cinzel\',serif;font-size:8.5pt;letter-spacing:.26em;'
        'color:#D4AF37;text-transform:uppercase;text-align:center;">'
        f'Curated Safari Journeys &nbsp;&middot;&nbsp; Kenya {year}</div>'
        '<div class="ht-k-brand-rule" style="margin-top:4mm;"></div>'
        '</div>'
    )
    return (
        f'<div class="page ht-k">'
        f'<img class="ht-k-logo" src="{logo_uri}" alt="">'
        f'<div class="ht-k-brow">{eyebrow}</div>'
        f'<div class="ht-k-rule"></div>'
        f'<div class="ht-k-title">{title}</div>'
        f'<div class="ht-k-sub">{sub}</div>'
        f'{photo(img1, "ht-k-hero", pos1)}'
        f'<div class="ht-k-row">'
        f'{photo(img2, "ht-k-img", pos2)}'
        f'{photo(img3, "ht-k-img", pos3)}'
        f'</div>'
        f'{branding}'
        f'<div class="ht-k-attrs">{place_name}</div>'
        f'</div>'
    )


def hotel_nairobi():
    return _hotel_page(
        "Your Stay &nbsp;&middot;&nbsp; Nairobi",
        "A Luxury City Gateway",
        "Your premium hotel in Nairobi &mdash; a refined retreat in the heart of Africa&rsquo;s"
        " most vibrant safari capital before the wilderness beckons",
        "Nairobi - 1.png", "Nairobi - 2.png", "Nairobi - 3.png",
        "Nairobi",
        pos1="center 40%", pos2="center center", pos3="center center",
    )


def hotel_amboseli():
    return _hotel_page(
        "Your Stay &nbsp;&middot;&nbsp; Amboseli National Park",
        "Under the Shadow of Kilimanjaro",
        "A premier safari lodge with iconic views of Mount Kilimanjaro rising above the"
        " sweeping elephant plains of Amboseli",
        "Amboseli - 1.png", "Amboseli - 2.png", "Amboseli - 3.png",
        "Amboseli National Park",
        pos1="center 45%", pos2="center center", pos3="center center",
    )


def hotel_naivasha():
    return _hotel_page(
        "Your Stay &nbsp;&middot;&nbsp; Lake Naivasha",
        "A Rift Valley Lakeside Retreat",
        "Nestled along the shores of Lake Naivasha in the heart of the Great Rift Valley"
        " &mdash; surrounded by flamingos, hippos, and the quiet beauty of nature",
        "Lake Naivasha - 1.png", "Lake Naivasha - 2.png", "Lake Naivasha - 3.png",
        "Lake Naivasha",
        pos1="center 50%", pos2="center center", pos3="center center",
    )


def hotel_mara():
    return _hotel_page(
        "Your Stay &nbsp;&middot;&nbsp; Masai Mara National Reserve",
        "A Safari Camp in the Heart of Mara",
        "Your tented lodge deep in the world&rsquo;s most legendary wildlife reserve"
        " &mdash; where the golden savannah stretches endlessly to the horizon",
        "Masai Mara.png", "Masai Mara - 2.png", "Masai Mara - 3.png",
        "Masai Mara National Reserve",
        pos1="center 50%", pos2="center center", pos3="center center",
    )


def new_pricing_html():
    TH = ("font-family:'Cinzel',serif;font-size:11pt;font-weight:700;letter-spacing:.08em;"
          "color:#1A1208;padding:4mm 5mm;text-align:left;background:#D4AF37;")
    TD = ("font-family:'EB Garamond',serif;font-size:16pt;color:rgba(232,220,196,.90);"
          "padding:4.5mm 5mm;vertical-align:top;line-height:1.42;")
    SUB = ("font-family:'EB Garamond',serif;font-size:13pt;font-style:italic;"
           "color:rgba(232,220,196,.50);display:block;margin-top:0.8mm;")
    return (
        f'<div class="page pricing">'
        f'<img class="pg-logo" src="file://{LOGO}" alt="">'
        f'<img class="logo-wm" src="file://{LOGO}" alt="">'
        f'<div class="pr-cnt">'
        f'<div class="pr-pg-title">Booking &amp; Pricing</div>'
        f'<div class="pr-pg-rule"></div>'
        f'<div class="pr-sections">'

        f'<div class="pr-sec">'
        f'<div class="pr-sec-lbl">Step 1 &mdash; Booking Confirmation</div>'
        f'<div class="pr-sec-txt">&#8377;50,000 per person &nbsp;&middot;&nbsp; Payable at booking</div>'
        f'<div class="pr-sec-note pr-sec-note-warn">&#9888;&nbsp; This advance is <strong>non-refundable</strong>.</div>'
        f'</div>'

        f'<div class="pr-sec">'
        f'<div class="pr-sec-lbl">Step 2 &mdash; Final Payment'
        f'&nbsp;<span style="font-size:11pt;letter-spacing:.06em;font-weight:400;color:rgba(232,220,196,.45);">Due 45 days before departure</span></div>'
        f'<div class="pr-sec-txt">'
        f'<span style="display:block;margin-bottom:1.5mm;">&#10551;&nbsp; $2,000 USD per person &mdash; via authorised forex partner</span>'
        f'<span style="display:block;">&#10551;&nbsp; 5% GST + 2% TCS on full package value &mdash; payable in INR</span>'
        f'</div>'
        f'</div>'

        f'<div class="pr-sec">'
        f'<div class="pr-sec-lbl">Approximate Breakdown'
        f'&nbsp;<span style="font-size:11pt;letter-spacing:.06em;font-weight:400;color:rgba(232,220,196,.45);">at &#8377;96 / USD &nbsp;&middot;&nbsp; indicative only</span></div>'
        f'<div class="pr-sec-txt" style="font-size:16pt;line-height:1.70;">'
        f'<span style="display:flex;justify-content:space-between;max-width:165mm;">'
        f'<span>Land Package &nbsp;<span style="font-size:12pt;color:rgba(232,220,196,.48)">(&#8377;50,000 + $2,000 USD)</span></span>'
        f'<span>&#8377;2,42,000</span></span>'
        f'<span style="display:flex;justify-content:space-between;max-width:165mm;">'
        f'<span>5% GST</span><span>&#8377;12,100</span></span>'
        f'<span style="display:flex;justify-content:space-between;max-width:165mm;">'
        f'<span>2% TCS</span><span>&#8377;4,840</span></span>'
        f'<span style="display:flex;justify-content:space-between;max-width:165mm;font-size:18pt;font-weight:700;margin-top:1.5mm;padding-top:2mm;border-top:.5px solid rgba(212,175,55,.30);">'
        f'<span>Grand Total</span><span style="color:#D4AF37;">&#8377;2,58,940</span></span>'
        f'</div>'
        f'<div class="pr-sec-note">TCS is refundable / adjustable against tax liability via ITR filing.</div>'
        f'</div>'

        f'<div class="pr-sec">'
        f'<div class="pr-sec-lbl">Tips &amp; Gratuities'
        f'&nbsp;<span style="font-size:11pt;letter-spacing:.06em;font-weight:400;color:rgba(232,220,196,.45);">Not included &mdash; payable on ground</span></div>'
        f'<div class="pr-sec-txt">&#10551;&nbsp; $50 USD per person &mdash; for guides, drivers &amp; lodge staff</div>'
        f'<div class="pr-sec-note">No GST or TCS applicable. Direct cash payment made locally during the safari.</div>'
        f'</div>'

        f'<div class="pr-sec">'
        f'<div class="pr-sec-lbl">To Book</div>'
        f'<div class="pr-sec-txt" style="font-size:17pt;">'
        f'Send a scanned copy of your passport (front &amp; last page) along with the booking amount.<br>'
        f'<strong style="color:#D4AF37;">+917001347896</strong>'
        f'</div>'
        f'</div>'

        f'</div></div></div>'
    )

def new_cancellation_html():
    TH = ("font-family:'Cinzel',serif;font-size:12pt;font-weight:700;letter-spacing:.08em;"
          "color:#1A1208;padding:4.5mm 5mm;text-align:left;background:#D4AF37;")
    TD = ("font-family:'EB Garamond',serif;font-size:16pt;color:rgba(232,220,196,.90);"
          "padding:5mm 5mm;vertical-align:top;line-height:1.44;")
    TR_A = "background:rgba(212,175,55,.07);"
    TR_B = "background:rgba(0,0,0,.22);"
    SUB  = ("font-family:'EB Garamond',serif;font-size:13pt;font-style:italic;"
            "color:rgba(232,220,196,.48);display:block;margin-top:0.8mm;")
    C_RED  = "color:#C05050;font-weight:700;"
    C_GOLD = "color:#D4AF37;font-weight:700;"
    C_GRN  = "color:#7AB547;font-weight:700;"
    PROV   = ("font-family:'EB Garamond',serif;font-size:14.5pt;"
              "color:rgba(232,220,196,.82);line-height:1.46;")
    return (
        f'<div class="page new-canc">'
        f'<img class="pg-logo" src="file://{LOGO}" alt="">'
        f'<img class="logo-wm" src="file://{LOGO}" alt="">'
        f'<div class="canc-h" style="color:#D4AF37;">Terms &amp; Conditions</div>'
        f'<div class="canc-sub" style="color:rgba(232,220,196,.62);">Cancellation &amp; Refund Policy</div>'
        f'<div class="canc-rule" style="background:linear-gradient(to right,rgba(212,175,55,.65),transparent);"></div>'
        f'<p style="font-family:\'EB Garamond\',serif;font-size:13.5pt;color:rgba(232,220,196,.75);line-height:1.45;margin:0 0 5mm;">'
        f'The following policy applies from the date of written cancellation received by Bidesh &amp; Beyond. '
        f'The &#8377;50,000 booking advance is non-refundable under all circumstances.</p>'

        f'<table style="width:100%;border-collapse:collapse;margin-bottom:5.5mm;">'
        f'<thead><tr>'
        f'<th style="{TH}border-radius:3px 0 0 0;width:38%;">Cancellation Window</th>'
        f'<th style="{TH}text-align:center;width:29%;white-space:nowrap;">&#8377;50,000 Advance</th>'
        f'<th style="{TH}text-align:center;white-space:nowrap;border-radius:0 3px 0 0;">$2,000 USD Final Payment</th>'
        f'</tr></thead>'
        f'<tbody>'
        f'<tr style="{TR_A}">'
        f'<td style="{TD}font-weight:600;">More than 45 days prior</td>'
        f'<td style="{TD}text-align:center;{C_RED}white-space:nowrap;">Non-Refundable</td>'
        f'<td style="{TD}text-align:center;{C_GOLD}">No obligation'
        f'<span style="{SUB}">Not yet due &mdash; nothing collected</span></td>'
        f'</tr>'
        f'<tr style="{TR_B}">'
        f'<td style="{TD}font-weight:600;">30 to 44 days prior</td>'
        f'<td style="{TD}text-align:center;{C_RED}white-space:nowrap;">Non-Refundable</td>'
        f'<td style="{TD}text-align:center;{C_GRN}">50% Refundable'
        f'<span style="{SUB}">~$1,000 refundable (processing &amp; conversion charges applicable)</span></td>'
        f'</tr>'
        f'<tr style="{TR_A}">'
        f'<td style="{TD}font-weight:600;">Less than 30 days<br>'
        f'<span style="font-size:12pt;font-weight:400;color:rgba(232,220,196,.45);">incl. no-show</span></td>'
        f'<td style="{TD}text-align:center;{C_RED}white-space:nowrap;">Non-Refundable</td>'
        f'<td style="{TD}text-align:center;{C_RED}">No refund'
        f'<span style="{SUB}">All commitments fully confirmed</span></td>'
        f'</tr>'
        f'</tbody></table>'

        f'<div style="border-top:1px solid rgba(212,175,55,.40);padding-top:4mm;">'
        f'<div style="font-family:\'Cinzel\',serif;font-size:10pt;font-weight:700;letter-spacing:.20em;color:#D4AF37;text-transform:uppercase;margin-bottom:3mm;">Other Provisions</div>'
        f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:5mm 7mm;">'
        f'<div style="{PROV}"><strong style="color:#D4AF37;">Force Majeure</strong> &mdash; No refund if the safari is disrupted by natural disasters, extreme weather, government orders, civil unrest, airline disruptions, pandemics, or any event beyond our control.</div>'
        f'<div style="{PROV}"><strong style="color:#D4AF37;">Itinerary Changes</strong> &mdash; Bidesh &amp; Beyond reserves the right to alter, substitute or omit any part of the itinerary for safety, wildlife, or operational reasons without liability.</div>'
        f'<div style="{PROV}"><strong style="color:#D4AF37;">Processing &amp; Conversion Charges</strong> &mdash; Any transaction, currency conversion or gateway fees incurred will be deducted from applicable refund amounts.</div>'
        f'<div style="{PROV}"><strong style="color:#D4AF37;">Refund Timeline</strong> &mdash; Approved refunds are processed within 14&ndash;21 working days, subject to banking and payment processing timelines.</div>'
        f'</div></div>'

        f'<div style="margin-top:5mm;border-top:.5px solid rgba(212,175,55,.25);padding-top:4mm;display:flex;justify-content:space-between;align-items:center;">'
        f'<div style="font-family:\'EB Garamond\',serif;font-size:14pt;color:rgba(232,220,196,.58);font-style:italic;">'
        f'To initiate a cancellation, submit a written request to Bidesh &amp; Beyond.<br>Verbal requests are not accepted and will not be processed.</div>'
        f'<div style="text-align:right;flex-shrink:0;margin-left:8mm;">'
        f'<div style="font-family:\'Cinzel\',serif;font-size:9pt;letter-spacing:.18em;color:#D4AF37;text-transform:uppercase;margin-bottom:1mm;">Contact</div>'
        f'<div style="font-family:\'Cinzel Decorative\',serif;font-size:15pt;font-weight:700;color:#F5EFE6;">+917001347896</div>'
        f'</div></div>'
        f'</div>'
    )

# ─── Date + pricing patches ────────────────────────────────────────────────────
REPLACEMENTS = [
    # Cover subtitle
    ("The Great Migration Safari", "Kenya Big Five Safari"),

    # ── Day 05: lunch + journey migration reference ────────────────────────
    ("<b>Lunch:</b> Hot lunch served inside the national park, staying immersed in the wilderness.",
     "<b>Lunch:</b> En route to Masai Mara &mdash; a roadside lunch break as we continue our journey into the wild."),
    ("<b>Journey:</b> Continue towards the legendary Masai Mara &mdash; the home of the Great Migration.",
     "<b>Journey:</b> Continue towards the legendary Masai Mara &mdash; gateway to Africa&rsquo;s greatest wildlife reserve."),

    # ── Day 07: title, body, and all migration-specific activities ─────────
    ("<h2 class=\"d-title\">The Great Migration</h2>",
     "<h2 class=\"d-title\">The Wild Plains &amp; Tanzania Border</h2>"),

    ("Wake before sunrise because today we chase one of nature&rsquo;s greatest spectacles. "
     "Collect packed breakfast from the lodge. Leave by 5:30 AM &mdash; enjoy breakfast inside "
     "the Land Cruiser as we travel into the wilderness.",
     "Wake before sunrise as the golden savannah stirs to life. Collect packed breakfast from "
     "the lodge and leave by 5:30 AM &mdash; enjoy breakfast inside the Land Cruiser as we "
     "drive deep into the heart of the Masai Mara."),

    ("<b>Mara River:</b> Witness millions of wildebeest and zebras crossing from Tanzania &mdash; "
     "the legendary migration in full force.",
     "<b>Tanzania Border:</b> Drive to the Kenya&ndash;Tanzania border &mdash; stand at the edge "
     "of the vast Serengeti ecosystem and gaze across the endless plains of Tanzania."),

    ("<b>Crocodiles:</b> Nature&rsquo;s most dramatic survival story: animals battle strong "
     "currents as crocodiles wait below.",
     "<b>Big Five:</b> Continue deep into the reserve tracking lions, leopards, elephants, "
     "buffaloes &amp; rhinos roaming free across the golden plains."),

    # ── Day 07 background image → Tanzania Border ─────────────────────────
    ("background:url('file:///Users/bickydutta/Brochure Generator/images/kenya/d07.jpg') center 50% / cover no-repeat",
     "background:url('file:///Users/bickydutta/Brochure Generator/images/kenya/Kenya_Tanzania_Border.jpg') center 50% / cover no-repeat"),

    # ── Intro page stat: Great Migration → Tanzania Border ────────────────
    ('<div class="in-stat-n" style="font-size:14pt;line-height:1.3">Great<br>Migration</div>'
     '<div class="in-stat-l" style="margin-top:2mm">Mara River<br>Crossing</div>',
     '<div class="in-stat-n" style="font-size:14pt;line-height:1.3">Tanzania<br>Border</div>'
     '<div class="in-stat-l" style="margin-top:2mm">Exclusive<br>Drive</div>'),

    # Day date labels (d-lbl elements) — Aug 2025 → Oct/Nov 2026
    ("01 August", "27 October"),
    ("02 August", "28 October"),
    ("03 August", "29 October"),
    ("04 August", "30 October"),
    ("05 August", "31 October"),
    ("06 August", "01 November"),
    ("07 August", "02 November"),
    ("08 August", "03 November"),
    ("09 August", "04 November"),
    # Cover dates bar
    ("01 Aug &ndash; 09 Aug, 2025 &nbsp;&middot;&nbsp; 9 Days",
     "27 Oct &ndash; 04 Nov, 2026 &nbsp;&middot;&nbsp; 9 Days"),
    # Intro photo label
    ("Kenya &nbsp;&middot;&nbsp; August 2025",
     "Kenya &nbsp;&middot;&nbsp; October 2026"),
    # Pricing — USD amount
    ("$2,230", "$2,000"),
    # Payment deadline (21 → 30 days); visa references intentionally kept at 21 days
    ("must be paid 21 days before departure",
     "must be paid 30 days before departure"),
    ("forex remittance 21 days before the travel journey",
     "forex remittance 30 days before the travel journey"),

    # ── Brand name: Bidhan Bar Vlogs → Bidesh & Beyond ────────────────────
    ("A curated group safari with Bidhan Bar Vlogs",
     "A curated group safari with Bidesh &amp; Beyond"),
    ("Join Bidhan Bar Vlogs on an unforgettable safari expedition through Kenya&rsquo;s most iconic landscapes, "
     "where every sunrise promises adventure and every sunset tells a story of the wild.",
     "Join Bidesh &amp; Beyond on an unforgettable safari expedition through Kenya&rsquo;s most iconic landscapes, "
     "where every sunrise promises adventure and every sunset tells a story of the wild."),
    ("beyond the control of Bidhan Bar Vlogs and no refunds shall apply.",
     "beyond the control of Bidesh &amp; Beyond and no refunds shall apply."),

    # ── Day 00 — generic departure text ───────────────────────────────────
    ("India &#x203A; Nairobi",
     "Departure Day"),
    ("<b>Depart:</b> From Kolkata via IndiGo (connecting) or from Mumbai via Kenya Airways &amp; other preferred airlines.",
     "<b>Depart:</b> Make your way to your nearest international airport and board your preferred airline to Nairobi &mdash; the adventure begins."),

    # ── Notes page — both contact numbers with WhatsApp icon ──────────────
    ('<div class="ct-l">Bookings &amp; Enquiries</div>',
     '<div class="ct-l" style="margin-bottom:5mm;margin-top:3mm;">Bookings &amp; Enquiries</div>'),
    ('<div class="ct-n">+917001347896</div>',
     # WhatsApp number (Vietnam) FIRST — on top; Indian number below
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
     '<div class="ct-n">+917001347896</div>'),
]


def build():
    global _hotel_photo_paths
    print("Compressing hotel photos…")
    _hotel_photo_paths = prep_hotel_photos()

    html = ext.build()
    html = html.replace("+91 70037 99172", "+917001347896")
    html = html.replace("+917003799172", "+917001347896")
    for old, new in REPLACEMENTS:
        count = html.count(old)
        if count == 0:
            print(f"  Warning: '{old}' not found in HTML")
        else:
            html = html.replace(old, new)
            print(f"  Replaced {count}× '{old}'")

    # ── Inject extra CSS (first </style> tag is the shared base styles block) ─
    html = html.replace("</style>", f"{NEW_CSS}</style>", 1)

    # ── Replace old pricing page + inject new cancellation page after it ──────
    pricing_start = html.find('<div class="page pricing">')
    if pricing_start == -1:
        print("  Warning: pricing page not found — skipping replacement")
    else:
        pricing_end = _find_page_end(html, pricing_start)
        html = html[:pricing_start] + new_pricing_html() + new_cancellation_html() + html[pricing_end:]
        print("  Replaced pricing page + injected cancellation page")

    # ── Inject hotel stay pages after their respective check-in days ──────────
    # Inject in reverse day order so earlier injections don't shift positions
    for day_num, hotel_fn in [("05", hotel_mara), ("04", hotel_naivasha),
                               ("02", hotel_amboseli), ("01", hotel_nairobi)]:
        html = _inject_after_day(html, day_num, hotel_fn())
        print(f"  Injected hotel page after Day {day_num}")

    return html


async def main():
    print("Building Kenya 27 Oct – 04 Nov 2026 HTML…")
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
