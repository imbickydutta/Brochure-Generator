#!/usr/bin/env python3
"""South Africa Brochure — A4 (210 × 297mm).
Durga Puja Special South Africa Group Tour — Bidesh & Beyond, Oct 2026.
Safari theme: deep mahogany canvas + antique gold + amber-rust accents.
Same CSS architecture as generate_vietnam_a4.py (ka4.CSS base + EXTRA_CSS overrides).
"""
import asyncio, os
from pathlib import Path
from playwright.async_api import async_playwright
import generate_kenya_a4 as ka4   # provides ka4.CSS, ka4.W, ka4.H

BASE = "/Users/bickydutta/Brochure Generator"
OUT  = f"{BASE}/output/southafrica/South_Africa_A4.pdf"
TMP  = "/private/tmp/southafrica_a4.html"
IMGS = f"{BASE}/images/southafrica/pages"
FNTS = f"{BASE}/fonts"
LOGO = f"{BASE}/images/kenya/logov3_nobg_600.png"

W, H = ka4.W, ka4.H   # "210mm", "297mm"

def I(name): return f"file://{IMGS}/{name}.jpg"

# ─── Itinerary ────────────────────────────────────────────────────────────────
# (num, date_lbl, loc, title, body, [(label, text)…], img_key, bg_pos, font)
DAYS = [
    ("00", "Oct 16, 2026", "India → Johannesburg", "The Journey Begins",
     "Guests depart from their respective cities across India as the Bidesh & Beyond South Africa Expedition officially commences. Board your international flight to Johannesburg with hearts full of anticipation — twelve extraordinary days of safaris, panoramic routes, ocean drives and Cape wonders await on the other side.",
     [], "d00", "center center", "cormorant"),

    ("01", "Oct 17, 2026", "Arrival · Johannesburg", "Gateway to Africa",
     "Touch down at OR Tambo International Airport and be welcomed by your professional English-speaking guide. Transfer towards Hazyview on the edge of the legendary Kruger National Park, passing through the lush green Mpumalanga Province — a dramatic first chapter in South Africa's extraordinary story.",
     [("Meet & Greet",   "Professional guide at OR Tambo takes care of everything from the moment you land."),
      ("Mpumalanga Drive", "Scenic transfer through South Africa's lush green province — your first taste of the landscape."),
      ("Lodge Check-in", "Settle into your safari lodge amidst the African bushveld as the wilderness closes in around you."),
      ("Evening",        "Leisure evening at the lodge; soak in the African atmosphere as the bush comes alive at dusk.")],
     "d01", "center 40%", "cormorant"),

    ("02", "Oct 18, 2026", "Kruger National Park", "The Big Five Safari",
     "The most anticipated day of the expedition. Board an open game-drive vehicle and spend a full day inside the world-renowned Kruger National Park — one of Africa's largest and most celebrated wildlife reserves. Every hour brings a new chapter in Africa's greatest wildlife story, with lion, leopard, elephant, rhino and buffalo all roaming free.",
     [("Open Vehicle Game Drive", "Full day in an open 4×4 vehicle with an expert ranger — every sighting at eye level."),
      ("The Big Five",    "Lion, leopard, elephant, rhino and buffalo — Kruger is one of the best places on Earth to see them."),
      ("Wildlife Photography", "Golden morning light and vast landscapes create photographs you will treasure for a lifetime."),
      ("Expert Ranger",  "Your ranger narrates the ecosystem, tracks by sign, and brings the African bush alive with knowledge.")],
     "d02", "center 35%", "cormorant"),

    ("03", "Oct 19, 2026", "Panorama Route", "God's Window & the Canyon",
     "Bid farewell to the bushveld and embark on one of South Africa's most breathtaking road journeys — the legendary Panorama Route. Towering escarpments, ancient gorges and viewpoints that earn the name God's Window unfold one after another. The Three Rondavels and the vast green sweep of Blyde River Canyon leave even seasoned travellers speechless.",
     [("Blyde River Canyon",   "One of the world's largest green canyons — red cliffs plunging into emerald water below."),
      ("God's Window",          "Stand at the escarpment edge where the highveld drops 1,000 metres into the Lowveld."),
      ("Graskop Gorge Lift",    "Descend in a glass elevator through ancient indigenous forest to the gorge floor."),
      ("Three Rondavels",       "Iconic cylindrical rock towers rising above the canyon — a quintessential South African view.")],
     "d03", "center 40%", "cormorant"),

    ("04", "Oct 20, 2026", "Johannesburg → George · Garden Route", "The Most Beautiful Drive",
     "Fly from Johannesburg to George, gateway to the legendary Garden Route — repeatedly voted one of the world's most beautiful coastal drives. The afternoon brings the natural harbour of Knysna, where dramatic sandstone Heads guard a stunning lagoon. A sunset cruise on the tranquil water rounds off the day in style.",
     [("Johannesburg → George", "Domestic flight to George Airport — your entry point to the lush Garden Route coastline."),
      ("Garden Route",          "South Africa's most scenic coastal corridor where mountains, forests and ocean unite."),
      ("Knysna Heads",          "Dramatic sandstone cliffs guarding the mouth of the Knysna Lagoon — a photography paradise."),
      ("Sunset Cruise",         "Sail the Knysna Lagoon at golden hour as the Heads glow amber in the setting sun.")],
     "d04", "center 35%", "cormorant"),

    ("05", "Oct 21, 2026", "Oudtshoorn", "Caves, Ostriches & Wonder",
     "Venture inland to Oudtshoorn — the self-proclaimed Ostrich Capital of the World — where two of South Africa's most unique experiences await. The Cango Caves plunge into a 300-million-year-old underground world of stalactites and cathedral chambers, while the Cango Wildlife Ranch and Safari Ostrich Farm offer unforgettable wildlife encounters above ground.",
     [("Cango Caves",          "Guided tour through 300-million-year-old limestone caverns with spectacular formations."),
      ("Cango Wildlife Ranch", "Encounter cheetahs, crocodiles and remarkable wildlife in a conservation setting."),
      ("Safari Ostrich Farm",  "Ride an ostrich, hold a chick and discover the story of the world's largest bird."),
      ("Ostrich Heritage",     "Oudtshoorn's Victorian palaces tell the colourful story of the 19th-century feather boom.")],
     "d05", "center 40%", "cormorant"),

    ("06", "Oct 22, 2026", "Tsitsikamma National Park", "Storms River & the Forest",
     "Enter one of South Africa's most dramatic wilderness areas — Tsitsikamma, where ancient yellowwood forests tumble down to sheer cliffs above the crashing Indian Ocean. The iconic suspension bridge over the Storms River Mouth is a highlight of the entire Garden Route. For the adventurous, the Bloukrans Bridge offers the world's highest commercial bungee jump.",
     [("Storms River Bridge",  "Suspended above the wild Storms River gorge — the most photographed spot in Tsitsikamma."),
      ("Indigenous Forests",   "Walk beneath 800-year-old yellowwood trees — the tallest indigenous trees in Southern Africa."),
      ("Indian Ocean Coastline", "Wild cliffs, crashing waves and sea caves along a raw and spectacular shoreline."),
      ("Bloukrans Bungee (Optional)", "216-metre bungee jump from Bloukrans Bridge — the world's highest commercial bungee.")],
     "d06", "center 45%", "cormorant"),

    ("07", "Oct 23, 2026", "Garden Route · Stellenbosch", "Wine Country Awaits",
     "A scenic morning drive through the Garden Route's mountain passes and coastal panoramas gives way to one of South Africa's most elegant destinations — the historic university town of Stellenbosch, surrounded by centuries-old oak trees and some of the finest wine estates on Earth. The Winelands beckon.",
     [("Mountain Passes",    "Dramatic passes with sweeping ocean views — the drive itself is the experience here."),
      ("Garden Route Drive", "Final stretch of the famous coastal corridor through beautiful forests and fynbos fields."),
      ("Vineyard Landscapes","Rolling vine-covered valleys backed by dramatic granite mountains — the Cape Winelands."),
      ("Stellenbosch",       "South Africa's second-oldest town — oak-lined streets, Cape Dutch gables and world-class wine.")],
     "d07", "center 40%", "cormorant"),

    ("08", "Oct 24, 2026", "Cape Winelands · Cape Town", "Franschhoek by Wine Tram",
     "The Cape Winelands are among the most beautiful wine regions on Earth. Board the iconic Franschhoek Wine Tram and hop between legendary estates set beneath the towering Franschhoek Mountains. Two premium wine tastings and vineyard scenery of extraordinary beauty — before the skyline of Cape Town appears on the horizon as the day draws to a close.",
     [("Franschhoek Wine Tram", "Hop-on hop-off tram through the valley's most celebrated wine estates."),
      ("Premium Wine Tastings", "Two world-class Cape wine estates with cellar tours and curated tastings."),
      ("Franschhoek Village",   "Stroll the Huguenot-heritage village — galleries, bistros and artisan shops await."),
      ("Transfer to Cape Town", "Arrive in one of the world's most beautiful cities as Table Mountain fills the view.")],
     "d08", "center 35%", "cormorant"),

    ("09", "Oct 25, 2026", "Cape Peninsula", "The Edge of a Continent",
     "One of the world's great scenic drives — the Cape Peninsula tour sweeps from the Atlantic Seaboard to the very tip of the African continent. African penguins at Boulders Beach, the spectacular Cape Point cliffs, seals at Duiker Island, and the breathtaking Chapman's Peak Drive all feature in a single unforgettable day.",
     [("Seal Island Cruise",     "Boat cruise to Duiker Island where thousands of Cape fur seals bask on the rocks."),
      ("Chapman's Peak Drive",   "Twelve kilometres of cliff-hugging coastal road carved into the mountainside above the Atlantic."),
      ("Cape Point",             "The dramatic southwestern tip of Africa — sheer 249-metre cliffs above two oceans."),
      ("Boulders Beach Penguins","Walk among 3,000 African penguins at one of Cape Town's most loved natural attractions.")],
     "d09", "center 40%", "cormorant"),

    ("10", "Oct 26, 2026", "Cape Town", "Table Mountain & the City",
     "Ascend Table Mountain by cable car for views that stretch to every horizon, then explore Cape Town's most colourful and historic neighbourhoods — the vibrant Bo-Kaap, the historic Company's Garden and Signal Hill at sunset. Guests may choose an optional twelve-minute helicopter ride over the city and coastline before the journey is crowned by a Grand Gala Dinner in the evening.",
     [("Table Mountain Cableway", "Revolving cable car to the summit of one of the New Seven Wonders of Nature."),
      ("Bo-Kaap",                 "Cape Town's iconic cobblestoned quarter of brightly painted Cape Malay houses."),
      ("Optional Helicopter Ride","Optional twelve-minute scenic ride over Table Mountain, the Atlantic Seaboard and Cape Town CBD."),
      ("Grand Farewell Gala",     "Celebrate twelve extraordinary days at a grand farewell dinner in Cape Town.")],
     "d10", "center 45%", "cormorant"),

    ("11", "Oct 27, 2026", "Departure", "Until We Meet Again",
     "After a final breakfast in Cape Town, enjoy a relaxed morning — perhaps a last stroll along the iconic Victoria & Alfred Waterfront, some souvenir shopping, or a quiet moment looking up at Table Mountain one last time. Transfer to Cape Town International Airport for your departure flight back to India, carrying photographs, friendships and memories to last a lifetime.",
     [], "d11", "center center", "cormorant"),
]

