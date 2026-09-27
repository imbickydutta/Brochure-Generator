#!/usr/bin/env python3
"""Bali Brochure — A4 (210 × 297mm).
Bali + Nusa Penida Group Tour — Bidesh & Beyond, Oct–Nov 2026.
Light tropical theme: teal (#0A6E8A) + gold (#C69A3A) on warm ivory info pages.
Same CSS architecture as generate_egypt_a4.py (ka4.CSS base + EXTRA_CSS overrides).
"""
import asyncio, os
from pathlib import Path
from playwright.async_api import async_playwright
import generate_kenya_a4 as ka4   # provides ka4.CSS, ka4.W, ka4.H

BASE = "/Users/bickydutta/Brochure Generator"
OUT  = f"{BASE}/output/bali/Bali_A4.pdf"
TMP  = "/private/tmp/bali_a4.html"
IMGS = f"{BASE}/images/bali/pages"
FNTS = f"{BASE}/fonts"
LOGO = f"{BASE}/images/kenya/logov3_nobg_600.png"

W, H = ka4.W, ka4.H   # "210mm", "297mm"

def I(name): return f"file://{IMGS}/{name}.jpg"

# ─── Itinerary ────────────────────────────────────────────────────────────────
# (num, date_lbl, loc, title, body, [(label, text)…], img_key, bg_pos, font)
DAYS = [
    ("00", "Oct 25, 2026", "Kolkata → Bali", "The Journey Begins",
     "Meet your fellow travellers at Netaji Subhas Chandra Bose International Airport and get ready for the adventure of a lifetime. Complete check-in formalities together and depart for the Island of Gods via your connecting flight. An overnight journey filled with excitement and anticipation for the tropical paradise that awaits.",
     [], "d00", "center 25%", "cormorant"),

    ("01", "Oct 26, 2026", "Arrival · Bali", "Welcome to the Island of Gods",
     "Touch down at Ngurah Rai International Airport and feel Bali's warm tropical embrace. Our local representatives greet you with traditional flower garlands before transferring you to your 4★/5★ hotel. Spend the afternoon relaxing and soaking in Bali's magical atmosphere before gathering for a lavish welcome dinner where lifelong friendships begin.",
     [("Arrival",        "Ngurah Rai International Airport &mdash; flower garland welcome by local representatives."),
      ("Check-in",       "Transfer to your 4&#9733;/5&#9733; hotel &mdash; relax and unwind after the journey."),
      ("Evening",        "Free time to explore the surroundings and soak in Bali&rsquo;s tropical magic."),
      ("Welcome Dinner", "Lavish group dinner together &mdash; the perfect start to an unforgettable journey.")],
     "d01", "center 55%", "cormorant"),

    ("02", "Oct 27, 2026", "Bedugul · Bali", "Highlands, Rice Terraces &amp; the Swing",
     "Begin the day at the iconic Tegalalang Rice Terraces where layers of emerald-green paddies cascade down Bali's hillsides. Try the legendary Bali Swing soaring above the jungle canopy, then capture magic at the Handara Gate. The afternoon ascends into Bedugul's cool misty highlands to visit the floating Ulun Danu Temple on serene Lake Beratan.",
     [("Tegalalang",   "Bali&rsquo;s most iconic rice terraces &mdash; cascading emerald UNESCO-listed landscape."),
      ("Bali Swing",   "Optional &mdash; swing above the jungle canopy for breathtaking aerial photographs."),
      ("Handara Gate", "Bali&rsquo;s most iconic photo spot &mdash; majestic gates framing a perfect mountain view."),
      ("Ulun Danu",    "Floating temple on misty Lake Beratan in Bedugul&rsquo;s cool, scenic highlands.")],
     "d02", "center center", "cormorant"),

    ("03", "Oct 28, 2026", "South Bali", "Cliffs, Culture &amp; the Kecak Fire Dance",
     "Explore the dramatic southern coastline with a morning at Nusa Dua for optional water sports, then Melasti Beach with its extraordinary cliffside views and crystal-clear turquoise waters. The evening leads you to Uluwatu Temple perched 70 metres above the Indian Ocean, where the mesmerising Kecak Dance unfolds against a spectacular sunset.",
     [("Nusa Dua",      "Optional water sports &mdash; parasailing, jet ski, banana boat &amp; more."),
      ("Melasti Beach",  "Dramatic cliffside beach with cinematic viewpoints &amp; crystal-clear ocean."),
      ("Uluwatu Temple", "Sacred sea temple perched on a 70m cliff overlooking the vast Indian Ocean."),
      ("Kecak Dance",    "Mesmerising Ramayana fire dance at sunset &mdash; ocean backdrop, pure magic.")],
     "d03", "center 30%", "cormorant"),

    ("04", "Oct 29, 2026", "Nusa Penida", "Island Paradise &amp; East Coast Gems",
     "An early morning speedboat carries you across turquoise waters to Nusa Penida — Bali's most spectacular offshore island. Check in to your beachfront property and discover the island's jaw-dropping east coast, where clifftop viewpoints, dramatic sea stacks, and hidden white-sand beaches make every frame extraordinary.",
     [("Speedboat",     "Early morning transfer to Nusa Penida across sparkling turquoise channel waters."),
      ("Tree House",    "Famous treetop viewpoint &mdash; a favourite for sunrise and landscape photography."),
      ("Atuh Beach",    "Dramatic cliffside beach with striking limestone sea stacks rising from the sea."),
      ("Diamond Beach", "World-famous pristine white sand cradled between towering emerald cliffs.")],
     "d04", "center 35%", "cormorant"),

    ("05", "Oct 30, 2026", "West Nusa Penida", "Manta Rays &amp; Kelingking",
     "A day of incredible contrasts — from the serenity of your beachfront pool at sunrise to the raw drama of Nusa Penida's legendary west coast. Choose to snorkel alongside majestic manta rays or savour the luxury of your beachfront property. The afternoon reveals Angel's Billabong, Broken Beach, and the iconic Kelingking Beach — Bali's most photographed viewpoint.",
     [("Snorkeling",              "Optional &mdash; swim with majestic manta rays at designated snorkeling points."),
      ("Angel&rsquo;s Billabong", "Natural infinity pool in volcanic rock &mdash; one of nature&rsquo;s most magical formations."),
      ("Broken Beach",            "Dramatic natural archway carved by the ocean into a perfectly framed viewpoint."),
      ("Kelingking Beach",        "Bali&rsquo;s most iconic cliff viewpoint &mdash; T-Rex headland, turquoise beach below.")],
     "d05", "center 20%", "cormorant"),

    ("06", "Oct 31, 2026", "Kintamani · Ubud · Bali", "Volcano Views &amp; Sacred Ubud",
     "Bid farewell to Nusa Penida and return to the Bali mainland for a day packed with natural wonders and cultural treasures. Visit the enchanting Tegenungan Waterfall, taste the world's most exclusive Luwak coffee, then witness the breathtaking panorama of Mount Batur volcano from Kintamani's rim before exploring the vibrant stalls of Ubud Market.",
     [("Tegenungan",    "Stunning jungle waterfall surrounded by lush tropical greenery."),
      ("Luwak Coffee",  "Visit the famous plantation and taste one of the world&rsquo;s rarest, most prized coffees."),
      ("Mount Batur",   "Panoramic volcano and caldera views from Kintamani ridge &mdash; an unforgettable sight."),
      ("Ubud Market",   "Vibrant local market filled with Balinese handicrafts, textiles &amp; handmade souvenirs.")],
     "d06", "center 40%", "cormorant"),

    ("07", "Nov 01, 2026", "Bali", "Free Day &amp; Grand Farewell",
     "Your final full day in Bali belongs entirely to you. Indulge in a traditional Balinese massage, lounge at a world-class beach club, browse boutique cafés, or simply soak by the hotel pool. As the sun sets on our last evening together, the entire group gathers for a Grand Farewell Gala Dinner — music, dancing, laughter, and memories for a lifetime.",
     [("Day at Leisure",   "Spa, beach club, shopping, café hopping &mdash; your Bali, your way."),
      ("Farewell Dinner",  "Grand Gala Dinner with music &amp; dancing &mdash; a joyful celebration of an unforgettable journey.")],
     "d07", "center 30%", "cormorant"),

    ("08", "Nov 02, 2026", "Departure", "Until We Meet Again",
     "After a final breakfast in Bali, take a quiet moment to reflect on nine extraordinary days across emerald rice terraces, volcanic landscapes, hidden island beaches, and clifftop temples. Transfer to Ngurah Rai International Airport carrying a treasure trove of photographs, deep friendships, and memories that will stay with you forever.",
     [], "d08", "center 55%", "cormorant"),
]

