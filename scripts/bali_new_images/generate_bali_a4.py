#!/usr/bin/env python3
"""Bali Brochure — A4 (210 × 297mm).
Bali + Nusa Penida Group Tour — Bidesh & Beyond, Oct–Nov 2026.
Light tropical theme: ocean teal (#0A6E8A) + temple gold (#C69A3A) on warm ivory.
Same CSS architecture as Vietnam: ka4.CSS base + EXTRA_CSS overrides.
"""
import asyncio, os, sys
from pathlib import Path
from playwright.async_api import async_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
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
    ("00", "24 October", "India &rarr; Bali", "The Journey Begins",
     "The adventure begins the moment you leave home. Make your way to your nearest international airport and board your flight to Bali &mdash; the Island of Gods awaits. Guests may fly from any city in India via Kuala Lumpur, Singapore, or Bangkok depending on availability. Let the anticipation build with every hour in the air.",
     [], "d00", "center 25%", "cormorant"),

    ("01", "25 October", "Bali &mdash; Arrival", "Welcome to the Island of Gods",
     "Touch down on the Island of Gods. As you clear immigration at Ngurah Rai, our local representative will be waiting to welcome you with a garland. Transfer to the hotel, freshen up, and spend a quiet evening soaking in Bali&rsquo;s warm tropical air before the journey truly begins at the Welcome Dinner.",
     [("Arrival",        "Land at Ngurah Rai International Airport. Clear immigration and collect baggage."),
      ("Transfer",       "Meet our local representative and transfer to the hotel for check-in."),
      ("Evening",        "Settle in and absorb the warm, tropical atmosphere of the island at leisure."),
      ("Welcome Dinner", "Gather with your fellow travellers for a lavish welcome dinner &mdash; the beginning of an extraordinary adventure."),
      ("Overnight",      "Bali.")],
     "d01", "center 50%", "cormorant"),

    ("02", "26 October", "Bedugul Highlands &middot; Bali", "Rice Terraces &amp; Highland Temples",
     "From the sweeping terraced valleys of Tegalalang to the mist-draped water temple floating serenely on Lake Beratan, today reveals Bali&rsquo;s most iconic highland landscapes. Swing above the jungle canopy, frame the world&rsquo;s most photographed ceremonial gate, and let Bali&rsquo;s timeless beauty wash over you.",
     [("Tegalalang",      "Explore the iconic stepped rice paddies surrounded by Bali&rsquo;s lush green landscape."),
      ("Bali Swing",      "Optional &mdash; soar above the jungle canopy and capture breathtaking aerial photographs."),
      ("Handara Gate",    "Bali&rsquo;s most photographed landmark &mdash; a dramatic ceremonial gate set against mountain greenery."),
      ("Lunch",           "Lavish lunch at an Indian Restaurant."),
      ("Ulun Danu Temple","The stunning water temple floating serenely on Beratan Lake, amidst the misty Bedugul highlands."),
      ("Dinner",          "Indian Restaurant."),
      ("Overnight",       "Bali.")],
     "d02", "center center", "cormorant"),

    ("03", "27 October", "South Bali &mdash; Uluwatu", "Clifftop Temples &amp; Kecak Sunset",
     "South Bali&rsquo;s dramatic coastline delivers sheer limestone cliffs plunging into turquoise waters and one of Indonesia&rsquo;s most sacred clifftop temples. As the sun sinks towards the horizon, the Kecak Fire Dance begins &mdash; a hypnotic Ramayana performance that turns the evening sky into pure theatre.",
     [("Nusa Dua",      "Optional water sports &mdash; Parasailing, Jet Ski, Banana Boat and more."),
      ("Melasti Beach",  "Dramatic cliffside beach with crystal-clear waters and cinematic viewpoints."),
      ("Lunch",          "Indian or Indonesian Restaurant."),
      ("Uluwatu Temple", "The legendary cliff-top temple perched above the Indian Ocean &mdash; one of Bali&rsquo;s most sacred sites."),
      ("Kecak Dance",    "Witness the mesmerising Kecak Fire Dance at sunset, inspired by the epic Ramayana."),
      ("Dinner",         "Indian Buffet Dinner."),
      ("Overnight",      "Bali.")],
     "d03", "center 30%", "cormorant"),

    ("04", "28 October", "Nusa Penida &mdash; East", "The Untouched Island",
     "Cross the sparkling strait by speed boat and arrive on Nusa Penida &mdash; a raw, dramatic island that feels like the world forgot to tame it. Towering cliffs, hidden beaches carved from ancient limestone, and jungle-framed ocean views await at every turn.",
     [("Speed Boat",    "Early morning transfer by speed boat from Sanur Harbour to Nusa Penida Island."),
      ("Lunch",          "Indian Restaurant."),
      ("Tree House",     "An iconic jungle platform with sweeping ocean panoramas."),
      ("Atuh Beach",     "A secluded cove framed by dramatic cliffs &mdash; one of Indonesia&rsquo;s finest hidden beaches."),
      ("Diamond Beach",  "Pristine white sand beach accessible via cliffside stairs &mdash; a world-class photograph."),
      ("Dinner",         "Indian Restaurant."),
      ("Overnight",      "Nusa Penida.")],
     "d04", "center 35%", "cormorant"),

    ("05", "29 October", "Nusa Penida &mdash; West", "Manta Rays &amp; Dramatic Coastlines",
     "Swim alongside gentle manta rays in the crystal-clear waters of Nusa Penida, then discover some of the most otherworldly coastal landscapes on earth &mdash; a natural infinity pool, a dramatic sea arch, and the iconic T-Rex shaped peninsula with turquoise waters that plunge away far below.",
     [("Snorkelling",       "Optional &mdash; swim alongside majestic manta rays at designated snorkelling points in Nusa Penida&rsquo;s crystal waters."),
      ("Lunch",              "Indian Restaurant."),
      ("Angel&rsquo;s Billabong", "A natural infinity pool carved into the rock by the ocean."),
      ("Broken Beach",       "A dramatic natural arch framing the deep blue sea below."),
      ("Kelingking Beach",   "Bali&rsquo;s most iconic cliffside viewpoint &mdash; the T-Rex shaped peninsula with turquoise waters far below."),
      ("Sunset",             "A golden sunset over the dramatic western coastline."),
      ("Dinner",             "Indian Restaurant."),
      ("Overnight",          "Nusa Penida.")],
     "d05", "center 20%", "cormorant"),

    ("06", "30 October", "Ubud &middot; Kintamani &middot; Bali", "Volcanoes, Waterfalls &amp; Ubud",
     "Bid farewell to Nusa Penida and return to Bali for a day of natural wonders. A roaring cascade in a jungle clearing, the world&rsquo;s rarest coffee, sweeping panoramas of an active volcano, and the vibrant artisan streets of Ubud &mdash; today Bali reveals every breathtaking side of itself.",
     [("Speed Boat Return",   "Morning return to Sanur Harbour by speed boat. Transfer back to Bali hotel."),
      ("Tegenungan Waterfall","A stunning cascade surrounded by lush tropical jungle."),
      ("Luwak Coffee",        "Explore and taste one of the world&rsquo;s rarest coffees at a traditional Luwak plantation."),
      ("Kintamani",           "Panoramic views of Mount Batur &mdash; an active volcano rising above a vast ancient caldera."),
      ("Lunch",               "Indonesian Buffet Lunch with spectacular volcanic panorama views."),
      ("Ubud Market",         "The vibrant local market for Balinese handicrafts, textiles, silver jewellery and artwork."),
      ("Dinner",              "Indian Restaurant."),
      ("Overnight",           "Bali.")],
     "d06", "center 40%", "cormorant"),

    ("07", "31 October", "Bali &mdash; At Leisure", "Your Day, Your Bali",
     "A free day to experience Bali entirely on your own terms. Sleep in, explore a hidden caf&eacute;, indulge in a traditional Balinese massage, or simply lounge by the pool. Then as the sun sets over the island on our final evening, we gather one last time to celebrate the journey &mdash; and each other.",
     [("Free Day",        "Explore at leisure &mdash; spas, beach clubs, caf&eacute;s, shopping, or pure poolside relaxation."),
      ("Optional",         "ATV Ride, River Rafting, Water Sports, Spa treatments &mdash; all at own expense."),
      ("Farewell Dinner",  "A grand farewell celebration with music, dancing, and memories to last a lifetime."),
      ("Overnight",        "Bali.")],
     "d07", "center 30%", "cormorant"),

    ("08", "01 November", "Bali &rarr; Home", "Until We Meet Again",
     "Your final Balinese morning. Enjoy a leisurely breakfast, pack your bags full of memories, and transfer to Ngurah Rai International Airport for your return flight home. Bali stays with you long after the journey ends &mdash; in every photograph, every friendship, and every extraordinary moment of this island.",
     [], "d08", "center 55%", "cormorant"),
]

