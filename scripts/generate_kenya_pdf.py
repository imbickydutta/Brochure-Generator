#!/usr/bin/env python3
"""Kenya Safari Brochure — mobile 9:16 portrait, 210×375mm.

IMAGES: Drop your photos into  images/kenya/  as:
  cover.jpg  intro.jpg  logo.jpg
  d00.jpg  d01.jpg  d02.jpg  d03.jpg  d04.jpg
  d05.jpg  d06.jpg  d07.jpg  d08.jpg

While images are missing the script uses warm safari gradient placeholders.
Re-run once images are in place — no other changes needed.
"""
import asyncio, os
from pathlib import Path
from playwright.async_api import async_playwright

OUT  = "/Users/bickydutta/Brochure Generator/Kenya_v2.pdf"
TMP  = "/private/tmp/kenya_brochure.html"
IMGS = "/Users/bickydutta/Brochure Generator/images/kenya"
FNTS = "/Users/bickydutta/Brochure Generator/fonts"

W, H = "210mm", "375mm"

# ── Placeholder gradients (warm safari palette, used when image file missing) ─
PH = {
    "cover": "linear-gradient(160deg,#4A2800 0%,#2D1500 35%,#1A1200 65%,#0D0D0D 100%)",
    "intro": "linear-gradient(to bottom,#3D2200 0%,#1A1100 55%,#0D0D0D 100%)",
    "logo":  "transparent",
    "d00":   "linear-gradient(to bottom,#080814 0%,#151530 45%,#1A1A1A 100%)",
    "d01":   "linear-gradient(160deg,#0A1A08 0%,#152B00 40%,#1A1A1A 100%)",
    "d02":   "linear-gradient(to bottom,#3D2A00 0%,#5C3D00 30%,#1A0F00 65%,#0D0D0D 100%)",
    "d03":   "linear-gradient(to bottom,#5C3000 0%,#3D1A00 40%,#1A1100 70%,#0D0D0D 100%)",
    "d04":   "linear-gradient(160deg,#00181A 0%,#0D2B2B 35%,#0A1A0D 65%,#0D0D0D 100%)",
    "d05":   "linear-gradient(160deg,#2D0A0A 0%,#1A0A0A 45%,#1A1500 75%,#0D0D0D 100%)",
    "d06":   "linear-gradient(to bottom,#2D1F00 0%,#5A3D00 30%,#1A1400 65%,#0D0D0D 100%)",
    "d07":   "linear-gradient(to bottom,#3D1500 0%,#5C2800 30%,#1A1200 65%,#0D0D0D 100%)",
    "d08":   "linear-gradient(160deg,#3D0E00 0%,#1A0C00 40%,#0D1A0D 72%,#0D0D0D 100%)",
}

def K(name):
    """File URL for a Kenya image, or None if file does not exist yet."""
    p = f"{IMGS}/{name}.jpg"
    return f"file://{p}" if os.path.exists(p) else None

def BG(name, pos="center 50%"):
    """CSS background property — real image when available, gradient otherwise."""
    url = K(name)
    if url:
        return f"background:url('{url}') {pos} / cover no-repeat"
    return f"background:{PH.get(name,'linear-gradient(to bottom,#2D1A00,#0D0D0D)')}"