# ─── Bali-specific CSS on top of Kenya A4 base ────────────────────────────────
EXTRA_CSS = f"""
@font-face {{
  font-family:'Cormorant'; font-style:normal; font-weight:400;
  src:url('file://{FNTS}/cormorant-400.woff2') format('woff2');
}}
@font-face {{
  font-family:'Cormorant'; font-style:italic; font-weight:400;
  src:url('file://{FNTS}/cormorant-400i.woff2') format('woff2');
}}

/*
 * PALETTE — "Tropical Teal" (Bali premium print)
 *   #0A6E8A  Ocean Teal     — primary accent (sea, sky)
 *   #C69A3A  Bali Gold      — secondary accent (temples, sunsets)
 *   #FAF6EF  Warm Ivory     — info page backgrounds (light, airy, tropical)
 *   #052837  Deep Teal-Navy — body text, card overlays
 */

/* ── Cormorant italic for day titles ── */
.d-title {{
  font-family:'Cormorant',serif;
  font-style:italic;
  font-weight:400;
  font-size:37pt;
  letter-spacing:.01em;
  text-transform:none;
}}

/* ── clear mobile gradient from d-cnt ── */
.d-cnt {{ background:none; }}

/* ── keep subtle top gradient for day-num/label readability on bright photos ── */
.d-grad {{
  background:linear-gradient(to bottom,
    rgba(3,18,28,0.68)  0%,
    rgba(3,18,28,0.42) 22%,
    rgba(3,18,28,0.14) 38%,
    rgba(3,18,28,0.00) 52%) !important;
}}

/* ── day number — Bali gold; zero-blur shadow (CLAUDE.md rule) ── */
.d-num {{
  color:rgba(198,154,58,0.97) !important;
  font-size:80pt !important;
  text-shadow:
    2px 2px 0 rgba(0,0,0,0.45),
   -1px -1px 0 rgba(0,0,0,0.28);
}}

/* ── date label — warm gold pill (14pt, semi-dark background for readability) ── */
.d-lbl {{
  font-family:'Cinzel',serif !important;
  font-size:14pt !important;
  font-weight:400 !important;
  color:#C69A3A !important;
  -webkit-text-stroke:0.3px rgba(5,20,30,0.40) !important;
  text-shadow:none !important;
  background:rgba(5,18,28,0.32) !important;
  padding:1.5mm 5mm !important;
  border-radius:20px !important;
  width:fit-content !important;
}}

/* ── title — white; zero-blur shadow ── */
.d-title {{
  color:#FFFFFF !important;
  text-shadow:
    1px 1px 0 rgba(0,0,0,0.58),
   -1px -1px 0 rgba(0,0,0,0.28);
}}

/* ── teal rule below day number ── */
.d-gold-rule {{ background:rgba(10,110,138,0.50) !important; }}

/* ── card: deep teal-navy overlay ── */
.d-card {{
  background:rgba(5,40,55,0.75) !important;
  border:.5px solid rgba(10,110,138,0.35) !important;
}}

/* ── bullet dot: gold ── */
.d-dot {{ color:rgba(198,154,58,0.92) !important; }}

/* ── body paragraph: white ── */
.d-body, .d-body-only {{ color:rgba(255,255,255,0.93) !important; }}

/* ── activity descriptions: white ── */
.d-acts li {{ color:rgba(255,255,255,0.88) !important; }}

/* ── corner logo ── */
.pg-logo {{ opacity:0.48 !important; }}

/* ── cover logo ── */
.cv-logo-tr {{ width:24mm !important; height:24mm !important; opacity:1.0 !important; }}

/* ── brand name on cover ── */
.cv-brand {{ font-size:16pt !important; letter-spacing:.40em !important; }}

/* ── pre-title ── */
.cv-pre {{ font-size:14pt !important; letter-spacing:.28em !important; }}

/* ── cover title: bigger for 4-letter "BALI" ── */
.cv-title {{ font-size:58pt !important; }}

/* ── cover sub, destinations, dates, host ── */
.cv-sub   {{ font-size:13pt !important; }}
.cv-dest  {{ font-size:12pt !important; letter-spacing:.14em !important; text-shadow:none !important; line-height:1.7 !important; }}
.cv-dates {{ font-family:'Cinzel',serif !important; font-size:15pt !important; letter-spacing:.18em !important;
             color:rgba(198,154,58,0.94) !important; text-transform:uppercase !important; }}
.cv-host  {{ font-family:'Cormorant',serif !important; font-size:18pt !important; font-weight:400 !important;
             font-style:italic !important; letter-spacing:.03em !important; color:rgba(255,255,255,0.92) !important; }}

/* ── full-page logo watermark for info pages ── */
.logo-wm {{
  position:absolute; top:50%; left:50%;
  transform:translate(-50%,-50%);
  width:140mm; height:140mm;
  object-fit:contain; opacity:0.07;
  z-index:2; pointer-events:none;
}}

/* ── cover gradient: dark-to-clear for text readability ── */
.cv-grad {{
  background:linear-gradient(to bottom,
    rgba(3,18,28,0.72)  0%,
    rgba(3,18,28,0.62) 18%,
    rgba(3,18,28,0.48) 34%,
    rgba(3,18,28,0.28) 48%,
    rgba(3,18,28,0.08) 60%,
    rgba(3,18,28,0.00) 68%,
    rgba(3,18,28,0.00) 100%) !important;
}}

/* ── cover: teal subtitle, gold rule & dates ── */
.cv-sub  {{ color:#0A6E8A !important; }}
.cv-rule {{ background:linear-gradient(to right,transparent,rgba(198,154,58,.75),transparent) !important; }}

/* ── destinations line ── */
.cv-dest {{
  font-size:12pt !important;
  letter-spacing:.14em !important;
  text-shadow:none !important;
  line-height:1.7 !important;
}}

/* ── dates line: gold, larger for readability ── */
.cv-dates {{
  font-family:'Cinzel',serif !important;
  font-size:15pt !important;
  letter-spacing:.18em !important;
  color:rgba(198,154,58,0.94) !important;
  text-transform:uppercase !important;
}}

/* ── host line: Cormorant italic, larger ── */
.cv-host {{
  font-family:'Cormorant',serif !important;
  font-size:18pt !important;
  font-weight:400 !important;
  font-style:italic !important;
  letter-spacing:.03em !important;
  color:rgba(255,255,255,0.92) !important;
}}

/* ── intro page: warm ivory (matches info pages) ── */
.intro {{ background:#FAF6EF !important; }}
.in-img-ov {{
  background:linear-gradient(to bottom,
    rgba(250,246,239,0)    0%,
    rgba(250,246,239,0.05) 42%,
    rgba(250,246,239,0.52) 72%,
    rgba(250,246,239,0.88) 88%,
    rgba(250,246,239,0.97) 100%) !important;
}}
.in-img-lbl {{
  color:rgba(255,255,255,0.90) !important;
  font-size:11pt !important;
  text-shadow:1px 1px 0 rgba(0,0,0,0.55),-1px -1px 0 rgba(0,0,0,0.28) !important;
}}
.in-orn-l  {{ background:linear-gradient(to right,transparent,#C69A3A) !important; }}
.in-orn-r  {{ background:linear-gradient(to left,transparent,#C69A3A) !important; }}
.in-orn-d  {{ background:#C69A3A !important; }}
.in-lbl    {{ color:#C69A3A !important; font-size:16pt !important; }}

/* ── intro body: dark text on ivory; bottom padding clears 9mm fixed footer ── */
.in-q {{
  color:rgba(5,40,55,0.88) !important;
  font-size:19pt !important;
  line-height:1.50 !important;
  margin-bottom:4mm !important;
}}
.in-p {{
  color:rgba(5,40,55,0.78) !important;
  font-size:15pt !important;
  line-height:1.48 !important;
}}
.in-body {{ padding-top:5mm !important; padding-bottom:12mm !important; }}
.in-stat-n {{ color:#0A6E8A !important; }}
.in-stat-l {{ color:rgba(5,40,55,0.68) !important; }}

/* ── fixed footer — deep ocean with teal border ── */
.v2-footer {{
  position:fixed; bottom:0; left:0; right:0; height:9mm; z-index:200;
  display:flex; align-items:center; justify-content:space-between;
  padding:0 12mm;
  background:rgba(3,18,28,0.97);
  border-top:.5px solid rgba(10,110,138,0.55);
}}
.v2-ft-brand {{
  font-family:'Cinzel',serif; font-size:6.5pt; letter-spacing:.32em;
  color:rgba(198,154,58,0.90); text-transform:uppercase;
}}
.v2-ft-dest {{
  font-family:'Cinzel',serif; font-size:6pt; letter-spacing:.26em;
  color:rgba(198,154,58,0.68); text-transform:uppercase;
}}
.v2-ft-phones {{
  font-family:'Manrope',sans-serif; font-size:8pt; font-weight:600;
  letter-spacing:.04em; color:rgba(237,233,223,0.92);
  display:flex; align-items:center; gap:3mm;
}}
.v2-ft-sep {{ color:rgba(10,110,138,0.55); }}
.v2-ft-wa  {{ color:rgba(198,154,58,0.72); font-size:7pt; font-weight:400; }}

/* ── INFO PAGES: warm ivory background (light tropical theme) ── */
.pricing {{
  background:#FAF6EF !important;
  padding:14mm 16mm !important;
  justify-content:center !important;
  align-items:stretch !important;
}}
.inc   {{ background:#FAF6EF !important; padding-bottom:14mm !important; }}
.canc  {{ background:#FAF6EF !important; }}
.notes {{ background:#FAF6EF !important; padding:8mm 13mm !important; }}

/* ── pricing page layout ── */
.pr-cnt {{ display:flex; flex-direction:column; width:100%; }}
.pr-pg-title {{
  font-family:'Cinzel Decorative',serif; font-size:26pt; font-weight:700;
  color:#052837; margin-bottom:3mm;
}}
.pr-pg-rule {{
  width:100%; height:.5px;
  background:linear-gradient(to right,rgba(10,110,138,.70),transparent);
  margin-bottom:6mm;
}}
.pr-sections {{ display:flex; flex-direction:column; width:100%; }}
.pr-sec {{
  padding:5mm 0;
  border-bottom:.5px solid rgba(10,110,138,.18);
}}
.pr-sec:last-child {{ border-bottom:none; padding-bottom:0; }}
.pr-sec-lbl {{
  font-family:'Cinzel',serif; font-size:13pt; font-weight:700;
  letter-spacing:.14em; color:#0A6E8A; text-transform:uppercase;
  margin-bottom:2.5mm;
}}
.pr-sec-txt {{
  font-family:'EB Garamond',serif; font-size:19pt;
  color:rgba(5,40,55,.88); line-height:1.55;
}}
.pr-sec-note {{
  font-family:'EB Garamond',serif; font-size:14pt;
  color:rgba(5,40,55,0.62); margin-top:1.5mm; line-height:1.4;
}}
.pr-sec-note-warn {{
  color:rgba(150,80,0,0.80) !important; font-style:italic;
}}

/* ── inclusions / exclusions ── */
.inc-list {{ gap:3.5mm !important; }}
.inc-list li {{ font-size:15pt !important; color:rgba(5,40,55,0.88) !important; }}

/* ── info page headings ── */
.inc-h, .canc-h, .notes-h {{ color:#0A6E8A !important; }}
.inc-sub  {{ color:rgba(5,40,55,0.62) !important; }}
.canc-sub {{ color:rgba(5,40,55,0.62) !important; }}
.notes-sub {{ color:rgba(5,40,55,0.62) !important; }}
.inc-col-t {{
  color:rgba(5,40,55,0.70) !important;
  border-bottom-color:rgba(10,110,138,.22) !important;
}}
.inc-rule  {{ background:linear-gradient(to right,rgba(10,110,138,.65),transparent) !important; }}
.canc-rule {{ background:linear-gradient(to right,rgba(10,110,138,.65),transparent) !important; }}
.notes-rule {{ background:linear-gradient(to right,rgba(10,110,138,.65),transparent) !important; }}

/* ── inclusion star: gold; exclusion dash: teal ── */
.it {{ color:rgba(198,154,58,0.90) !important; }}
.ix {{ color:rgba(10,110,138,0.90) !important; }}

/* ── notes list ── */
.nl {{ gap:0 !important; justify-content:space-evenly !important; flex:1 !important; }}
.nl li {{
  padding:4mm 6mm !important;
  border-left-color:rgba(198,154,58,.45) !important;
  background:rgba(10,110,138,.04) !important;
}}
.nl li strong {{
  color:#0A5870 !important; font-size:14pt !important;
  display:block !important; margin-bottom:1.5mm !important;
}}
.nl li p {{
  color:rgba(5,40,55,0.82) !important; font-size:15.5pt !important;
  line-height:1.50 !important; margin:0 !important;
}}

/* ── contact box ── */
.ct   {{ margin-top:3mm !important; border-color:rgba(10,110,138,.30) !important; }}
.ct-l {{ color:#0A5870 !important; }}
.ct-n {{ color:#052837 !important; }}
.ct-s {{ color:rgba(5,40,55,0.55) !important; }}

/* ── cancellation tiers for ivory background ── */
.canc-tiers  {{ gap:2.5mm !important; }}
.canc-tier   {{ padding:3mm 5mm !important; background:rgba(10,110,138,0.05) !important; border-color:rgba(10,110,138,0.22) !important; }}
.canc-tier-hd {{ align-items:center !important; gap:2mm !important; margin-bottom:0.5mm !important; }}
.canc-icon   {{ font-size:12pt !important; }}
.canc-window {{ color:rgba(5,40,55,0.88) !important; font-size:12.5pt !important; }}
.canc-refund {{ color:#0A5870 !important; font-size:18pt !important; margin:0.5mm 0 !important; line-height:1.2 !important; }}
.canc-desc   {{ color:rgba(5,40,55,0.75) !important; font-size:14pt !important; line-height:1.4 !important; margin-top:0 !important; }}
.canc-note   {{ color:rgba(5,40,55,0.80) !important; font-size:15pt !important; line-height:1.45 !important; margin-bottom:4mm !important; }}

/* ── Hotel Stay pages (SA-style layout, Bali teal+gold palette) ── */
.hotel-pg {{
  background:#FAF6EF;
  display:flex; flex-direction:column;
  padding:8mm 12mm 10mm;
  position:relative; overflow:hidden;
}}
.ht-logo {{
  position:absolute; top:8mm; right:12mm;
  width:14mm; height:14mm; object-fit:contain; opacity:0.15;
}}
.ht-eyebrow {{
  font-family:'Cinzel',serif; font-size:10pt;
  letter-spacing:.40em; color:#0A6E8A;
  text-transform:uppercase; text-align:center; margin-bottom:3mm;
}}
.ht-rule {{
  width:35mm; height:.5px; margin:0 auto 4mm;
  background:linear-gradient(to right,transparent,rgba(10,110,138,0.55),transparent);
}}
.ht-title {{
  font-family:'Cinzel Decorative',serif; font-size:19pt; font-weight:700;
  color:#052837; text-align:center; letter-spacing:.04em;
  line-height:1.15; margin-bottom:2.5mm;
}}
.ht-sub {{
  font-family:'EB Garamond',serif; font-size:13pt; font-style:italic;
  color:rgba(5,40,55,0.62); text-align:center;
  line-height:1.45; margin-bottom:5mm;
}}
.ht-hero {{
  width:100%; height:110mm; object-fit:cover;
  display:block; margin-bottom:3.5mm;
}}
.ht-row {{ display:flex; gap:3mm; overflow:hidden; margin-bottom:3mm; }}
.ht-img  {{ flex:1; min-width:0; width:0; height:82mm; object-fit:cover; display:block; }}
.ht-attrs {{
  font-family:'Cinzel',serif; font-size:10pt;
  letter-spacing:.18em; color:#0A6E8A;
  text-transform:uppercase; text-align:center;
  margin-top:2mm;
}}
"""