# ─── Bali-specific CSS — light tropical theme ──────────────────────────────────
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
 * PALETTE — "Tropical Lagoon & Temple Gold" (Bali premium print)
 *   #0A6E8A  Ocean Teal     — primary accent (Indian Ocean, rice-paddy water)
 *   #C69A3A  Temple Gold    — secondary accent (temple gilding, offerings, sunset)
 *   #F5F1EA  Warm Ivory     — info page backgrounds (premium, clean, light-themed)
 *   #E2F2F6  Soft Aqua      — intro page background (light tropical)
 *   #08303D  Deep Ocean     — day page background fallback (dark contrast for bright images)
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

/* ── Subtle top gradient only — keeps day num/label readable on bright tropical photos ── */
.d-grad {{
  background:linear-gradient(
    to bottom,
    rgba(5,28,38,0.55)  0%,
    rgba(5,28,38,0.30) 28%,
    rgba(5,28,38,0.00) 48%
  ) !important;
}}

/* ── clear dark overlay from d-cnt ── */
.d-cnt {{ background:none; }}

/* ── day number: temple gold ── */
.d-num {{
  color:rgba(198,154,58,0.97) !important;
  text-shadow:
    2px 2px 0 rgba(0,0,0,0.55),
   -1px -1px 0 rgba(0,0,0,0.28);
}}