# ── Day-by-day itinerary data ─────────────────────────────────────────────────
# (num, date_label, location, title, body, [(act_label, act_text)…], img_key, bg_pos)
DAYS = [
    ("00", "01 August", "India &rarr; Nairobi",
     "The Journey Begins",
     "The adventure begins long before the first safari. Today marks the start of your extraordinary journey towards the wild heart of East Africa. Make your way to the airport and board your international flight to Nairobi &mdash; the vibrant gateway to Kenya&rsquo;s legendary safari landscapes.",
     [("Depart", "From Kolkata via IndiGo (connecting) or from Mumbai via Kenya Airways &amp; other preferred airlines."),
      ("Note",   "International flights are not included in the trip cost and should be booked separately."),
      ("Tonight","You travel through the night towards the safari capital of East Africa &mdash; Nairobi.")],
     "d00", "center 50%"),

    ("01", "02 August", "Nairobi",
     "Welcome to Kenya",
     "As the golden African morning arrives, your flight lands in Nairobi. After immigration and customs, meet our local representatives and safari guides outside the arrival hall.",
     [("Transfer",  "Luxury hotel check-in in Nairobi. Standard check-in time is 1:00 PM &mdash; freshen up and relax."),
      ("Afternoon", "Visit the world-famous Giraffe Centre &mdash; hand-feed the majestic Rothschild giraffes up close."),
      ("Dinner",    "Welcome dinner together &mdash; meet your fellow travellers and begin the Kenyan safari adventure."),
      ("Overnight", "Nairobi.")],
     "d01", "center 40%"),

    ("02", "03 August", "Nairobi &rarr; Amboseli",
     "Into the Wild",
     "After breakfast, check out and load your luggage into brand-new 4&times;4 Land Cruisers &mdash; your safari companions for the adventure ahead. We journey towards the legendary Amboseli National Park, approximately 220 km and 4&ndash;5 hours drive.",
     [("En Route",  "Witness Kenya&rsquo;s changing landscapes &mdash; local villages, open plains, and everyday African life."),
      ("Check-in",  "Arrive at your beautiful safari lodge surrounded by wilderness. Enjoy a delicious lunch."),
      ("Safari",    "Evening game drive inside Amboseli &mdash; famous for its spectacular views of Mount Kilimanjaro."),
      ("Bonfire",   "Return to the lodge, relax under the African sky, and enjoy a cozy bonfire dinner."),
      ("Overnight", "Amboseli National Park.")],
     "d02", "center 35%"),

    ("03", "04 August", "Amboseli National Park",
     "Wild Majesty of Amboseli",
     "Wake up early and witness one of Africa&rsquo;s most magical moments &mdash; sunrise over Amboseli with the mighty Mount Kilimanjaro standing proudly in the background. A scene straight out of a dream.",
     [("Full Day",  "Explore deeper into Amboseli National Park searching for elephants, zebras, wildebeests, and lions."),
      ("Picnic",    "Packed lunch boxes today &mdash; enjoy your meal surrounded by endless savannah landscapes."),
      ("Evening",   "Relax by the pool, enjoy the bar, or simply watch the peaceful sunset over Amboseli."),
      ("Dinner",    "Farewell dinner celebrating your incredible safari memories from this iconic national park."),
      ("Overnight", "Amboseli National Park.")],
     "d03", "center 30%"),

    ("04", "05 August", "Amboseli &rarr; Lake Naivasha",
     "Into the Heart of the Rift Valley",
     "Rise and shine! After breakfast, check out and embark on a scenic drive through the breathtaking landscapes of Kenya towards the beautiful lakeside paradise of Lake Naivasha in the Great Rift Valley.",
     [("Drive",     "Enjoy the changing landscapes as Kenya reveals a different side of her beauty through the Rift Valley."),
      ("Check-in",  "Arrive at Lake Naivasha Safari Lodge. Settle in, freshen up, and enjoy a delicious lunch."),
      ("Cycling",   "Evening adventure at Hell&rsquo;s Gate National Park &mdash; cycle through dramatic cliffs and volcanic landscapes."),
      ("Sunset",    "The magic of Hell&rsquo;s Gate at dusk &mdash; adventure, nature, and beauty of the Rift Valley together."),
      ("Overnight", "Lake Naivasha Safari Lodge.")],
     "d04", "center 45%"),

    ("05", "06 August", "Naivasha &rarr; Nakuru &rarr; Masai Mara",
     "Flamingos, Rhinos &amp; the Road to Mara",
     "After breakfast, complete check-out and head to Lake Nakuru National Park &mdash; one of Kenya&rsquo;s most iconic wildlife destinations, set in the heart of the Great Rift Valley.",
     [("Nakuru",    "Full-day game drive: Rothschild&rsquo;s giraffes, white &amp; black rhinos, buffaloes, zebras, lions &amp; flamingos."),
      ("Lunch",     "Hot lunch served inside the national park, staying immersed in the wilderness."),
      ("Journey",   "Continue towards the legendary Masai Mara &mdash; the home of the Great Migration."),
      ("Arrive",    "Check in at Masai Mara Safari Lodge. Enjoy dinner surrounded by the endless golden plains."),
      ("Overnight", "Masai Mara.")],
     "d05", "center 40%"),

    ("06", "07 August", "Masai Mara National Reserve",
     "A Day in the Wild",
     "Rise early as the wilderness calls. After breakfast, prepare for an unforgettable day inside one of Africa&rsquo;s greatest wildlife destinations. By 6:00 AM, leave the property for an exhilarating morning game drive.",
     [("Morning",   "Early hours are the finest for wildlife viewing &mdash; predators hunt, herds move, the Big Five roam free."),
      ("Bush Picnic","Beautiful picnic lunch in the heart of Masai Mara &mdash; an unforgettable wilderness memory."),
      ("Afternoon", "Continue exploring: elephants, lions, leopards, cheetahs, giraffes, zebras &amp; wildebeest."),
      ("Evening",   "Return to the lodge. Dinner while sharing stories and photographs from your safari moments."),
      ("Overnight", "Masai Mara.")],
     "d06", "center 35%"),

    ("07", "08 August", "Masai Mara National Reserve",
     "The Great Migration",
     "Wake before sunrise because today we chase one of nature&rsquo;s greatest spectacles. Collect packed breakfast from the lodge. Leave by 5:30 AM &mdash; enjoy breakfast inside the Land Cruiser as we travel into the wilderness.",
     [("Mara River", "Witness millions of wildebeest and zebras crossing from Tanzania &mdash; the legendary migration in full force."),
      ("Crocodiles", "Nature&rsquo;s most dramatic survival story: animals battle strong currents as crocodiles wait below."),
      ("Bush Picnic","Unforgettable picnic lunch surrounded by the landscapes of Masai Mara."),
      ("Sundowner",  "Classic African Sundowner &mdash; drinks and snacks watching the golden sunset over the endless savannah."),
      ("Overnight",  "Masai Mara.")],
     "d07", "center 50%"),

    ("08", "09 August", "Mara &rarr; Naivasha &rarr; Nairobi",
     "Farewell to the Wild",
     "Your final morning in the African wilderness &mdash; a beautiful closing chapter of culture, nature, and lifelong memories.",
     [("Masai Village", "Visit a traditional Masai village &mdash; explore their culture, traditions &amp; unique bond with the wild."),
      ("Boat Ride",     "Boat ride across Lake Naivasha &mdash; hippos, rare bird species, and serene lakeside scenery."),
      ("Walking Safari","Guided island walk with a forest ranger &mdash; observe wildlife at remarkably close range."),
      ("Departure",     "Transfer to Jomo Kenyatta Airport or your hotel if extending your stay. The safari ends &mdash; but Kenya stays with you forever.")],
     "d08", "center 45%"),
]