FOOTER = (
    '<div class="v2-footer">'
    '<span class="v2-ft-brand">Bidesh &amp; Beyond</span>'
    '<span class="v2-ft-dest">Bali &amp; Nusa Penida &nbsp;&middot;&nbsp; Oct &ndash; Nov 2026</span>'
    '<span class="v2-ft-phones">+91 7001347896</span>'
    '</div>'
)

# ─── Page builders ────────────────────────────────────────────────────────────

def cover():
    return f"""<div class="page">
  <div class="cv-bg" style="background:url('{I('cover')}') center 42% / cover no-repeat"></div>
  <div class="cv-grad"></div>
  <div class="cv-f1"></div><div class="cv-f2"></div>
  <img class="cv-logo-tr" src="file://{LOGO}" alt="">
  <div class="cv-cnt">
    <div class="cv-brand">Bidesh &amp; Beyond</div>
    <div class="cv-pre">Group Tour 2026</div>
    <h1 class="cv-title">BALI</h1>
    <div class="cv-sub">Island of Gods &amp; Nusa Penida</div>
    <div class="cv-rule"></div>
    <div class="cv-dest">Ubud &nbsp;&middot;&nbsp; Bedugul &nbsp;&middot;&nbsp; Uluwatu &nbsp;&middot;&nbsp; Kintamani &nbsp;&middot;&nbsp; Nusa&nbsp;Penida</div>
    <div class="cv-rule"></div>
    <div class="cv-dates">Oct 25 &ndash; Nov 02, 2026 &nbsp;&middot;&nbsp; 9 Days</div>
    <div class="cv-host">A curated group journey with Bidesh and Beyond</div>
  </div>
</div>"""