/* ── date label: pale sky teal, readable on dark gradient ── */
.d-lbl {{
  font-family:'Cinzel',serif !important;
  color:rgba(180,232,248,0.95) !important;
  -webkit-text-stroke:0.3px rgba(5,20,30,0.45) !important;
  text-shadow:none !important;
}}

/* ── title: pure white with subtle shadow ── */
.d-title {{
  color:#FFFFFF !important;
  text-shadow:
    1px 1px 0 rgba(0,0,0,0.55),
   -1px -1px 0 rgba(0,0,0,0.25);
}}

/* ── rule: teal tint ── */
.d-gold-rule {{ background:rgba(10,110,138,0.48) !important; }}

/* ── card: deep ocean teal overlay ── */
.d-card {{
  background:rgba(5,35,50,0.78) !important;
  border:.5px solid rgba(10,110,138,0.32) !important;
}}

/* ── bullet dot: temple gold ── */
.d-dot {{ color:rgba(198,154,58,0.90) !important; }}

/* ── body text: pure white ── */
.d-body, .d-body-only {{ color:rgba(255,255,255,0.93) !important; }}
.d-acts li {{ color:rgba(255,255,255,0.88) !important; }}

/* ── corner logo: slightly dimmed ── */
.pg-logo {{ opacity:0.50 !important; }}

/* ── cover logo: full size and visible ── */
.cv-logo-tr {{ width:24mm !important; height:24mm !important; opacity:1.0 !important; }}
.cv-brand   {{ font-size:14pt !important; letter-spacing:.40em !important; }}
.cv-pre     {{ font-size:12pt !important; letter-spacing:.28em !important; }}

/* ── full-page logo watermark for info pages ── */
.logo-wm {{
  position:absolute; top:50%; left:50%;
  transform:translate(-50%,-50%);
  width:140mm; height:140mm;
  object-fit:contain; opacity:0.06;
  z-index:2; pointer-events:none;
}}

/* ── cover gradient: dark top for text, clears by 65%, reveals sunset below ── */
.cv-grad {{
  background:linear-gradient(to bottom,
    rgba(5,25,32,0.72)  0%,
    rgba(5,25,32,0.62) 18%,
    rgba(5,25,32,0.48) 34%,
    rgba(5,25,32,0.28) 48%,
    rgba(5,25,32,0.10) 60%,
    rgba(5,25,32,0.00) 68%,
    rgba(5,25,32,0.00) 100%) !important;
}}