# ── CSS (same premium framework as Egypt brochure, backgrounds via inline style) ─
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
  position:absolute; top:7mm; right:7mm; z-index:20;
  width:14mm; height:14mm; object-fit:contain; opacity:0.28;
}}

/* ── Cover mid-strip ── */
.cv-mid {{ position:absolute; top:53%; left:0; right:0; z-index:12; text-align:center; padding:0 22mm; }}
.cv-mid-rule {{ display:flex; align-items:center; justify-content:center; gap:4mm; }}
.cv-mid-rule-line {{ flex:1; height:.5px; background:rgba(212,175,55,0.35); }}
.cv-mid-diamond {{ width:5px; height:5px; border:.6px solid rgba(212,175,55,0.55); transform:rotate(45deg); flex-shrink:0; }}
.cv-mid-cities {{ font-family:'Cinzel',serif; font-size:7pt; letter-spacing:.45em; color:rgba(232,220,196,0.52); text-transform:uppercase; margin:3.5mm 0; }}

/* ── Cover ── */
.cv-bg  {{ position:absolute; inset:0; }}
/* Gradient: dark at top (text zone) → fully transparent at bottom (lion zone) */
.cv-grad {{
  position:absolute; inset:0;
  background:linear-gradient(to bottom,
    rgba(5,3,0,0.88)  0%,
    rgba(5,3,0,0.80) 12%,
    rgba(5,3,0,0.55) 28%,
    rgba(5,3,0,0.20) 44%,
    rgba(5,3,0,0.04) 56%,
    rgba(5,3,0,0.00) 65%,
    rgba(5,3,0,0.00) 100%);
}}
.cv-f1 {{ position:absolute; inset:8mm;  border:.6px solid rgba(212,175,55,.40); }}
.cv-f2 {{ position:absolute; inset:12mm; border:.3px solid rgba(212,175,55,.18); }}
.cv-f1::before,.cv-f1::after {{
  content:''; position:absolute;
  border-color:rgba(212,175,55,.75); border-style:solid;
}}
.cv-f1::before {{ top:-1.5px;left:-1.5px; width:12mm;height:12mm; border-width:1.5px 0 0 1.5px; }}
.cv-f1::after  {{ bottom:-1.5px;right:-1.5px; width:12mm;height:12mm; border-width:0 1.5px 1.5px 0; }}
/* Text anchored to top */
.cv-cnt {{
  position:absolute; inset:0; z-index:10;
  display:flex; flex-direction:column; align-items:center;
  justify-content:flex-start; padding:20mm 18mm 0; text-align:center;
}}
.cv-logo-tr {{ position:absolute; top:18mm; right:18mm; z-index:20; width:22mm; height:22mm; object-fit:contain; opacity:0.85; }}
.cv-brand  {{ font-family:'Cinzel',serif; font-size:10pt; letter-spacing:.55em; color:rgba(212,175,55,.82); text-transform:uppercase; margin-bottom:5mm; }}
.cv-pre    {{ font-family:'Cinzel',serif; font-size:9pt; letter-spacing:.35em; color:rgba(212,175,55,.60); text-transform:uppercase; margin-bottom:4mm; }}
.cv-title  {{ font-family:'Cinzel Decorative',serif; font-size:58pt; font-weight:900; color:#F5EFE6; letter-spacing:.06em; line-height:1; margin-bottom:3mm; }}
.cv-sub    {{ font-family:'Cinzel',serif; font-size:13pt; letter-spacing:.18em; color:#D4AF37; text-transform:uppercase; margin-bottom:7mm; }}
.cv-rule   {{ width:44mm; height:.5px; background:linear-gradient(to right,transparent,rgba(212,175,55,.7),transparent); margin:0 auto 7mm; }}
.cv-dest   {{ font-family:'Cinzel',serif; font-size:8.5pt; letter-spacing:.38em; color:rgba(240,228,205,.78); text-transform:uppercase; text-shadow:0 1px 6px rgba(0,0,0,.85); margin-bottom:7mm; }}
.cv-dates  {{ font-family:'Manrope',sans-serif; font-size:11.5pt; letter-spacing:.22em; color:rgba(240,228,205,.95); text-transform:uppercase; margin-bottom:4mm; }}
.cv-host   {{ font-family:'Manrope',sans-serif; font-size:10.5pt; font-weight:300; font-style:italic; color:rgba(212,175,55,.72); }}

/* ── Intro ── */
.intro {{ display:flex; flex-direction:column; background:#1A1A1A; }}
.in-img  {{ height:145mm; flex-shrink:0; position:relative; }}
.in-img-ov {{ position:absolute; inset:0; background:linear-gradient(to bottom,rgba(26,26,26,.10) 0%,rgba(26,26,26,.65) 70%,rgba(26,26,26,1) 100%); }}
.in-img-lbl {{ position:absolute; bottom:10mm; left:0; right:0; text-align:center; font-family:'Cinzel',serif; font-size:7pt; letter-spacing:.45em; color:rgba(212,175,55,.55); text-transform:uppercase; }}
.in-body {{ flex:1; padding:12mm 16mm 14mm; display:flex; flex-direction:column; justify-content:space-between; }}
.in-orn {{ display:flex; align-items:center; gap:4mm; margin-bottom:7mm; }}
.in-orn-l {{ flex:1; height:.5px; background:linear-gradient(to right,transparent,#D4AF37); }}
.in-orn-r {{ flex:1; height:.5px; background:linear-gradient(to left,transparent,#D4AF37); }}
.in-orn-d {{ width:6px; height:6px; background:#D4AF37; transform:rotate(45deg); flex-shrink:0; }}
.in-lbl {{ font-family:'Cinzel',serif; font-size:15pt; letter-spacing:.40em; color:#D4AF37; text-transform:uppercase; text-align:center; margin-bottom:8mm; }}
.in-q   {{ font-family:'EB Garamond',serif; font-size:24pt; font-weight:400; font-style:italic; color:#F5EFE6; line-height:1.68; text-align:center; margin-bottom:9mm; }}
.in-p   {{ font-family:'EB Garamond',serif; font-size:19pt; font-weight:400; color:rgba(232,220,196,.85); line-height:1.80; text-align:center; }}
.in-stats {{ display:flex; margin-top:auto; padding-top:10mm; }}
.in-stat  {{ flex:1; text-align:center; padding:7mm 2mm; border:.5px solid rgba(212,175,55,.22); }}
.in-stat+.in-stat {{ border-left:none; }}
.in-stat-n {{ font-family:'Cinzel Decorative',serif; font-size:30pt; font-weight:700; color:#D4AF37; line-height:1; margin-bottom:3mm; }}
.in-stat-l {{ font-family:'Manrope',sans-serif; font-size:12pt; letter-spacing:.12em; color:rgba(232,220,196,.45); text-transform:uppercase; line-height:1.6; }}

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
.d-cnt {{ position:absolute; top:0; bottom:0; left:0; right:0; padding:10mm 18mm; display:flex; flex-direction:column; justify-content:center; align-items:stretch; }}
.d-num-row {{ display:flex; align-items:center; gap:5mm; margin-bottom:5mm; }}
.d-num {{ font-family:'Cinzel',serif; font-weight:700; font-size:96pt; line-height:1; color:rgba(212,175,55,0.28); flex-shrink:0; }}
.d-gold-rule {{ flex:1; height:.5px; background:rgba(212,175,55,0.35); }}
.d-lbl {{ font-family:'Manrope',sans-serif; font-size:12pt; letter-spacing:.18em; color:#D4AF37; text-transform:uppercase; margin-bottom:5mm; }}
.d-title {{ font-weight:700; font-size:48pt; color:#F5EFE6; line-height:1.18; margin-bottom:8mm; text-transform:uppercase; font-family:'Cinzel Decorative',serif; }}
.d-card {{ background:rgba(26,26,26,0.72); border:.5px solid rgba(212,175,55,0.22); padding:9mm 8mm; max-width:92%; margin-left:auto; margin-right:auto; }}
.d-body {{ font-family:'EB Garamond',serif; font-weight:400; font-size:22pt; color:rgba(232,220,196,.90); line-height:1.72; margin-bottom:8mm; }}
.d-body-only {{ margin-bottom:0; }}
.d-acts {{ list-style:none; display:flex; flex-direction:column; gap:6mm; }}
.d-acts li {{ display:flex; align-items:flex-start; gap:4mm; font-family:'EB Garamond',serif; font-size:21pt; color:rgba(232,220,196,.82); line-height:1.62; }}
.d-dot {{ color:#D4AF37; flex-shrink:0; font-size:21pt; margin-top:-.5mm; }}
.d-acts li b {{ color:#F5EFE6; font-weight:700; font-family:'Cinzel',serif; font-size:16pt; letter-spacing:.04em; }}
.d-brd {{ margin-top:8mm; font-family:'Cinzel',serif; font-size:7pt; letter-spacing:.50em; color:rgba(212,175,55,.22); text-transform:uppercase; text-align:center; }}

/* ── Trip Price & Booking Details ── */
.pricing {{ background:#1A1A1A; display:flex; flex-direction:column; justify-content:center;
  padding:14mm 16mm; position:relative; }}
.pr-wm  {{ position:absolute; inset:0; opacity:.06; background-size:cover !important; }}
.pr-cnt {{ position:relative; z-index:1; width:100%; }}
.pr-pg-title {{ font-family:'Cinzel Decorative',serif; font-size:19pt; font-weight:700;
  color:#F5EFE6; margin-bottom:3mm; }}
.pr-pg-rule {{ width:100%; height:.5px;
  background:linear-gradient(to right,rgba(212,175,55,.70),transparent); margin-bottom:6mm; }}
.pr-sections {{ display:flex; flex-direction:column; width:100%; }}
.pr-sec {{ padding:5mm 0; border-bottom:.5px solid rgba(212,175,55,.18); }}
.pr-sec:last-child {{ border-bottom:none; padding-bottom:0; }}
.pr-sec-lbl {{ font-family:'Cinzel',serif; font-size:9pt; font-weight:700;
  letter-spacing:.14em; color:#D4AF37; text-transform:uppercase; margin-bottom:2mm; }}
.pr-sec-txt {{ font-family:'EB Garamond',serif; font-size:14.5pt;
  color:rgba(232,220,196,.82); line-height:1.58; }}

/* ── Inclusions / Exclusions ── */
.inc {{ background:#1A1A1A; padding:16mm 14mm 14mm; display:flex; flex-direction:column; }}
.inc-h   {{ font-family:'Cinzel',serif; font-size:12pt; letter-spacing:.45em; color:#D4AF37; text-transform:uppercase; text-align:center; margin-bottom:4mm; }}
.inc-sub {{ font-family:'Cinzel Decorative',serif; font-size:30pt; font-weight:700; color:#F5EFE6; text-align:center; margin-bottom:6mm; }}
.inc-rule {{ width:34mm; height:.5px; background:linear-gradient(to right,transparent,rgba(212,175,55,.7),transparent); margin:0 auto 12mm; }}
.inc-col-t {{ font-family:'Cinzel',serif; font-size:13pt; letter-spacing:.28em; color:#D4AF37; text-transform:uppercase; padding-bottom:5mm; margin-bottom:7mm; border-bottom:.5px solid rgba(212,175,55,.28); }}
.inc-list {{ list-style:none; display:flex; flex-direction:column; gap:8mm; flex:1; }}
.inc-list li {{ display:flex; gap:4mm; align-items:flex-start; font-family:'EB Garamond',serif; font-size:19pt; color:rgba(232,220,196,.80); line-height:1.60; }}
.it {{ color:#D4AF37; flex-shrink:0; font-size:19pt; margin-top:.5mm; }}
.ix {{ color:rgba(180,120,30,.65); flex-shrink:0; font-size:19pt; margin-top:.5mm; line-height:1; }}

/* ── Cancellation Policy ── */
.canc {{ background:#111; padding:14mm 14mm 10mm; display:flex; flex-direction:column; }}
.canc-h   {{ font-family:'Cinzel',serif; font-size:12pt; letter-spacing:.45em; color:#D4AF37; text-transform:uppercase; text-align:center; margin-bottom:4mm; }}
.canc-sub {{ font-family:'Cinzel Decorative',serif; font-size:26pt; font-weight:700; color:#F5EFE6; text-align:center; margin-bottom:3mm; }}
.canc-rule {{ width:34mm; height:.5px; background:linear-gradient(to right,transparent,rgba(212,175,55,.7),transparent); margin:0 auto 9mm; }}
.canc-note {{ font-family:'EB Garamond',serif; font-size:17pt; color:rgba(232,220,196,.60); line-height:1.68; text-align:center; margin-bottom:10mm; }}
.canc-tiers {{ display:flex; flex-direction:column; gap:0; flex:1; justify-content:space-evenly; }}
.canc-tier  {{ padding:10mm 10mm; border-left:3px solid; background:rgba(245,239,230,.022); }}
.canc-tier.green {{ border-color:rgba(80,180,100,.65); }}
.canc-tier.gold  {{ border-color:rgba(212,175,55,.75); }}
.canc-tier.red   {{ border-color:rgba(200,60,60,.55); }}
.canc-tier-hd {{ display:flex; align-items:center; gap:3mm; margin-bottom:3.5mm; }}
.canc-icon {{ font-size:17pt; flex-shrink:0; line-height:1; }}
.canc-icon.green {{ color:rgba(80,200,110,.90); }}
.canc-icon.gold  {{ color:#D4AF37; }}
.canc-icon.red   {{ color:rgba(210,70,70,.85); }}
.canc-window {{ font-family:'Manrope',sans-serif; font-size:13.5pt; font-weight:600; color:#F5EFE6; }}
.canc-refund {{ font-family:'Cinzel',serif; font-size:22pt; font-weight:700; color:rgba(232,220,196,.92); line-height:1.3; margin-bottom:3mm; }}
.canc-desc   {{ font-family:'EB Garamond',serif; font-size:17pt; color:rgba(232,220,196,.58); line-height:1.62; }}

/* ── Notes pages ── */
.notes {{ background:#111; padding:14mm; display:flex; flex-direction:column; }}
.notes-h {{ font-family:'Cinzel',serif; font-size:14pt; letter-spacing:.45em; color:#D4AF37; text-transform:uppercase; text-align:center; margin-bottom:11mm; }}
.nl {{ list-style:none; display:flex; flex-direction:column; gap:6mm; flex:1; }}
.nl li {{ padding:6mm 7mm; border-left:2px solid rgba(212,175,55,.30); background:rgba(212,175,55,.022); }}
.nl li strong {{ display:block; margin-bottom:3mm; font-family:'Manrope',sans-serif; font-size:15pt; font-weight:600; color:#F5EFE6; letter-spacing:.04em; }}
.nl li p {{ font-family:'EB Garamond',serif; font-size:17pt; color:rgba(232,220,196,.70); line-height:1.72; }}
.ct {{ border:.5px solid rgba(212,175,55,.30); padding:9mm; text-align:center; margin-top:9mm; }}
.ct-l {{ font-family:'Cinzel',serif; font-size:11pt; letter-spacing:.40em; color:#D4AF37; text-transform:uppercase; margin-bottom:4.5mm; }}
.ct-n {{ font-family:'Cinzel',serif; font-size:30pt; font-weight:700; color:#F5EFE6; letter-spacing:.03em; margin-bottom:3mm; }}
.ct-s {{ font-family:'Manrope',sans-serif; font-size:10pt; letter-spacing:.18em; color:rgba(232,220,196,.35); text-transform:uppercase; }}
"""

# ── Page builders ─────────────────────────────────────────────────────────────

def cover():
    logo_src = K('logo') or ""
    logo_img = f'<img class="cv-logo-tr" src="{logo_src}" alt="">' if logo_src else ""
    return f"""<div class="page">
  <div class="cv-bg" style="{BG('cover','center 68%')}"></div>
  <div class="cv-grad"></div>
  <div class="cv-f1"></div><div class="cv-f2"></div>
  {logo_img}
  <div class="cv-cnt">
    <div class="cv-brand">Bidesh &amp; Beyond</div>
    <div class="cv-pre">Presents</div>
    <h1 class="cv-title">KENYA</h1>
    <div class="cv-sub">The Great Migration Safari</div>
    <div class="cv-rule"></div>
    <div class="cv-dest">Nairobi &nbsp;&middot;&nbsp; Amboseli &nbsp;&middot;&nbsp; Naivasha &nbsp;&middot;&nbsp; Nakuru &nbsp;&middot;&nbsp; Masai Mara</div>
    <div class="cv-rule"></div>
    <div class="cv-dates">01 Aug &ndash; 09 Aug, 2025 &nbsp;&middot;&nbsp; 9 Days</div>
    <div class="cv-host">A curated group safari with Bidhan Bar Vlogs</div>
  </div>
</div>"""


def intro():
    logo_src = K('logo') or ""
    logo_img = f'<img class="pg-logo" src="{logo_src}" alt="">' if logo_src else ""
    return f"""<div class="page intro">
  {logo_img}
  <div class="in-img" style="{BG('d07','center 40%')}">
    <div class="in-img-ov"></div>
    <div class="in-img-lbl">Kenya &nbsp;&middot;&nbsp; August 2025</div>
  </div>
  <div class="in-body">
    <div>
      <div class="in-orn">
        <div class="in-orn-l"></div><div class="in-orn-d"></div><div class="in-orn-r"></div>
      </div>
      <div class="in-lbl">Into the Heart of Africa</div>
      <p class="in-q">&ldquo;Golden savannahs stretching endlessly towards the horizon, the thunder of hooves across the legendary plains of Masai Mara &mdash; this is Africa in its purest form.&rdquo;</p>
      <p class="in-p">Join Bidhan Bar Vlogs on an unforgettable safari expedition through Kenya&rsquo;s most iconic landscapes, where every sunrise promises adventure and every sunset tells a story of the wild.</p>
    </div>
    <div class="in-stats">
      <div class="in-stat"><div class="in-stat-n">9</div><div class="in-stat-l">Days of<br>Safari</div></div>
      <div class="in-stat"><div class="in-stat-n">5</div><div class="in-stat-l">National Parks<br>&amp; Reserves</div></div>
      <div class="in-stat"><div class="in-stat-n">Big<br><span style="font-size:18pt">Five</span></div><div class="in-stat-l" style="margin-top:2mm">Wildlife<br>Experience</div></div>
      <div class="in-stat"><div class="in-stat-n" style="font-size:14pt;line-height:1.3">Great<br>Migration</div><div class="in-stat-l" style="margin-top:2mm">Mara River<br>Crossing</div></div>
    </div>
  </div>
</div>"""


def day_page(num, date_lbl, loc, title, body, acts, img_key, bg_pos):
    logo_src = K('logo') or ""
    logo_img = f'<img class="pg-logo" src="{logo_src}" alt="">' if logo_src else ""
    acts_html = "".join(
        f'<li><span class="d-dot">&#8226;</span><span><b>{lbl}:</b> {txt}</span></li>\n'
        for lbl, txt in acts
    )
    acts_block = f'<ul class="d-acts">{acts_html}</ul>' if acts else ""
    body_cls   = "d-body" if acts else "d-body d-body-only"
    return f"""<div class="page day">
  <div class="d-bg" style="{BG(img_key, bg_pos)}"></div>
  <div class="d-grad"></div>
  {logo_img}
  <div class="d-cnt">
    <div class="d-num-row">
      <span class="d-num">{num}</span>
      <div class="d-gold-rule"></div>
    </div>
    <div class="d-lbl">{date_lbl} &nbsp;|&nbsp; {loc}</div>
    <h2 class="d-title">{title}</h2>
    <div class="d-card">
      <p class="{body_cls}">{body}</p>
      {acts_block}
    </div>
    <div class="d-brd">Bidesh &amp; Beyond &nbsp;&middot;&nbsp; Kenya Safari 2025</div>
  </div>
</div>"""


def pricing():
    logo_src = K('logo') or ""
    logo_img = f'<img class="pg-logo" src="{logo_src}" alt="">' if logo_src else ""
    return f"""<div class="page pricing">
  {logo_img}
  <div class="pr-wm" style="{BG('d06','center 40%')}"></div>
  <div class="pr-cnt">
    <div class="pr-pg-title">Trip Price &amp; Booking Details</div>
    <div class="pr-pg-rule"></div>
    <div class="pr-sections">
      <div class="pr-sec">
        <div class="pr-sec-lbl">Total Trip Price</div>
        <div class="pr-sec-txt">&#8377;50,000 (Non-Refundable Booking Advance) + $2,230 USD Final Payment</div>
      </div>
      <div class="pr-sec">
        <div class="pr-sec-lbl">Final Payment Deadline</div>
        <div class="pr-sec-txt">Balance amount must be paid 21 days before departure.</div>
      </div>
      <div class="pr-sec">
        <div class="pr-sec-lbl">Payment Structure</div>
        <div class="pr-sec-txt">For booking the seat: &#8377;50,000 (Non-Refundable Booking Advance). Remaining final payment of $2,230 USD to be paid through forex remittance 21 days before the travel journey.</div>
      </div>
      <div class="pr-sec">
        <div class="pr-sec-lbl">Cancellation Policy</div>
        <div class="pr-sec-txt">The booking amount of &#8377;50,000 is strictly Non-Refundable. No cancellation amount or refund will be given if the guest wants to cancel after paying the final amount.</div>
      </div>
      <div class="pr-sec">
        <div class="pr-sec-lbl">Advance Booking &amp; Enquiries</div>
        <div class="pr-sec-txt">+91 70037 99172<br>+84 38 215 4314 (WhatsApp available)</div>
      </div>
      <div class="pr-sec">
        <div class="pr-sec-lbl">Documents Required for Booking</div>
        <div class="pr-sec-txt">Please send a scanned copy of your passport (first &amp; last page) along with the booking amount.</div>
      </div>
      <div class="pr-sec">
        <div class="pr-sec-lbl">Visa Information</div>
        <div class="pr-sec-txt">Your Kenya ETA visa will be issued 21 days before departure.</div>
      </div>
    </div>
  </div>
</div>"""


def inclusions():
    inc = [
        "Airport transfers in Kenya &mdash; all arrivals, departures &amp; inter-lodge transfers.",
        "Luxury accommodation in selected 4&#9733; &amp; 5&#9733; safari lodges and hotels.",
        "Stays in Nairobi, Amboseli, Lake Naivasha, and Masai Mara.",
        "Brand-new 4&times;4 Land Cruiser safari vehicles throughout the trip.",
        "Daily breakfast, lunch &amp; dinner as specified in the itinerary.",
        "National park and reserve entrance fees.",
        "Professional English-speaking safari driver-guides.",
        "Wilderness picnic lunches in Amboseli &amp; Masai Mara.",
        "Classic African Sundowner experience in Masai Mara.",
        "Kenya ETA tourist visa assistance.",
        "Experienced Bengali trip managers from India throughout the journey.",
    ]
    il = "\n".join(f'<li><span class="it">&#10022;</span>{x}</li>' for x in inc)
    logo_src = K('logo') or ""
    logo_img = f'<img class="pg-logo" src="{logo_src}" alt="">' if logo_src else ""
    return f"""<div class="page inc">
  {logo_img}
  <div class="inc-h">Safari Package</div>
  <div class="inc-sub">What&rsquo;s Included</div>
  <div class="inc-rule"></div>
  <div class="inc-col-t">All of the following is covered in your package</div>
  <ul class="inc-list">{il}</ul>
</div>"""


def exclusions():
    exc = [
        "International &amp; domestic flights from India &mdash; to be arranged independently.",
        "Optional Hot Air Balloon Safari over Masai Mara.",
        "Tips &amp; Gratuities &mdash; approximately USD $50 per person total (expected by local staff).",
        "Personal expenses &mdash; shopping, laundry &amp; miscellaneous.",
        "Packaged drinking water throughout the journey.",
        "Alcoholic &amp; non-alcoholic beverages.",
        "Additional hotel charges &mdash; Wi-Fi, minibar, tea, coffee &amp; soft drinks.",
        "Comprehensive travel &amp; medical insurance (strongly recommended).",
        "Washroom usage fees during road transfers.",
        "Anything not specifically mentioned under Inclusions.",
    ]
    el = "\n".join(f'<li><span class="ix">&ndash;</span>{x}</li>' for x in exc)
    logo_src = K('logo') or ""
    logo_img = f'<img class="pg-logo" src="{logo_src}" alt="">' if logo_src else ""
    return f"""<div class="page inc">
  {logo_img}
  <div class="inc-h">Safari Package</div>
  <div class="inc-sub">What&rsquo;s Excluded</div>
  <div class="inc-rule"></div>
  <div class="inc-col-t">The following are not covered and are the traveller&rsquo;s responsibility</div>
  <ul class="inc-list">{el}</ul>
</div>"""


def cancellation():
    logo_src = K('logo') or ""
    logo_img = f'<img class="pg-logo" src="{logo_src}" alt="">' if logo_src else ""
    return f"""<div class="page canc">
  {logo_img}
  <div class="canc-h">Terms &amp; Conditions</div>
  <div class="canc-sub">Cancellation Policy</div>
  <div class="canc-rule"></div>
  <p class="canc-note">We understand that travel plans may sometimes change unexpectedly. To ensure smooth coordination of safaris, lodges, national park entries &amp; all arrangements, the following policy applies.</p>
  <div class="canc-tiers">
    <div class="canc-tier red" style="border-color:rgba(180,130,30,.70);background:rgba(212,175,55,.04);">
      <div class="canc-tier-hd">
        <span class="canc-icon" style="color:#D4AF37;">&#9888;</span>
        <span class="canc-window">Booking Advance &mdash; &#8377;50,000</span>
      </div>
      <div class="canc-refund" style="color:#D4AF37;">Non-Refundable</div>
      <div class="canc-desc">The &#8377;50,000 booking advance is non-refundable under any circumstances, regardless of the date of cancellation.</div>
    </div>
    <div class="canc-tier gold">
      <div class="canc-tier-hd">
        <span class="canc-icon gold">&#9679;</span>
        <span class="canc-window">30 &ndash; 59 days before departure</span>
      </div>
      <div class="canc-refund">50% Refund</div>
      <div class="canc-desc">50% refund of the USD balance amount paid (excluding the booking advance).</div>
    </div>
    <div class="canc-tier red">
      <div class="canc-tier-hd">
        <span class="canc-icon red">&#10007;</span>
        <span class="canc-window">29 days to 1 day before departure</span>
      </div>
      <div class="canc-refund">No Refund</div>
      <div class="canc-desc">No refund applicable. Safari lodges, national park bookings &amp; all operational arrangements have already been committed.</div>
    </div>
  </div>
</div>"""


def safari_notes():
    logo_src = K('logo') or ""
    logo_img = f'<img class="pg-logo" src="{logo_src}" alt="">' if logo_src else ""
    return f"""<div class="page notes">
  {logo_img}
  <div class="notes-h">Safari Experience &mdash; Reality Check</div>
  <ul class="nl">
    <li>
      <strong>Wildlife Sightings Are Never Guaranteed</strong>
      <p>A safari in Kenya is a wildlife expedition into natural habitats, not a controlled show. While Masai Mara, Amboseli, and Lake Nakuru are among Africa&rsquo;s finest reserves, animals move freely across vast ecosystems and their behavior is governed by nature alone.</p>
    </li>
    <li>
      <strong>Physical Requirements</strong>
      <p>Safari travel involves early morning departures (as early as 5:30 AM), long game drives across rugged terrain, extended hours inside safari vehicles, and variable weather including dust, wind, or sudden rain.</p>
    </li>
    <li>
      <strong>Punctuality Is Essential</strong>
      <p>National parks in Kenya operate under fixed gate timings strictly regulated by authorities. If a guest fails to report on time, the group may proceed without them. Missed activities cannot be reimbursed.</p>
    </li>
    <li>
      <strong>Itinerary &amp; Force Majeure</strong>
      <p>In the event of natural disasters, extreme weather, wildlife-related restrictions, government orders, airline disruptions, or security advisories, portions of the itinerary may be adjusted. Such changes are beyond the control of Bidhan Bar Vlogs and no refunds shall apply.</p>
    </li>
  </ul>
</div>"""


def notes():
    logo_src = K('logo') or ""
    logo_img = f'<img class="pg-logo" src="{logo_src}" alt="">' if logo_src else ""
    return f"""<div class="page last notes">
  {logo_img}
  <div class="notes-h">Important Information</div>
  <ul class="nl">
    <li>
      <strong>Visa</strong>
      <p>Kenya ETA visa will be issued approximately 21 days before departure. Bidesh and Beyond will assist with the process. Ensure your passport is valid for at least 6 months beyond the travel date.</p>
    </li>
    <li>
      <strong>Travel &amp; Medical Insurance</strong>
      <p>Guests are strongly advised to obtain comprehensive travel and medical insurance covering trip interruptions, international travel disruptions, medical emergencies, and evacuation. This is not included in the package.</p>
    </li>
    <li>
      <strong>Group Discipline</strong>
      <p>Group travel requires adherence to scheduled timings. Guests who voluntarily skip an activity or remain behind will not have meals, transport, or activities arranged or reimbursed outside the confirmed program.</p>
    </li>
    <li>
      <strong>The Objective of This Journey</strong>
      <p>Not only to spot wildlife, but to immerse in Kenya&rsquo;s breathtaking ecosystems, dramatic savannah landscapes, and unique cultural heritage. Approach with patience, curiosity, and a spirit of adventure.</p>
    </li>
  </ul>
  <div class="ct">
    <div class="ct-l">Bookings &amp; Enquiries</div>
    <div class="ct-n">+91 70037 99172</div>
    <div class="ct-s">Spaces are limited &nbsp;&middot;&nbsp; Bidesh and Beyond</div>
  </div>
</div>"""


def build():
    pages = [cover(), intro()]
    for num, date_lbl, loc, title, body, acts, img_key, bg_pos in DAYS:
        pages.append(day_page(num, date_lbl, loc, title, body, acts, img_key, bg_pos))
    pages += [pricing(), inclusions(), exclusions(), cancellation(), safari_notes(), notes()]
    return f"""<!DOCTYPE html><html lang="en"><head>
<meta charset="utf-8">
<title>Kenya Safari 2025 &mdash; Bidesh &amp; Beyond</title>
<style>{CSS}</style>
</head><body>{"".join(pages)}</body></html>"""


async def main():
    os.makedirs(IMGS, exist_ok=True)
    # Copy logo from Egypt images if available and not yet in Kenya folder
    logo_dst = f"{IMGS}/logo.jpg"
    if not os.path.exists(logo_dst):
        egypt_logo = "/Users/bickydutta/Brochure Generator/images/opt/logo.jpg"
        if os.path.exists(egypt_logo):
            import shutil
            shutil.copy2(egypt_logo, logo_dst)
            print(f"Copied logo from Egypt images → {logo_dst}")

    Path(TMP).write_text(build(), encoding="utf-8")
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 794, "height": 1414})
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