def intro():
    return f"""<div class="page intro">
  <img class="pg-logo" src="file://{LOGO}" alt="">
  <div class="in-img" style="background:url('{I('intro')}') center 40% / cover no-repeat">
    <div class="in-img-ov"></div>
    <div class="in-img-lbl">Bali &nbsp;&middot;&nbsp; October 2026</div>
  </div>
  <div class="in-body">
    <div>
      <div class="in-orn">
        <div class="in-orn-l"></div><div class="in-orn-d"></div><div class="in-orn-r"></div>
      </div>
      <div class="in-lbl">A Journey Through the Island of Gods</div>
      <p class="in-q">&ldquo;From clifftop temples blazing at sunset to turquoise beaches hidden between towering limestone walls &mdash; Bali is where every moment becomes a memory you&rsquo;ll carry forever.&rdquo;</p>
      <p class="in-p">Join Bidesh and Beyond on an exclusive 9-day adventure through Bali and Nusa Penida &mdash; from the emerald rice terraces of Ubud and the sacred sea temples of Uluwatu to the jaw-dropping cliffs of Kelingking Beach and a beachfront stay on the untouched island paradise of Nusa Penida.</p>
    </div>
    <div class="in-stats">
      <div class="in-stat"><div class="in-stat-n">9</div><div class="in-stat-l">Days of<br>Adventure</div></div>
      <div class="in-stat"><div class="in-stat-n">2</div><div class="in-stat-l">Stunning<br>Islands</div></div>
      <div class="in-stat"><div class="in-stat-n" style="font-size:14pt;line-height:1.3">Nusa<br>Penida</div><div class="in-stat-l" style="margin-top:2mm">Beachfront<br>Stay</div></div>
      <div class="in-stat"><div class="in-stat-n" style="font-size:13pt;line-height:1.3">Expert<br>Guide</div><div class="in-stat-l" style="margin-top:2mm">Throughout<br>Bali</div></div>
    </div>
  </div>
</div>"""