# ─── South Africa-specific CSS additions on top of Kenya A4 base ──────────────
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
 * PALETTE — "Safari Gold" (South Africa premium print)
 *   #1C1005  Deep Mahogany  — background (rich warm dark, aged African teak)
 *   #08040A  Dark Shadow    — card overlay
 *   #D4AF37  Antique Gold   — primary accent (classic gold — savanna / Big Five)
 *   #C06418  Amber Rust     — secondary accent (African sunset / Karoo soil)
 *   #FFFFFF  Pure White     — body text
 */

/* ── South Africa: Cormorant italic for day titles ── */
.d-title {{
  font-family:'Cormorant',serif;
  font-style:italic;
  font-weight:400;
  font-size:37pt;
  letter-spacing:.01em;
  text-transform:none;
}}

/* ── clear mobile gradient overlay from d-cnt ── */
.d-cnt {{ background:none; }}

/* ── remove photo gradient so images show through ── */
.d-grad {{ display:none !important; }}

/* ── day number — flat antique gold (matches Egypt & Vietnam v3) ── */
.d-num {{
  color:#D4AF37 !important;
  -webkit-text-fill-color:#D4AF37 !important;
  text-shadow:
    2px  2px 0 rgba(0,0,0,0.65),
   -1px -1px 0 rgba(0,0,0,0.35) !important;
}}