/* ── cover: pale sky teal subtitle, temple gold rule ── */
.cv-sub  {{ color:rgba(180,232,248,0.90) !important; }}
.cv-rule {{ background:linear-gradient(to right,transparent,rgba(198,154,58,.72),transparent) !important; }}

/* ── destinations line: warm ivory ── */
.cv-dest {{
  font-size:10pt !important;
  letter-spacing:.12em !important;
  color:rgba(240,235,220,0.92) !important;
  text-shadow:none !important;
}}

/* ── dates line: Cinzel, temple gold ── */
.cv-dates {{
  font-family:'Cinzel',serif !important;
  font-size:12pt !important;
  letter-spacing:.18em !important;
  color:rgba(198,154,58,0.95) !important;
  text-transform:uppercase !important;
}}

/* ── host line: Cormorant italic, pure white ── */
.cv-host {{
  font-family:'Cormorant',serif !important;
  font-size:16pt !important;
  font-weight:400 !important;
  font-style:italic !important;
  letter-spacing:.03em !important;
  color:rgba(255,255,255,0.92) !important;
}}

/* ── intro page: soft aqua canvas ── */
.intro {{ background:#E2F2F6 !important; }}
.in-img-ov {{
  background:linear-gradient(to bottom,
    rgba(226,242,246,0)    0%,
    rgba(226,242,246,0.06) 45%,
    rgba(226,242,246,0.52) 72%,
    rgba(226,242,246,0.90) 90%,
    rgba(226,242,246,1.00) 100%) !important;
}}
.in-img-lbl {{
  color:rgba(255,255,255,0.92) !important;
  font-size:8.5pt !important;
  text-shadow:1px 1px 0 rgba(0,0,0,0.55),-1px -1px 0 rgba(0,0,0,0.28) !important;
}}
.in-orn-l  {{ background:linear-gradient(to right,transparent,#C69A3A) !important; }}
.in-orn-r  {{ background:linear-gradient(to left,transparent,#C69A3A) !important; }}
.in-orn-d  {{ background:#C69A3A !important; }}
.in-lbl    {{ color:#0A5870 !important; }}
.in-stat-n {{ color:rgba(10,110,138,0.97) !important; }}
.in-q      {{ color:rgba(5,40,55,0.78) !important; }}
.in-p      {{ color:rgba(5,40,55,0.80) !important; }}

/* ── fixed footer: deep ocean teal with teal border ── */
.v2-footer {{
  position:fixed; bottom:0; left:0; right:0; height:9mm; z-index:200;
  display:flex; align-items:center; justify-content:space-between;
  padding:0 12mm;
  background:rgba(5,28,38,0.97) !important;
  border-top:.5px solid rgba(10,110,138,0.55) !important;
}}
.v2-ft-brand  {{ color:rgba(198,154,58,0.90) !important; }}
.v2-ft-phones {{ font-family:'Manrope',sans-serif; font-size:8pt; font-weight:600;
                 letter-spacing:.04em; color:rgba(237,233,223,0.92) !important; }}

/* ── info pages: warm ivory background (LIGHT THEME) ── */
.pricing {{ background:#F5F1EA !important; padding:14mm 16mm !important;
            justify-content:center !important; align-items:stretch !important; }}
.inc     {{ background:#F5F1EA !important; padding-bottom:14mm !important; }}
.canc    {{ background:#F5F1EA !important; }}
.notes   {{ background:#F5F1EA !important; padding:8mm 13mm !important; }}

/* ── pricing layout ── */
.pr-cnt {{ display:flex; flex-direction:column; width:100%; }}
.pr-pg-title {{
  font-family:'Cinzel Decorative',serif; font-size:22pt; font-weight:700;
  color:#0A5870; margin-bottom:3mm;
}}
.pr-pg-rule {{
  width:100%; height:.5px;
  background:linear-gradient(to right,rgba(198,154,58,.72),transparent);
  margin-bottom:6mm;
}}
.pr-sections {{ display:flex; flex-direction:column; width:100%; }}
.pr-sec {{
  padding:4.5mm 0;
  border-bottom:.5px solid rgba(10,110,138,.18);
}}
.pr-sec:last-child {{ border-bottom:none; padding-bottom:0; }}
.pr-sec-lbl {{
  font-family:'Cinzel',serif; font-size:10.5pt; font-weight:700;
  letter-spacing:.14em; color:#C69A3A; text-transform:uppercase;
  margin-bottom:2mm;
}}
.pr-sec-txt {{
  font-family:'EB Garamond',serif; font-size:16pt;
  color:rgba(5,40,55,0.88); line-height:1.55;
}}
.pr-sec-note {{
  font-family:'EB Garamond',serif; font-size:12pt;
  color:rgba(5,40,55,0.65); margin-top:1.5mm; line-height:1.4;
}}
.pr-sec-note-warn {{
  color:rgba(150,80,0,0.78) !important; font-style:italic;
}}

/* ── inclusions / exclusions: dark text on ivory ── */
.inc-list {{ gap:3.5mm !important; }}
.inc-list li {{ font-size:14.5pt !important; color:rgba(5,40,55,0.88) !important; }}
.inc-h   {{ color:#0A5870 !important; }}
.inc-sub {{ color:rgba(10,110,138,0.72) !important; }}
.inc-rule {{ background:linear-gradient(to right,rgba(198,154,58,.70),transparent) !important; }}
.inc-col-t {{ color:rgba(10,110,138,0.70) !important;
              border-bottom-color:rgba(198,154,58,.28) !important; }}
.it {{ color:rgba(10,110,138,0.80) !important; }}
.ix {{ color:rgba(198,154,58,0.85) !important; }}

/* ── cancellation page: dark text on ivory, compact 4-tier layout ── */
.canc-h    {{ color:#0A5870 !important; }}
.canc-sub  {{ color:rgba(10,110,138,0.70) !important; }}
.canc-rule {{ background:linear-gradient(to right,rgba(198,154,58,.70),transparent) !important; }}
.canc-note {{ color:rgba(5,40,55,0.80) !important; font-size:13pt !important;
              line-height:1.45 !important; margin-bottom:4mm !important; }}
.canc-tiers {{ gap:2.5mm !important; }}
.canc-tier  {{ padding:3mm 5mm !important;
               background:rgba(10,110,138,0.05) !important;
               border-color:rgba(10,110,138,0.22) !important; }}
.canc-tier-hd {{ align-items:center !important; gap:2mm !important;
                 margin-bottom:0.5mm !important; }}
.canc-icon   {{ font-size:10pt !important; }}
.canc-window {{ color:rgba(5,40,55,0.88) !important; font-size:10.5pt !important; }}
.canc-refund {{ color:#0A5870 !important; font-size:16pt !important;
                margin:0.5mm 0 !important; line-height:1.2 !important; }}
.canc-desc   {{ color:rgba(5,40,55,0.75) !important; font-size:12pt !important;
                line-height:1.4 !important; margin-top:0 !important; }}

/* ── notes page: dark text on ivory, compact 4-item layout ── */
.notes-h {{ color:#0A5870 !important; }}
.nl {{ gap:2mm !important; }}
.nl li {{
  padding:2.5mm 6mm !important;
  border-left-color:rgba(198,154,58,.45) !important;
  background:rgba(10,110,138,.04) !important;
}}
.nl li strong {{ color:#0A5870 !important; font-size:10.5pt !important;
                 display:block !important; margin-bottom:1mm !important; }}
.nl li p {{ color:rgba(5,40,55,0.82) !important; font-size:12pt !important;
            line-height:1.44 !important; margin:0 !important; }}
.ct {{ border-color:rgba(198,154,58,.40) !important; margin-top:2.5mm !important; }}
.ct-l {{ color:#C69A3A !important; }}
.ct-n {{ color:#0A5870 !important; }}
.ct-s {{ color:rgba(5,40,55,0.55) !important; }}
"""

FOOTER = (
    '<div class="v2-footer">'
    '<span class="v2-ft-brand">Bidesh &amp; Beyond</span>'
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
    <div class="cv-pre">Group Tour &middot; 2026</div>
    <h1 class="cv-title">BALI</h1>
    <div class="cv-sub">with Nusa Penida</div>
    <div class="cv-rule"></div>
    <div class="cv-dest">Bali &nbsp;&middot;&nbsp; Uluwatu &nbsp;&middot;&nbsp; Ubud &nbsp;&middot;&nbsp; Kintamani &nbsp;&middot;&nbsp; Nusa Penida</div>
    <div class="cv-rule"></div>
    <div class="cv-dates">Oct 24 &ndash; Nov 01, 2026 &nbsp;&middot;&nbsp; 9 Days</div>
    <div class="cv-host">A curated group tour with Bidesh and Beyond</div>
  </div>
</div>"""


def intro():
    return f"""<div class="page intro">
  <img class="pg-logo" src="file://{LOGO}" alt="">
  <div class="in-img" style="background:url('{I('intro')}') center 35% / cover no-repeat">
    <div class="in-img-ov"></div>
    <div class="in-img-lbl">Bali &amp; Nusa Penida &nbsp;&middot;&nbsp; October 2026</div>
  </div>
  <div class="in-body">
    <div>
      <div class="in-orn">
        <div class="in-orn-l"></div><div class="in-orn-d"></div><div class="in-orn-r"></div>
      </div>
      <div class="in-lbl">Into the Heart of the Tropics</div>
      <p class="in-q">&ldquo;Where terraced emerald valleys meet the ocean, where ancient temples crown volcanic peaks &mdash; Bali is not just a destination, it is a feeling.&rdquo;</p>
      <p class="in-p">Join Bidesh &amp; Beyond on an extraordinary 8-day journey through Bali and the untouched island of Nusa Penida &mdash; two of Southeast Asia&rsquo;s most breathtaking destinations. From misty highland temples and volcanic panoramas to hidden cliffside beaches and manta ray encounters, every day brings a new wonder.</p>
    </div>
    <div class="in-stats">
      <div class="in-stat"><div class="in-stat-n">8</div><div class="in-stat-l">Days of<br>Adventure</div></div>
      <div class="in-stat"><div class="in-stat-n">2</div><div class="in-stat-l">Islands<br>Explored</div></div>
      <div class="in-stat"><div class="in-stat-n">7</div><div class="in-stat-l">Nights<br>in Paradise</div></div>
      <div class="in-stat"><div class="in-stat-n" style="font-size:11pt;line-height:1.3">Nusa<br>Penida</div><div class="in-stat-l" style="margin-top:2mm">Island<br>Highlight</div></div>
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
    s_num = s_lbl = s_ttl = ""
    return f"""<div class="page day" style="background:#08303D">
  <div class="d-bg" style="background-color:#08303D;background-image:url('{I(img_key)}');background-position:{bg_pos};background-size:cover;background-repeat:no-repeat"></div>
  <div class="d-grad"></div>
  <img class="pg-logo" src="file://{LOGO}" alt="">
  <div class="d-cnt">
    <div class="d-num-row">
      <span class="d-num"{s_num}>{num}</span>
      <div class="d-gold-rule"></div>
    </div>
    <div class="d-lbl"{s_lbl}>{date_lbl} &nbsp;|&nbsp; {loc}</div>
    <h2 class="d-title {font}"{s_ttl}>{title}</h2>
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
          &#9888;&nbsp; This advance is <strong>non-refundable</strong> under any circumstances.
        </div>
      </div>

      <div class="pr-sec">
        <div class="pr-sec-lbl">Step 2 &mdash; Final Payment &nbsp;<span style="font-size:9pt;font-weight:400;color:rgba(5,40,55,0.55);letter-spacing:.02em;">(due 30 days before departure)</span></div>
        <div class="pr-sec-txt">
          <span style="display:block;margin-bottom:1.5mm;">&#10551;&nbsp; $530 USD per person &mdash; via authorised forex partner</span>
          <span style="display:block;">&#10551;&nbsp; 5% GST + 2% TCS on full package value &mdash; payable in INR</span>
        </div>
        <div class="pr-sec-note pr-sec-note-warn">
          &#9888;&nbsp; Final payment is <strong>non-refundable</strong> once made.
        </div>
      </div>

      <div class="pr-sec">
        <div class="pr-sec-lbl">Approximate Breakdown <span style="font-size:9pt;font-weight:400;color:rgba(5,40,55,0.55);letter-spacing:.02em;">(at &#8377;96/USD)</span></div>
        <div class="pr-sec-txt" style="font-size:14pt;line-height:1.65;">
          <span style="display:flex;justify-content:space-between;"><span>Land package &nbsp;&#8377;30,000 + $530 USD</span><span style="color:#0A5870;">&#8377;80,880</span></span>
          <span style="display:flex;justify-content:space-between;"><span>5% GST on &#8377;80,880</span><span style="color:#0A5870;">&#8377;&nbsp;4,044</span></span>
          <span style="display:flex;justify-content:space-between;"><span>2% TCS on &#8377;80,880</span><span style="color:#0A5870;">&#8377;&nbsp;1,618</span></span>
          <span style="display:flex;justify-content:space-between;border-top:.5px solid rgba(10,110,138,.22);margin-top:1.5mm;padding-top:1.5mm;font-weight:700;font-size:16pt;">
            <span>Grand Total (approx.)</span><span style="color:#0A5870;">&#8377;86,542</span>
          </span>
        </div>
        <div class="pr-sec-note" style="color:rgba(5,40,55,0.52);font-size:11pt;">
          Exchange rate and tax are subject to change at time of payment. TCS is refundable / adjustable via ITR filing.
        </div>
      </div>

      <div class="pr-sec">
        <div class="pr-sec-lbl">To Book</div>
        <div class="pr-sec-txt">Send scanned passport (front &amp; back) with &#8377;30,000 advance to confirm your seat.<br>
        <span style="font-size:15pt;">+91 7001347896 &nbsp;&middot;&nbsp; Call or WhatsApp</span></div>
      </div>

    </div>
  </div>
</div>"""


def inclusions():
    inc = [
        "4&#9733; / 5&#9733; category hotels throughout the tour.",
        "We apply for your Bali Visa on Arrival (VOA) on your behalf &mdash; all documentation assistance included.",
        "All sightseeing as per itinerary.",
        "All airport and inter-hotel transfers.",
        "Entry tickets to all mentioned attractions (excluding optional activities).",
        "Speed boat transfers to &amp; from Nusa Penida (Days 04 and 06).",
        "7&times; Breakfast (Days 01&ndash;07).",
        "5&times; Lunch (Days 02&ndash;06).",
        "7&times; Dinner (Days 01&ndash;07).",
        "Dedicated Trip Manager throughout the tour.",
        "Bidesh &amp; Beyond on-ground support.",
    ]
    il = "\n".join(f'<li><span class="it">&#10022;</span>{x}</li>' for x in inc)
    return f"""<div class="page inc">
  <img class="pg-logo" src="file://{LOGO}" alt="">
  <img class="logo-wm" src="file://{LOGO}" alt="">
  <div class="inc-h">Bali Package</div>
  <div class="inc-sub">What&rsquo;s Included</div>
  <div class="inc-rule"></div>
  <div class="inc-col-t">All of the following is covered in your package</div>
  <ul class="inc-list">{il}</ul>
</div>"""


def exclusions():
    exc = [
        "Roundtrip International Airfares &mdash; to be arranged independently.",
        "Packaged Drinking Water.",
        "Alcoholic Beverages or Soft Drinks.",
        "Tips &amp; Gratuities &mdash; approx. $40 USD per person for drivers, guides &amp; hotel staff.",
        "Optional Activities: Bali Swing, ATV Ride, River Rafting, Water Sports, Spa, Snorkelling, etc.",
        "Day 07 (Leisure Day) Lunch &mdash; at own expense.",
        "Anything not mentioned in Inclusions.",
    ]
    el = "\n".join(f'<li><span class="ix">&ndash;</span>{x}</li>' for x in exc)
    return f"""<div class="page inc">
  <img class="pg-logo" src="file://{LOGO}" alt="">
  <img class="logo-wm" src="file://{LOGO}" alt="">
  <div class="inc-h">Bali Package</div>
  <div class="inc-sub">What&rsquo;s Excluded</div>
  <div class="inc-rule"></div>
  <div class="inc-col-t">The following are the traveller&rsquo;s own responsibility</div>
  <ul class="inc-list">{el}</ul>
</div>"""


def cancellation():
    return f"""<div class="page canc">
  <img class="pg-logo" src="file://{LOGO}" alt="">
  <img class="logo-wm" src="file://{LOGO}" alt="">
  <div class="canc-h">Terms &amp; Conditions</div>
  <div class="canc-sub">Cancellation Policy</div>
  <div class="canc-rule"></div>
  <p class="canc-note">We understand that travel plans may sometimes change unexpectedly. To maintain transparency and ensure smooth coordination of all arrangements, the following policy applies.</p>
  <div class="canc-tiers">
    <div class="canc-tier" style="border-color:rgba(180,130,20,.40);background:rgba(198,154,58,.05);">
      <div class="canc-tier-hd">
        <span class="canc-icon" style="color:#C69A3A;">&#9888;</span>
        <span class="canc-window">Booking Advance &mdash; &#8377;30,000</span>
      </div>
      <div class="canc-refund" style="color:#A07020;">Non-Refundable</div>
      <div class="canc-desc">The &#8377;30,000 booking advance is non-refundable under any circumstances, regardless of the date of cancellation.</div>
    </div>
    <div class="canc-tier" style="border-color:rgba(20,140,80,.35);background:rgba(20,140,80,.04);">
      <div class="canc-tier-hd">
        <span class="canc-icon" style="color:#1E8050;">&#10003;</span>
        <span class="canc-window">60 or more days before departure</span>
      </div>
      <div class="canc-refund" style="color:#1E6040;">100% Refund of $530 USD</div>
      <div class="canc-desc">Full refund of the final $530 USD payment.</div>
    </div>
    <div class="canc-tier" style="border-color:rgba(198,154,58,.35);background:rgba(198,154,58,.05);">
      <div class="canc-tier-hd">
        <span class="canc-icon" style="color:#C69A3A;">&#9679;</span>
        <span class="canc-window">30 &ndash; 59 days before departure</span>
      </div>
      <div class="canc-refund" style="color:#A07020;">50% Refund of $530 USD</div>
      <div class="canc-desc">50% refund of the final $530 USD payment.</div>
    </div>
    <div class="canc-tier" style="border-color:rgba(180,50,30,.30);background:rgba(180,50,30,.04);">
      <div class="canc-tier-hd">
        <span class="canc-icon" style="color:#B43220;">&#10007;</span>
        <span class="canc-window">0 &ndash; 29 days before departure</span>
      </div>
      <div class="canc-refund" style="color:#8A2010;">No Refund</div>
      <div class="canc-desc">No refund applicable. Confirmed hotels, speed boats &amp; all operational arrangements have already been committed on your behalf.</div>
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
      <strong>Bali Visa on Arrival</strong>
      <p>Indian passport holders are eligible for Bali&rsquo;s Visa on Arrival (VOA) at Ngurah Rai International Airport. We assist with the full documentation process. Please ensure your passport has a minimum validity of 6 months beyond your travel date.</p>
    </li>
    <li>
      <strong>Weather &amp; Sea Conditions</strong>
      <p>October is the tail end of Bali&rsquo;s dry season &mdash; ideal conditions for most activities. Speed boat services to Nusa Penida are subject to sea conditions. Bidesh &amp; Beyond is not liable for weather-related changes or government restrictions. Travel insurance is strongly recommended.</p>
    </li>
    <li>
      <strong>Itinerary Flexibility</strong>
      <p>Day excursions may be rearranged or interchanged depending on operational requirements, weather conditions, or overall group circumstances. Political discussions, religious intolerance, or promotion of personal business during the trip is strictly prohibited.</p>
    </li>
    <li>
      <strong>Time Management</strong>
      <p>Indonesia operates with a highly punctual tourism culture. All transport follows strict schedules. Guests must be ready at the designated pickup point on time. The group proceeds on schedule &mdash; latecomers must arrange their own transport at own expense.</p>
    </li>
  </ul>
  <div class="ct">
    <div class="ct-l">Bookings &amp; Enquiries</div>
    <div class="ct-n">+91 7001347896 (Call / WhatsApp)</div>
    <div class="ct-s">Spaces are limited &nbsp;&middot;&nbsp; Bidesh and Beyond</div>
  </div>
</div>"""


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
    pages += [pricing(), inclusions(), exclusions(), notes()]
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