def day_page(num, date_lbl, loc, title, body, acts, img_key, bg_pos, font="cormorant"):
    acts_html = "".join(
        f'<li><span class="d-dot">&#8226;</span><span><b>{lbl}:</b> {txt}</span></li>\n'
        for lbl, txt in acts
    )
    acts_block = f'<ul class="d-acts">{acts_html}</ul>' if acts else ""
    body_cls   = "d-body" if acts else "d-body d-body-only"
    return f"""<div class="page day" style="background:#052837">
  <div class="d-bg" style="background-color:#052837;background-image:url('{I(img_key)}');background-position:{bg_pos};background-size:cover;background-repeat:no-repeat"></div>
  <div class="d-grad"></div>
  <img class="pg-logo" src="file://{LOGO}" alt="">
  <div class="d-cnt">
    <div class="d-num-row">
      <span class="d-num">{num}</span>
      <div class="d-gold-rule"></div>
    </div>
    <div class="d-lbl">{date_lbl} &nbsp;|&nbsp; {loc}</div>
    <h2 class="d-title {font}">{title}</h2>
    <div class="d-card">
      <p class="{body_cls}">{body}</p>
      {acts_block}
    </div>
    <div class="d-brd">Bidesh &amp; Beyond &nbsp;&middot;&nbsp; Bali 2026</div>
  </div>
</div>"""