/* ── date label — amber rust fill, dark stroke ── */
.d-lbl {{
  font-family:'Cinzel',serif !important;
  font-size:10.5pt !important;
  font-weight:400 !important;
  color:#C06418 !important;
  text-shadow:none !important;
  background:rgba(12,6,2,0.20) !important;
  padding:1.5mm 5mm !important;
  border-radius:20px !important;
  width:fit-content !important;
}}

/* ── title — pure white ── */
.d-title {{
  color:#FFFFFF !important;
  text-shadow:
    1px 1px 0 rgba(0,0,0,0.55),
   -1px -1px 0 rgba(0,0,0,0.25) !important;
}}

/* ── gold rule ── */
.d-gold-rule {{ background:rgba(212,175,55,0.42) !important; }}

/* ── card: deep mahogany overlay ── */
.d-card {{
  background:rgba(12,6,2,0.60) !important;
  border:.5px solid rgba(212,175,55,0.28) !important;
}}

/* ── bullet dot: amber rust ── */
.d-dot {{ color:rgba(192,100,24,0.90) !important; }}

/* ── body paragraph: pure white ── */
.d-body, .d-body-only {{ color:rgba(255,255,255,0.93) !important; }}

/* ── activity descriptions: white ── */
.d-acts li {{ color:rgba(255,255,255,0.88) !important; }}

/* ── corner logo — brighter on all non-cover pages ── */
.pg-logo {{ opacity:0.50 !important; }}

/* ── cover logo — bigger and fully visible ── */
.cv-logo-tr {{ width:24mm !important; height:24mm !important; opacity:1.0 !important; }}

/* ── full-page logo watermark for info pages ── */
.logo-wm {{
  position:absolute; top:50%; left:50%;
  transform:translate(-50%,-50%);
  width:140mm; height:140mm;
  object-fit:contain; opacity:0.10;
  z-index:2; pointer-events:none;
}}