def pricing():
    return f"""<div class="page pricing">
  <img class="pg-logo" src="file://{LOGO}" alt="">
  <img class="logo-wm" src="file://{LOGO}" alt="">
  <div class="pr-cnt">
    <div class="pr-pg-title">Booking &amp; Pricing</div>
    <div class="pr-pg-rule"></div>
    <div class="pr-sections">

      <div class="pr-sec">
        <div class="pr-sec-lbl">Step 1 &mdash; Booking Confirmation</div>
        <div class="pr-sec-txt">&#8377;30,000 per person &nbsp;&middot;&nbsp; Payable at booking</div>
        <div class="pr-sec-note pr-sec-note-warn">
          &#9888;&nbsp; This advance is <strong>non-refundable</strong>.
        </div>
      </div>

      <div class="pr-sec">
        <div class="pr-sec-lbl">Step 2 &mdash; Final Payment &nbsp;<span style="font-size:11pt;letter-spacing:.06em;font-weight:400;color:rgba(5,40,55,0.55)">Due 45 days before departure</span></div>
        <div class="pr-sec-txt">
          <span style="display:block;margin-bottom:1.5mm;">&#10551;&nbsp; $550 USD per person &mdash; via authorised forex partner</span>
          <span style="display:block;">&#10551;&nbsp; 5% GST + 2% TCS on full package value &mdash; payable in INR</span>
        </div>
      </div>

      <div class="pr-sec">
        <div class="pr-sec-lbl">Approximate Breakdown &nbsp;<span style="font-size:11pt;letter-spacing:.06em;font-weight:400;color:rgba(5,40,55,0.55)">at &#8377;96 / USD &nbsp;&middot;&nbsp; indicative only</span></div>
        <div class="pr-sec-txt" style="font-size:16pt;line-height:1.70;">
          <span style="display:flex;justify-content:space-between;max-width:165mm;">
            <span>Land Package &nbsp;<span style="font-size:12pt;color:rgba(5,40,55,0.58)">(&#8377;30,000 + $550 USD)</span></span>
            <span>&#8377;82,800</span>
          </span>
          <span style="display:flex;justify-content:space-between;max-width:165mm;">
            <span>5% GST</span><span>&#8377;4,140</span>
          </span>
          <span style="display:flex;justify-content:space-between;max-width:165mm;">
            <span>2% TCS</span><span>&#8377;1,656</span>
          </span>
          <span style="display:flex;justify-content:space-between;max-width:165mm;font-size:18pt;font-weight:700;margin-top:1.5mm;padding-top:2mm;border-top:.5px solid rgba(10,110,138,.22);">
            <span>Grand Total</span>
            <span style="color:#052837;">&#8377;88,596</span>
          </span>
        </div>
        <div class="pr-sec-note">TCS is refundable / adjustable against tax liability via ITR filing.</div>
      </div>

      <div class="pr-sec">
        <div class="pr-sec-lbl">Tips &amp; Gratuities &nbsp;<span style="font-size:11pt;letter-spacing:.06em;font-weight:400;color:rgba(5,40,55,0.55)">Not included &mdash; payable on ground</span></div>
        <div class="pr-sec-txt">
          &#10551;&nbsp; $50 USD per person &mdash; for guides, drivers &amp; hotel staff
        </div>
        <div class="pr-sec-note">No GST or TCS applicable. This is a direct cash payment made locally during the tour.</div>
      </div>

      <div class="pr-sec">
        <div class="pr-sec-lbl">To Book</div>
        <div class="pr-sec-txt" style="font-size:17pt;">
          Send a scanned copy of your passport (front &amp; last page) along with the booking amount.<br>
          <strong style="color:#052837;">+91 7001347896</strong>
        </div>
      </div>

    </div>
  </div>
</div>"""


def inclusions():
    inc = [
        "4&#9733;/5&#9733; category hotel accommodation in Bali (5 nights) and Nusa Penida (2 nights).",
        "Visa assistance &mdash; fully coordinated by Bidesh &amp; Beyond on your behalf.",
        "All airport transfers, inter-city transport &amp; speedboat to/from Nusa Penida.",
        "Dedicated trip manager throughout the entire tour.",
        "Entry tickets to all attractions mentioned in the itinerary.",
        "7 &times; Breakfast &nbsp;&middot;&nbsp; 5 &times; Lunch &nbsp;&middot;&nbsp; 7 &times; Dinner (Indian &amp; Indonesian).",
        "Welcome garland on arrival at Bali airport.",
        "Tegalalang Rice Terraces, Handara Gate &amp; Ulun Danu Temple &mdash; Bedugul.",
        "Melasti Beach, Uluwatu Temple &amp; Kecak Dance Show &mdash; South Bali.",
        "Tree House, Atuh Beach &amp; Diamond Beach &mdash; Nusa Penida East Coast.",
        "Angel&rsquo;s Billabong, Broken Beach &amp; Kelingking Beach &mdash; West Nusa Penida.",
        "Tegenungan Waterfall, Luwak Coffee Plantation, Mount Batur &amp; Ubud Market.",
        "Welcome dinner on Day 1 &amp; Grand Farewell Gala Dinner on Day 7.",
    ]
    il = "\n".join(f'<li><span class="it">&#10022;</span>{x}</li>' for x in inc)
    return f"""<div class="page inc">
  <img class="pg-logo" src="file://{LOGO}" alt="">
  <img class="logo-wm" src="file://{LOGO}" alt="">
  <div class="inc-h">Tour Package</div>
  <div class="inc-sub">What&rsquo;s Included</div>
  <div class="inc-rule"></div>
  <div class="inc-col-t">All of the following is covered in your package</div>
  <ul class="inc-list">{il}</ul>
</div>"""


def exclusions():
    exc = [
        "Roundtrip international airfares (India &harr; Bali) &mdash; to be booked independently.",
        "Travel &amp; medical insurance &mdash; strongly recommended; please arrange before departure.",
        "Tips &amp; gratuities &mdash; approx. $50 USD per person for guides, drivers &amp; hotel staff.",
        "Packaged drinking water, alcoholic beverages &amp; soft drinks.",
        "Optional activities &mdash; Bali Swing, ATV ride, river rafting, water sports, snorkeling, spa.",
        "Any personal expenses &mdash; laundry, shopping &amp; items not listed under inclusions.",
        "Anything not explicitly mentioned under Tour Inclusions.",
    ]
    el = "\n".join(f'<li><span class="ix">&ndash;</span>{x}</li>' for x in exc)
    return f"""<div class="page inc">
  <img class="pg-logo" src="file://{LOGO}" alt="">
  <img class="logo-wm" src="file://{LOGO}" alt="">
  <div class="inc-h">Tour Package</div>
  <div class="inc-sub">What&rsquo;s Excluded</div>
  <div class="inc-rule"></div>
  <div class="inc-col-t">The following are the traveller&rsquo;s own responsibility</div>
  <ul class="inc-list">{el}</ul>
</div>"""


def cancellation():
    TH = "font-family:'Cinzel',serif;font-size:12pt;font-weight:700;letter-spacing:.08em;color:#FFFFFF;padding:4.5mm 5mm;text-align:left;background:#052837;"
    TD = "font-family:'EB Garamond',serif;font-size:16pt;color:#052837;padding:5mm 5mm;vertical-align:top;line-height:1.44;"
    TR_A = "background:#EBF4F7;"
    TR_B = "background:#F7F3EC;"
    SUB = "font-family:'EB Garamond',serif;font-size:13pt;font-style:italic;color:rgba(5,40,55,0.60);display:block;margin-top:0.8mm;"
    return f"""<div class="page canc" style="padding:9mm 13mm 12mm;">
  <img class="pg-logo" src="file://{LOGO}" alt="">
  <img class="logo-wm" src="file://{LOGO}" alt="">
  <div class="canc-h">Terms &amp; Conditions</div>
  <div class="canc-sub">Cancellation &amp; Refund Policy</div>
  <div class="canc-rule"></div>
  <p style="font-family:'EB Garamond',serif;font-size:13.5pt;color:rgba(5,40,55,0.78);line-height:1.45;margin:0 0 5mm;">The following policy applies from the date of written cancellation received by Bidesh &amp; Beyond. The &#8377;30,000 booking advance is non-refundable under all circumstances.</p>

  <table style="width:100%;border-collapse:collapse;margin-bottom:5.5mm;">
    <thead>
      <tr>
        <th style="{TH}border-radius:3px 0 0 0;width:38%;">Cancellation Window</th>
        <th style="{TH}text-align:center;width:29%;white-space:nowrap;">&#8377;30,000 Advance</th>
        <th style="{TH}text-align:center;white-space:nowrap;border-radius:0 3px 0 0;">$550 USD Final Payment</th>
      </tr>
    </thead>
    <tbody>
      <tr style="{TR_A}">
        <td style="{TD}font-weight:600;">More than 45 days prior</td>
        <td style="{TD}text-align:center;color:#8B1A1A;font-weight:700;white-space:nowrap;">Non-Refundable</td>
        <td style="{TD}text-align:center;color:#1A6B1A;font-weight:700;">No obligation<span style="{SUB}">Not yet due — nothing collected</span></td>
      </tr>
      <tr style="{TR_B}">
        <td style="{TD}font-weight:600;">30 to 44 days prior</td>
        <td style="{TD}text-align:center;color:#8B1A1A;font-weight:700;white-space:nowrap;">Non-Refundable</td>
        <td style="{TD}text-align:center;color:#1A6B1A;font-weight:700;">50% Refundable<span style="{SUB}">~$275 refundable (processing &amp; conversion charges applicable)</span></td>
      </tr>
      <tr style="{TR_A}">
        <td style="{TD}font-weight:600;">Less than 30 days<br><span style="font-size:12pt;font-weight:400;color:rgba(5,40,55,0.58);">incl. no-show</span></td>
        <td style="{TD}text-align:center;color:#8B1A1A;font-weight:700;white-space:nowrap;">Non-Refundable</td>
        <td style="{TD}text-align:center;color:#8B1A1A;font-weight:700;">No refund<span style="{SUB}">All commitments fully confirmed</span></td>
      </tr>
    </tbody>
  </table>

  <div style="border-top:1px solid #052837;padding-top:4mm;">
    <div style="font-family:'Cinzel',serif;font-size:10pt;font-weight:700;letter-spacing:.20em;color:#052837;text-transform:uppercase;margin-bottom:3mm;">Other Provisions</div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:5mm 7mm;">
      <div style="font-family:'EB Garamond',serif;font-size:14.5pt;color:#2A2A2A;line-height:1.46;"><strong style="color:#052837;">Force Majeure</strong> — No refund if the tour is disrupted by natural disasters, extreme weather, government orders, civil unrest, airline disruptions, pandemics, or any event beyond our control.</div>
      <div style="font-family:'EB Garamond',serif;font-size:14.5pt;color:#2A2A2A;line-height:1.46;"><strong style="color:#052837;">Itinerary Changes</strong> — Bidesh &amp; Beyond reserves the right to alter, substitute or omit any part of the itinerary for safety or operational reasons without liability.</div>
      <div style="font-family:'EB Garamond',serif;font-size:14.5pt;color:#2A2A2A;line-height:1.46;"><strong style="color:#052837;">Processing &amp; Conversion Charges</strong> — Any transaction, currency conversion or payment gateway fees incurred will be deducted from applicable refund amounts.</div>
      <div style="font-family:'EB Garamond',serif;font-size:14.5pt;color:#2A2A2A;line-height:1.46;"><strong style="color:#052837;">Refund Timeline</strong> — Approved refunds are processed within 14–21 working days, subject to banking and payment processing timelines.</div>
    </div>
  </div>

  <div style="margin-top:5mm;border-top:.5px solid rgba(5,40,55,0.18);padding-top:4mm;display:flex;justify-content:space-between;align-items:center;">
    <div style="font-family:'EB Garamond',serif;font-size:14pt;color:rgba(5,40,55,0.70);font-style:italic;">To initiate a cancellation, submit a written request to Bidesh &amp; Beyond.<br>Verbal requests are not accepted and will not be processed.</div>
    <div style="text-align:right;flex-shrink:0;margin-left:8mm;">
      <div style="font-family:'Cinzel',serif;font-size:9pt;letter-spacing:.18em;color:#0A6E8A;text-transform:uppercase;margin-bottom:1mm;">Contact</div>
      <div style="font-family:'Cinzel Decorative',serif;font-size:15pt;font-weight:700;color:#052837;">+91 7001347896</div>
    </div>
  </div>
</div>"""