/* ── cover gradient: dark top for text only, clears below 45% ── */
.cv-grad {{
  background:linear-gradient(to bottom,
    rgba(5,3,0,0.80)  0%,
    rgba(5,3,0,0.68) 16%,
    rgba(5,3,0,0.50) 30%,
    rgba(5,3,0,0.28) 42%,
    rgba(5,3,0,0.08) 52%,
    rgba(5,3,0,0.00) 62%,
    rgba(5,3,0,0.00) 100%) !important;
}}

/* ── cover text sizing ── */
.cv-brand {{ font-size:14pt !important; letter-spacing:.40em !important; }}
.cv-pre   {{ font-size:12pt !important; letter-spacing:.28em !important; }}

/* ── SOUTH AFRICA: smaller title to fit wider text ── */
.cv-title {{
  font-size:36pt !important;
  letter-spacing:.10em !important;
}}

/* ── subtitle: amber rust ── */
.cv-sub  {{ color:#C06418 !important; }}

/* ── rule: gold gradient ── */
.cv-rule {{ background:linear-gradient(to right,transparent,rgba(212,175,55,.72),transparent) !important; }}

/* ── destinations: amber rust, no shadow ── */
.cv-dest {{
  color:rgba(212,175,55,0.88) !important;
  font-size:9pt !important;
  letter-spacing:.14em !important;
  text-shadow:none !important;
}}

/* ── dates: Cinzel, antique gold ── */
.cv-dates {{
  font-family:'Cinzel',serif !important;
  font-size:12pt !important;
  letter-spacing:.18em !important;
  color:rgba(212,175,55,0.92) !important;
  text-transform:uppercase !important;
}}

/* ── host: Cormorant italic, pure white ── */
.cv-host {{
  font-family:'Cormorant',serif !important;
  font-size:16pt !important;
  font-weight:400 !important;
  font-style:italic !important;
  letter-spacing:.03em !important;
  color:rgba(255,255,255,0.92) !important;
}}

/* ── intro page: tighten spacing + reduce font sizes to fit 142mm body ── */
.in-orn {{ margin-bottom:3mm !important; }}
.in-lbl {{ margin-bottom:4mm !important; }}
.in-q   {{ font-size:20pt !important; margin-bottom:5mm !important; }}
.in-p   {{ font-size:16pt !important; }}

/* ── intro page: deep mahogany background ── */
.intro {{ background:#1C1005 !important; }}
.in-img-ov {{
  background:linear-gradient(to bottom,
    rgba(28,16,5,0)    0%,
    rgba(28,16,5,0.08) 45%,
    rgba(28,16,5,0.50) 72%,
    rgba(28,16,5,0.84) 88%,
    rgba(28,16,5,0.95) 100%) !important;
}}
.in-img-lbl {{
  color:rgba(255,255,255,0.92) !important;
  font-size:8.5pt !important;
  text-shadow:1px 1px 0 rgba(0,0,0,0.55),-1px -1px 0 rgba(0,0,0,0.28) !important;
}}
.in-orn-l  {{ background:linear-gradient(to right,transparent,#C06418) !important; }}
.in-orn-r  {{ background:linear-gradient(to left,transparent,#C06418) !important; }}
.in-orn-d  {{ background:#C06418 !important; }}
.in-lbl    {{ color:#C06418 !important; }}
.in-stat-n {{ color:rgba(212,175,55,0.97) !important; }}

/* ── fixed footer — deep mahogany with amber border ── */
.v2-footer {{
  position:fixed; bottom:0; left:0; right:0; height:9mm; z-index:200;
  display:flex; align-items:center; justify-content:space-between;
  padding:0 12mm;
  background:rgba(12,6,2,0.97);
  border-top:.5px solid rgba(192,100,24,0.50);
}}
.v2-ft-brand {{
  font-family:'Cinzel',serif; font-size:6.5pt; letter-spacing:.32em;
  color:rgba(212,175,55,0.90); text-transform:uppercase;
}}
.v2-ft-phones {{
  font-family:'Manrope',sans-serif; font-size:8pt; font-weight:600;
  letter-spacing:.04em; color:rgba(237,233,223,0.92);
  display:flex; align-items:center; gap:3mm;
}}
.v2-ft-sep {{ color:rgba(192,100,24,0.45); }}
.v2-ft-wa  {{ color:rgba(212,175,55,0.72); font-size:7pt; font-weight:400; }}

/* ── info pages: deep mahogany background ── */
.pricing {{ background:#1C1005 !important; padding:14mm 16mm !important;
            justify-content:center !important; align-items:stretch !important; }}
.inc  {{ background:#1C1005 !important; padding-bottom:14mm !important; }}
.canc {{ background:#1C1005 !important; }}
.notes {{ background:#1C1005 !important; padding:8mm 13mm !important; }}

/* ── pricing layout ── */
.pr-cnt {{ display:flex; flex-direction:column; width:100%; }}
.pr-pg-title {{
  font-family:'Cinzel Decorative',serif; font-size:23pt; font-weight:700;
  color:#EDE9DF; margin-bottom:3mm;
}}
.pr-pg-rule {{
  width:100%; height:.5px;
  background:linear-gradient(to right,rgba(212,175,55,.72),transparent);
  margin-bottom:6mm;
}}
.pr-sections {{ display:flex; flex-direction:column; width:100%; }}
.pr-sec {{
  padding:5mm 0;
  border-bottom:.5px solid rgba(212,175,55,.18);
}}
.pr-sec:last-child {{ border-bottom:none; padding-bottom:0; }}
.pr-sec-lbl {{
  font-family:'Cinzel',serif; font-size:11pt; font-weight:700;
  letter-spacing:.14em; color:#D4AF37; text-transform:uppercase;
  margin-bottom:2.5mm;
}}
.pr-sec-txt {{
  font-family:'EB Garamond',serif; font-size:18pt;
  color:rgba(255,255,255,0.90); line-height:1.55;
}}

/* ── inclusions / exclusions ── */
.inc-list {{ gap:3mm !important; }}
.inc-list li {{ font-size:14pt !important; color:rgba(255,255,255,0.92) !important; }}

/* ── info page headings: gold replaces base #D4AF37 on mahogany ── */
.inc-h, .canc-h, .notes-h {{ color:#D4AF37 !important; }}

/* ── exclusion dash: gold on dark bg ── */
.ix {{ color:rgba(212,175,55,0.90) !important; }}
.inc-col-t {{
  color:#D4AF37 !important;
  border-bottom-color:rgba(212,175,55,.28) !important;
}}

/* ── cancellation note ── */
.canc-note {{ margin-bottom:7mm !important; font-size:16pt !important;
              color:rgba(255,255,255,0.86) !important; }}

/* ── notes: body text and borders ── */
.notes .notes-h {{ margin-bottom:4mm !important; }}
.nl {{ gap:1.5mm !important; }}
.nl li {{
  padding:2.5mm 7mm !important;
  border-left-color:rgba(212,175,55,.35) !important;
  background:rgba(255,255,255,.04) !important;
}}
.nl li strong {{ color:#FFFFFF !important; }}
.nl li p {{ color:rgba(255,255,255,0.86) !important; }}

/* ── contact box ── */
.ct {{ margin-top:3mm !important; border-color:rgba(212,175,55,.35) !important; }}
.ct-l {{ color:#D4AF37 !important; }}
.ct-s {{ color:rgba(255,255,255,0.55) !important; }}

/* ── cancellation tier overrides for mahogany background ── */
.canc-tier {{ background:rgba(255,255,255,.05) !important; }}
.canc-window {{ color:#FFFFFF !important; }}
.canc-refund {{ color:rgba(255,255,255,.95) !important; }}
.canc-desc {{ color:rgba(255,255,255,0.80) !important; }}
"""

FOOTER = (
    '<div class="v2-footer">'
    '<span class="v2-ft-brand">Bidesh &amp; Beyond</span>'
    '<span class="v2-ft-phones">'
    '+91 7001347896'
    '<span class="v2-ft-sep">&nbsp;&middot;&nbsp;</span>'
    '+84 38 215 4314&nbsp;<span class="v2-ft-wa">(WhatsApp)</span>'
    '</span>'
    '</div>'
)

# ─── Page builders ────────────────────────────────────────────────────────────

def cover():
    return f"""<div class="page">
  <div class="cv-bg" style="background:url('{I('cover_v2')}') center 40% / cover no-repeat"></div>
  <div class="cv-grad"></div>
  <div class="cv-f1"></div><div class="cv-f2"></div>
  <img class="cv-logo-tr" src="file://{LOGO}" alt="">
  <div class="cv-cnt">
    <div class="cv-brand">Bidesh &amp; Beyond</div>
    <div class="cv-pre">Durga Puja Special 2026</div>
    <h1 class="cv-title">SOUTH AFRICA</h1>
    <div class="cv-sub">Safaris, Winelands &amp; the Cape</div>
    <div class="cv-rule"></div>
    <div class="cv-dest">Johannesburg &nbsp;&middot;&nbsp; Kruger &nbsp;&middot;&nbsp; Garden Route &nbsp;&middot;&nbsp; Winelands &nbsp;&middot;&nbsp; Cape Town</div>
    <div class="cv-rule"></div>
    <div class="cv-dates">Oct 16 &ndash; Oct 28, 2026 &nbsp;&middot;&nbsp; 13 Days</div>
    <div class="cv-host">A curated group journey with Bidesh and Beyond</div>
  </div>
</div>"""


def intro():
    return f"""<div class="page intro">
  <img class="pg-logo" src="file://{LOGO}" alt="">
  <div class="in-img" style="background:url('{I('intro')}') center 40% / cover no-repeat">
    <div class="in-img-ov"></div>
    <div class="in-img-lbl">South Africa &nbsp;&middot;&nbsp; October 2026</div>
  </div>
  <div class="in-body">
    <div>
      <div class="in-orn">
        <div class="in-orn-l"></div><div class="in-orn-d"></div><div class="in-orn-r"></div>
      </div>
      <div class="in-lbl">A Journey Across the Rainbow Nation</div>
      <p class="in-q">&ldquo;From open safari plains stalked by the Big Five to the very tip of a continent at Cape Point &mdash; South Africa unfolds in wonders that leave you breathless.&rdquo;</p>
      <p class="in-p">Join Bidesh &amp; Beyond on an exclusive 13-day Durga Puja Special &mdash; Big Five safaris in Kruger, God&rsquo;s Window on the Panorama Route, the legendary Garden Route, Franschhoek wine estates and Table Mountain rising above Cape Town.</p>
    </div>
    <div class="in-stats">
      <div class="in-stat"><div class="in-stat-n">13</div><div class="in-stat-l">Days of<br>Adventure</div></div>
      <div class="in-stat"><div class="in-stat-n">7</div><div class="in-stat-l">Iconic<br>Destinations</div></div>
      <div class="in-stat"><div class="in-stat-n" style="font-size:13pt;line-height:1.3">Big<br>Five</div><div class="in-stat-l" style="margin-top:2mm">Full Day<br>Safari</div></div>
      <div class="in-stat"><div class="in-stat-n" style="font-size:13pt;line-height:1.3">Expert<br>Guide</div><div class="in-stat-l" style="margin-top:2mm">Throughout<br>the Tour</div></div>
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
    return f"""<div class="page day" style="background:#1C1005">
  <div class="d-bg" style="background-color:#1C1005;background-image:url('{I(img_key)}');background-position:{bg_pos};background-size:cover;background-repeat:no-repeat"></div>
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
    <div class="d-brd">Bidesh &amp; Beyond &nbsp;&middot;&nbsp; South Africa 2026</div>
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
        <div class="pr-sec-txt">&#8377;50,000 per person &nbsp;&middot;&nbsp; Payable at booking</div>
        <div style="font-family:'EB Garamond',serif;font-size:14pt;color:rgba(130,70,10,0.86);margin-top:1.5mm;line-height:1.4;font-style:italic;">
          &#9888;&nbsp; This booking amount is <strong>non-refundable</strong>.
        </div>
      </div>

      <div class="pr-sec">
        <div class="pr-sec-lbl">Step 2 &mdash; Final Payment &nbsp;<span style="font-size:10pt;letter-spacing:.06em;font-weight:400;color:rgba(30,20,5,0.58)">Due 45 days before departure</span></div>
        <div class="pr-sec-txt">
          <span style="display:block;margin-bottom:1.5mm;">&#10551;&nbsp; &#8377;1,90,000 per person &mdash; final balance</span>
          <span style="display:block;">&#10551;&nbsp; 5% GST + 2% TCS on full package value &mdash; payable in INR</span>
        </div>
      </div>

      <div class="pr-sec">
        <div class="pr-sec-lbl">Approximate Breakdown</div>
        <div class="pr-sec-txt" style="font-size:16pt;line-height:1.70;">
          <span style="display:flex;justify-content:space-between;max-width:165mm;">
            <span>Land Package</span>
            <span>&#8377;2,40,000</span>
          </span>
          <span style="display:flex;justify-content:space-between;max-width:165mm;">
            <span>5% GST</span><span>&#8377;12,000</span>
          </span>
          <span style="display:flex;justify-content:space-between;max-width:165mm;">
            <span>2% TCS</span><span>&#8377;4,800</span>
          </span>
          <span style="display:flex;justify-content:space-between;max-width:165mm;font-size:18pt;font-weight:700;margin-top:1.5mm;padding-top:2mm;border-top:.5px solid rgba(212,175,55,.22);">
            <span>Grand Total</span>
            <span style="color:#1B4332;">&#8377;2,56,800</span>
          </span>
        </div>
        <div style="font-family:'EB Garamond',serif;font-size:14pt;color:rgba(30,20,5,0.62);margin-top:1.5mm;line-height:1.4;">TCS is refundable / adjustable against tax liability via ITR filing.</div>
      </div>

      <div class="pr-sec">
        <div class="pr-sec-lbl">Tips &amp; Gratuities &nbsp;<span style="font-size:10pt;letter-spacing:.06em;font-weight:400;color:rgba(30,20,5,0.58)">Not included &mdash; payable on ground</span></div>
        <div class="pr-sec-txt">
          &#10551;&nbsp; $50 USD per person &mdash; for guides, drivers, safari rangers &amp; hotel staff
        </div>
        <div style="font-family:'EB Garamond',serif;font-size:14pt;color:rgba(30,20,5,0.62);margin-top:1.5mm;line-height:1.4;">No GST or TCS applicable. This is a direct cash payment made locally during the tour.</div>
      </div>

      <div class="pr-sec">
        <div class="pr-sec-lbl">To Book</div>
        <div class="pr-sec-txt" style="font-size:17pt;">
          Send a scanned copy of your passport (front &amp; back) along with the booking amount.<br>
          <strong style="color:#1B4332;">+91 7001347896</strong>
        </div>
      </div>

    </div>
  </div>
</div>"""


def inclusions():
    inc = [
        "All airport transfers within South Africa &mdash; arrivals, departures &amp; inter-city.",
        "Premium hotel &amp; safari lodge accommodation throughout (11 nights).",
        "Domestic flight: Johannesburg &rarr; George.",
        "Full-day Kruger National Park open vehicle game drive with expert ranger.",
        "All sightseeing with entrance tickets to every attraction on the itinerary.",
        "Graskop Gorge Lift Experience on the spectacular Panorama Route.",
        "Guided tour of Cango Caves, Cango Wildlife Ranch &amp; Safari Ostrich Farm.",
        "Tsitsikamma National Park &amp; Storms River Suspension Bridge.",
        "Franschhoek Wine Tram with two premium wine tastings.",
        "Full Cape Peninsula tour &mdash; Boulders Beach, Chapman&rsquo;s Peak &amp; Cape Point.",
        "Table Mountain Cableway (weather permitting) &amp; sunset cruise at Knysna.",
        "Daily Indian breakfast &amp; select lunches and dinners as per itinerary.",
        "South Africa Visa &mdash; fully arranged and processed by Bidesh &amp; Beyond.",
        "Dedicated trip leader throughout the entire tour.",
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
        "International return flights (India &harr; South Africa) &mdash; to be arranged independently.",
        "Travel &amp; Medical Insurance &mdash; strongly recommended, please arrange before departure.",
        "Tips &amp; Gratuities for guides, drivers, safari rangers &amp; hotel staff (approx. USD $50 per person).",
        "Minibar, in-room water bottles, hotel extras &amp; any add-ons not listed under inclusions.",
        "Optional activities &mdash; Cape Town helicopter ride, Bloukrans Bungee, Robben Island, zipline &amp; skydiving.",
        "Personal expenses &mdash; laundry, beverages &amp; personal shopping.",
        "Anything not explicitly mentioned under Inclusions.",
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
    TH = "font-family:'Cinzel',serif;font-size:12pt;font-weight:700;letter-spacing:.08em;color:#FFFFFF;padding:4.5mm 5mm;text-align:left;background:#1B4332;"
    TD = "font-family:'EB Garamond',serif;font-size:16pt;color:#1C1005;padding:5mm 5mm;vertical-align:top;line-height:1.44;"
    TR_A = "background:#F5EDDF;"
    TR_B = "background:#EFE3CF;"
    SUB = "font-family:'EB Garamond',serif;font-size:13pt;font-style:italic;color:rgba(30,20,5,0.60);display:block;margin-top:0.8mm;"
    return f"""<div class="page canc" style="padding:9mm 13mm 12mm;">
  <img class="pg-logo" src="file://{LOGO}" alt="">
  <img class="logo-wm" src="file://{LOGO}" alt="">
  <div class="canc-h">Terms &amp; Conditions</div>
  <div class="canc-sub">Cancellation &amp; Refund Policy</div>
  <div class="canc-rule"></div>
  <p style="font-family:'EB Garamond',serif;font-size:13.5pt;color:rgba(30,20,5,0.78);line-height:1.45;margin:0 0 5mm;">The following policy applies from the date of written cancellation received by Bidesh &amp; Beyond. The &#8377;50,000 booking amount is non-refundable under all circumstances.</p>

  <table style="width:100%;border-collapse:collapse;margin-bottom:5.5mm;">
    <thead>
      <tr>
        <th style="{TH}border-radius:3px 0 0 0;width:38%;">Cancellation Window</th>
        <th style="{TH}text-align:center;width:29%;white-space:nowrap;">&#8377;50,000 Booking</th>
        <th style="{TH}text-align:center;white-space:nowrap;border-radius:0 3px 0 0;">Final Payment</th>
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
        <td style="{TD}text-align:center;color:#1A6B1A;font-weight:700;">50% Refundable<span style="{SUB}">50% of final payment refundable after processing &amp; conversion charges</span></td>
      </tr>
      <tr style="{TR_A}">
        <td style="{TD}font-weight:600;">Less than 30 days<br><span style="font-size:12pt;font-weight:400;color:rgba(30,20,5,0.58);">incl. no-show</span></td>
        <td style="{TD}text-align:center;color:#8B1A1A;font-weight:700;white-space:nowrap;">Non-Refundable</td>
        <td style="{TD}text-align:center;color:#8B1A1A;font-weight:700;">No refund<span style="{SUB}">All commitments fully confirmed</span></td>
      </tr>
    </tbody>
  </table>

  <div style="border-top:1px solid #1B4332;padding-top:4mm;">
    <div style="font-family:'Cinzel',serif;font-size:10pt;font-weight:700;letter-spacing:.20em;color:#1B4332;text-transform:uppercase;margin-bottom:3mm;">Other Provisions</div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:5mm 7mm;">
      <div style="font-family:'EB Garamond',serif;font-size:14.5pt;color:rgba(30,20,5,0.84);line-height:1.46;"><strong style="color:#1B4332;">Force Majeure</strong> — No refund if the tour is disrupted by natural disasters, extreme weather, government orders, civil unrest, airline disruptions, pandemics, or any event beyond our control.</div>
      <div style="font-family:'EB Garamond',serif;font-size:14.5pt;color:rgba(30,20,5,0.84);line-height:1.46;"><strong style="color:#1B4332;">Itinerary Changes</strong> — Bidesh &amp; Beyond reserves the right to alter, substitute or omit any part of the itinerary for safety or operational reasons without liability.</div>
      <div style="font-family:'EB Garamond',serif;font-size:14.5pt;color:rgba(30,20,5,0.84);line-height:1.46;"><strong style="color:#1B4332;">Processing &amp; Conversion Charges</strong> — Any transaction, currency conversion or payment gateway fees incurred will be deducted from applicable refund amounts.</div>
      <div style="font-family:'EB Garamond',serif;font-size:14.5pt;color:rgba(30,20,5,0.84);line-height:1.46;"><strong style="color:#1B4332;">Refund Timeline</strong> — Approved refunds are processed within 14–21 working days, subject to banking and payment processing timelines.</div>
    </div>
  </div>

  <div style="margin-top:5mm;border-top:.5px solid rgba(27,67,50,0.18);padding-top:4mm;display:flex;justify-content:space-between;align-items:center;">
    <div style="font-family:'EB Garamond',serif;font-size:14pt;color:rgba(30,20,5,0.70);font-style:italic;">To initiate a cancellation, submit a written request to Bidesh &amp; Beyond.<br>Verbal requests are not accepted and will not be processed.</div>
    <div style="text-align:right;flex-shrink:0;margin-left:8mm;">
      <div style="font-family:'Cinzel',serif;font-size:9pt;letter-spacing:.18em;color:#1B4332;text-transform:uppercase;margin-bottom:1mm;">Contact</div>
      <div style="font-family:'Cinzel Decorative',serif;font-size:15pt;font-weight:700;color:#1C1005;">+91 7001347896</div>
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
      <strong>Safari Etiquette</strong>
      <p>Neutral-coloured clothing (khaki, olive, brown) is recommended for game drives. Avoid bright colours and strong perfume. Always follow ranger instructions and remain seated in the vehicle during drives &mdash; the Big Five can approach extremely close.</p>
    </li>
    <li>
      <strong>Physical Activity Level</strong>
      <p>The tour involves moderate activity: game drives, coastal walks and vineyard strolls. Boulders Beach penguin colony requires a short walk on uneven paths. Optional activities like Bloukrans Bungee and Graskop zipline are physically demanding &mdash; these are completely at guests&rsquo; discretion.</p>
    </li>
    <li>
      <strong>South Africa Visa</strong>
      <p>Indian passport holders require a visa for South Africa. Bidesh &amp; Beyond provides full visa processing. A scanned copy of your passport (front &amp; back) must be submitted at least 45 days before departure.</p>
    </li>
    <li>
      <strong>Cape Town Weather</strong>
      <p>October is spring in Cape Town &mdash; warm and pleasant but with occasional wind. Table Mountain cableway may be closed on high-wind days; weather-permitting alternatives are planned. Light layers and a windproof jacket are recommended.</p>
    </li>
  </ul>
  <div class="ct">
    <div class="ct-l">Bookings &amp; Enquiries</div>
    <div class="ct-n">+91 7001347896</div>
    <div class="ct-s">Spaces are limited &nbsp;&middot;&nbsp; Bidesh and Beyond</div>
  </div>
</div>"""


def build():
    import re
    base_css = re.sub(
        r'(html\s*,\s*body\s*\{[^}]*)background\s*:#1A1A1A\s*;?',
        r'\1',
        ka4.CSS
    )
    base_css = re.sub(
        r'(\.d-bg\s*\{[^}]*)background-position\s*:[^;]+!important',
        lambda m: m.group(1) + 'background-position:inherit',
        base_css
    )
    pages = [cover(), intro()]
    for num, date_lbl, loc, title, body, acts, img_key, bg_pos, font in DAYS:
        pages.append(day_page(num, date_lbl, loc, title, body, acts, img_key, bg_pos, font))
    pages += [pricing(), inclusions(), exclusions(), cancellation(), notes()]
    return (
        '<!DOCTYPE html><html lang="en"><head>'
        '<meta charset="utf-8">'
        '<title>South Africa 2026 — Bidesh &amp; Beyond</title>'
        f'<style>{base_css}</style>'
        f'<style>{EXTRA_CSS}</style>'
        f'</head><body style="background:transparent">{FOOTER}'
        + "".join(pages)
        + '</body></html>'
    )


async def main():
    html = build()
    Path(TMP).write_text(html, encoding="utf-8")
    print("Rendering South Africa A4 PDF…")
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