def notes():
    return f"""<div class="page last notes">
  <img class="pg-logo" src="file://{LOGO}" alt="">
  <img class="logo-wm" src="file://{LOGO}" alt="">
  <div class="notes-h">Important Information</div>
  <ul class="nl">
    <li>
      <strong>Bali Visa</strong>
      <p>Indian passport holders may require a visa on arrival (VOA) for Indonesia. Bidesh &amp; Beyond provides full visa assistance &mdash; submit a scanned copy of your passport (front &amp; last page) at least 30 days before departure to ensure seamless processing.</p>
    </li>
    <li>
      <strong>Weather &amp; Sea Conditions</strong>
      <p>October&ndash;November is Bali&rsquo;s shoulder season with occasional afternoon showers. Speedboat transfers to Nusa Penida depend on sea conditions. Bidesh &amp; Beyond will not be liable for sightseeing changes due to weather, rough seas, or government restrictions.</p>
    </li>
    <li>
      <strong>Optional Activities</strong>
      <p>Activities such as the Bali Swing, water sports at Nusa Dua, ATV rides, snorkeling with manta rays, and spa treatments are entirely optional and at the traveller&rsquo;s own expense. These are not included in the package price.</p>
    </li>
    <li>
      <strong>Time Management</strong>
      <p>Bali operates on a punctual tourism schedule. All guests must be at the designated pickup point at the assigned reporting time. The group will proceed as scheduled &mdash; delayed guests may need to arrange independent transport at their own cost.</p>
    </li>
  </ul>
  <div class="ct">
    <div class="ct-l">Bookings &amp; Enquiries</div>
    <div class="ct-n">+91 7001347896</div>
    <div class="ct-s">Spaces are limited &nbsp;&middot;&nbsp; Bidesh and Beyond</div>
  </div>
</div>"""


HOTEL_DIR = f"{BASE}/images/bali/hotels"

def hotel_stay_bali():
    return (
        '<div class="page hotel-pg">'
        f'<img class="ht-logo" src="file://{LOGO}" alt="">'
        '<div class="ht-eyebrow">Your Stay &nbsp;&middot;&nbsp; Bali</div>'
        '<div class="ht-rule"></div>'
        '<div class="ht-title">A Tropical Garden Retreat</div>'
        '<div class="ht-sub">Nestled among lush tropical gardens with shimmering pools and open-air dining &mdash;'
        ' your premium base for five nights in the heart of Bali&rsquo;s most vibrant district</div>'
        f'<img class="ht-hero" src="file://{HOTEL_DIR}/bali-1.jpg" alt="" style="object-position:center 55%">'
        '<div class="ht-row">'
        f'<img class="ht-img" src="file://{HOTEL_DIR}/bali-2.jpg" alt="" style="object-position:center 62%">'
        f'<img class="ht-img" src="file://{HOTEL_DIR}/bali-3.jpg" alt="" style="object-position:center center">'
        '</div>'
        '<div class="ht-attrs">Tropical Pool &nbsp;&middot;&nbsp; Garden Setting &nbsp;&middot;&nbsp; 5 Nights &nbsp;&middot;&nbsp; Bali</div>'
        '</div>'
    )


def hotel_stay_nusa_penida():
    return (
        '<div class="page hotel-pg">'
        f'<img class="ht-logo" src="file://{LOGO}" alt="">'
        '<div class="ht-eyebrow">Your Stay &nbsp;&middot;&nbsp; Nusa Penida</div>'
        '<div class="ht-rule"></div>'
        '<div class="ht-title">An Island Beachfront Paradise</div>'
        '<div class="ht-sub">Perched above turquoise waters on Bali&rsquo;s most untouched offshore island &mdash;'
        ' your beachfront retreat with stunning ocean views and the sound of waves at your doorstep</div>'
        f'<img class="ht-hero" src="file://{HOTEL_DIR}/nusa-1.jpg" alt="" style="object-position:center 55%">'
        '<div class="ht-row">'
        f'<img class="ht-img" src="file://{HOTEL_DIR}/nusa-2.jpg" alt="" style="object-position:center 40%">'
        f'<img class="ht-img" src="file://{HOTEL_DIR}/nusa-3.jpg" alt="" style="object-position:center center">'
        '</div>'
        '<div class="ht-attrs">Ocean Views &nbsp;&middot;&nbsp; Beachfront &nbsp;&middot;&nbsp; 2 Nights &nbsp;&middot;&nbsp; Nusa Penida</div>'
        '</div>'
    )


def build():
    import re
    # Strip dark body background so PDF viewers don't bake it as canvas colour
    base_css = re.sub(
        r'(html\s*,\s*body\s*\{[^}]*)background\s*:#1A1A1A\s*;?',
        r'\1',
        ka4.CSS
    )
    # Strip !important from .d-bg background-position so per-page inline bg_pos takes effect
    base_css = re.sub(
        r'(\.d-bg\s*\{[^}]*)background-position\s*:[^;]+!important',
        lambda m: m.group(1) + 'background-position:inherit',
        base_css
    )
    pages = [cover(), intro()]
    for num, date_lbl, loc, title, body, acts, img_key, bg_pos, font in DAYS:
        pages.append(day_page(num, date_lbl, loc, title, body, acts, img_key, bg_pos, font))
        if num == "00":
            pages.append(hotel_stay_bali())       # Stay in Bali: right after departure day
        elif num == "03":
            pages.append(hotel_stay_nusa_penida())  # Stay in Nusa Penida: just before Day 04 arrival
    pages += [pricing(), inclusions(), exclusions(), cancellation(), notes()]
    return (
        '<!DOCTYPE html><html lang="en"><head>'
        '<meta charset="utf-8">'
        '<title>Bali 2026 — Bidesh &amp; Beyond</title>'
        f'<style>{base_css}</style>'
        f'<style>{EXTRA_CSS}</style>'
        f'</head><body style="background:transparent">{FOOTER}'
        + "".join(pages)
        + '</body></html>'
    )


async def main():
    html = build()
    Path(TMP).write_text(html, encoding="utf-8")
    print("Rendering Bali A4 PDF…")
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
