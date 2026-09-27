#!/usr/bin/env python3
"""Phu Quoc Brochure — A4 (210 × 297mm).
Phu Quoc Group Tour — Bidesh & Beyond, November 2026.
Light tropical theme: teal (#0A6E8A) + gold (#C69A3A) on warm ivory info pages.
Same CSS architecture as generate_bali_a4.py (ka4.CSS base + EXTRA_CSS overrides).
"""
import asyncio, os
from pathlib import Path
from playwright.async_api import async_playwright
import generate_kenya_a4 as ka4   # provides ka4.CSS, ka4.W, ka4.H

BASE = "/Users/bickydutta/Brochure Generator"
OUT  = f"{BASE}/output/phuquoc/Phu Quoc - Bidesh and Beyond.pdf"
TMP  = "/private/tmp/phuquoc_a4.html"
IMGS = f"{BASE}/images/phuquoc/pages"
FNTS = f"{BASE}/fonts"
LOGO = f"{BASE}/images/kenya/logov3_nobg_600.png"

W, H = ka4.W, ka4.H   # "210mm", "297mm"

def I(name): return f"file://{IMGS}/{name}.jpg"

# ─── Itinerary ────────────────────────────────────────────────────────────────
# (num, date_lbl, loc, title, body, [(label, text)…], img_key, bg_pos, font)
DAYS = [
    ("00", "Nov 20, 2026", "India → Phu Quoc", "The Journey Begins",
     "Depart from India &mdash; Kolkata or any other city &mdash; and get ready for a tropical island escape to Phu Quoc. Complete your international flight formalities and begin the journey toward Vietnam&rsquo;s emerald island of beaches, canals, cable cars and unforgettable evenings by the sea.",
     [], "d00", "center 25%", "cormorant"),

    ("01", "Nov 21, 2026", "Arrival · Phu Quoc", "Welcome to Phu Quoc",
     "Upon arrival, meet your representative and transfer to your resort. Spend some time relaxing by the pool or beach before heading out to Phu Quoc Grand World, popularly known as the City That Never Sleeps. Enjoy a Venice-style gondola ride through the canals, explore the vibrant entertainment areas and experience one of Grand World&rsquo;s spectacular evening light and cultural shows.",
     [("Arrival",       "Meet your representative and transfer to your Phu Quoc resort."),
      ("Relaxation",    "Unwind by the pool or beach after the journey."),
      ("Grand World",   "Explore the City That Never Sleeps with canals, plazas and entertainment zones."),
      ("Gondola Ride",  "Enjoy a Venice-style canal experience followed by evening lights and cultural shows.")],
     "d01", "center 50%", "cormorant"),

    ("02", "Nov 22, 2026", "North Phu Quoc", "Safari, Thrills &amp; Aquarium",
     "After breakfast, head towards North Phu Quoc for an exciting day of entertainment. Begin at Vinpearl Safari, Vietnam&rsquo;s famous open safari park, where you can see animals such as giraffes, rhinos, lions and many more. Continue to VinWonders Phu Quoc, one of Vietnam&rsquo;s largest theme parks, with thrilling rides, water park attractions, entertainment zones and the spectacular turtle-shaped Sea Shell Aquarium.",
     [("Vinpearl Safari", "Vietnam&rsquo;s famous open safari park with giraffes, rhinos, lions and more."),
      ("VinWonders",      "One of Vietnam&rsquo;s largest theme parks with rides and entertainment zones."),
      ("Water Park",      "Enjoy exciting water attractions and family-friendly experiences."),
      ("Sea Shell Aquarium", "Visit the spectacular turtle-shaped aquarium before evening entertainment.")],
     "d02", "center 55%", "cormorant"),

    ("03", "Nov 23, 2026", "South Phu Quoc", "Islands, Cable Car &amp; Sunset Town",
     "After breakfast, depart for an exciting 4-Island Speedboat Tour around Southern Phu Quoc. Explore tropical islands such as Gam Ghi, May Rut and Mong Tay, with opportunities for swimming, snorkelling and optional water activities. Continue to Hon Thom Island, enjoy lunch, visit Aquatopia Water Park and experience the spectacular Hon Thom Cable Car with panoramic views over the turquoise sea. Later, explore Sunset Town and the iconic Kiss Bridge.",
     [("4-Island Tour", "Speedboat through Southern Phu Quoc&rsquo;s turquoise island chain."),
      ("Snorkelling",   "Swim, snorkel and enjoy optional water activities around tropical islands."),
      ("Aquatopia",     "Lunch at Hon Thom followed by time at the exciting water park."),
      ("Cable Car",     "Hon Thom Cable Car, Sunset Town and the iconic Kiss Bridge.")],
     "d03", "center 35%", "cormorant"),

    ("04", "Nov 24, 2026", "Phu Quoc", "Leisure &amp; Island Relaxation",
     "Enjoy a completely relaxed day at your own pace. Sleep in, unwind by the resort pool, spend time on the beach or simply enjoy the tropical surroundings. You may also choose to indulge in a spa or massage experience, explore nearby cafes and beach clubs, or enjoy a beautiful Phu Quoc sunset.",
     [("Slow Morning", "Sleep in and enjoy the resort at your own pace."),
      ("Beach Time",   "Relax by the pool, walk along the shore or enjoy the tropical surroundings."),
      ("Optional Spa", "Choose a massage, cafe visit or beach club experience at your own cost."),
      ("Sunset",       "End the day with a beautiful Phu Quoc island sunset.")],
     "d04", "center 45%", "cormorant"),

    ("05", "Nov 25, 2026", "Departure", "Until We Meet Again",
     "Enjoy your final breakfast at the resort. Spend some free time relaxing, taking photographs or completing any last-minute souvenir shopping. Later, check out and transfer to Phu Quoc International Airport for your onward journey back to India. Tour ends with beautiful memories of Vietnam.",
     [], "d05", "center 55%", "cormorant"),
]

# ─── Phu Quoc-specific CSS on top of Kenya A4 base ────────────────────────────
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
 * PALETTE — "Tropical Teal" (Phu Quoc premium print)
 *   #0A6E8A  Ocean Teal     — primary accent (sea, sky)
 *   #C69A3A  Island Gold    — secondary accent (sunsets, warm lights)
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
    rgba(3,18,28,0.48)  0%,
    rgba(3,18,28,0.30) 22%,
    rgba(3,18,28,0.10) 38%,
    rgba(3,18,28,0.00) 52%) !important;
}}

/* ── day number — island gold; zero-blur shadow (CLAUDE.md rule) ── */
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

/* ── cover title: tuned for "PHU QUOC" ── */
.cv-title {{ font-size:49pt !important; }}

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
    rgba(3,18,28,0.48)  0%,
    rgba(3,18,28,0.38) 18%,
    rgba(3,18,28,0.28) 34%,
    rgba(3,18,28,0.16) 48%,
    rgba(3,18,28,0.05) 60%,
    rgba(3,18,28,0.00) 68%,
    rgba(3,18,28,0.00) 100%) !important;
}}

/* ── cover: high-contrast subtitle, gold rule & dates ── */
.cv-sub  {{
  color:#FFF7E8 !important;
  text-shadow:
    1px 1px 0 rgba(3,18,28,0.72),
   -1px -1px 0 rgba(3,18,28,0.46) !important;
}}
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

/* ── Hotel Stay pages (kept available, not used in this Phu Quoc version) ── */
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
    '<span class="v2-ft-dest">Phu Quoc &nbsp;&middot;&nbsp; November 2026</span>'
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
    <h1 class="cv-title">PHU QUOC</h1>
    <div class="cv-sub">Vietnam&rsquo;s Emerald Island Escape</div>
    <div class="cv-rule"></div>
    <div class="cv-dest">Grand World &nbsp;&middot;&nbsp; Vinpearl Safari &nbsp;&middot;&nbsp; VinWonders &nbsp;&middot;&nbsp; Hon Thom &nbsp;&middot;&nbsp; Sunset Town</div>
    <div class="cv-rule"></div>
    <div class="cv-dates">Nov 20 &ndash; 25, 2026 &nbsp;&middot;&nbsp; 6 Days</div>
    <div class="cv-host">A curated group journey with Bidesh and Beyond</div>
  </div>
</div>"""


def intro():
    return f"""<div class="page intro">
  <img class="pg-logo" src="file://{LOGO}" alt="">
  <div class="in-img" style="background:url('{I('intro')}') center 40% / cover no-repeat">
    <div class="in-img-ov"></div>
    <div class="in-img-lbl">Phu Quoc &nbsp;&middot;&nbsp; November 2026</div>
  </div>
  <div class="in-body">
    <div>
      <div class="in-orn">
        <div class="in-orn-l"></div><div class="in-orn-d"></div><div class="in-orn-r"></div>
      </div>
      <div class="in-lbl">A Journey Through Vietnam&rsquo;s Island Paradise</div>
      <p class="in-q">&ldquo;From Venice-style canals glowing at night to turquoise island waters crossed by one of the world&rsquo;s most scenic cable cars &mdash; Phu Quoc turns every day into a bright tropical memory.&rdquo;</p>
      <p class="in-p">Join Bidesh and Beyond on an exclusive 6-day Phu Quoc escape through Grand World, Vinpearl Safari, VinWonders, the Southern Islands, Hon Thom Cable Car, Sunset Town and relaxed beachside moments on Vietnam&rsquo;s most loved island getaway.</p>
    </div>
    <div class="in-stats">
      <div class="in-stat"><div class="in-stat-n">6</div><div class="in-stat-l">Days of<br>Adventure</div></div>
      <div class="in-stat"><div class="in-stat-n">1</div><div class="in-stat-l">Emerald<br>Island</div></div>
      <div class="in-stat"><div class="in-stat-n" style="font-size:13pt;line-height:1.3">4-Island<br>Tour</div><div class="in-stat-l" style="margin-top:2mm">Speedboat<br>Experience</div></div>
      <div class="in-stat"><div class="in-stat-n" style="font-size:13pt;line-height:1.3">Expert<br>Guide</div><div class="in-stat-l" style="margin-top:2mm">Throughout<br>Phu Quoc</div></div>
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
    <div class="d-brd">Bidesh &amp; Beyond &nbsp;&middot;&nbsp; Phu Quoc 2026</div>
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
        <div class="pr-sec-txt">&#8377;20,000 per person &nbsp;&middot;&nbsp; Payable at booking</div>
        <div class="pr-sec-note pr-sec-note-warn">
          &#9888;&nbsp; This advance is <strong>non-refundable</strong>.
        </div>
      </div>

      <div class="pr-sec">
        <div class="pr-sec-lbl">Step 2 &mdash; Final Payment &nbsp;<span style="font-size:11pt;letter-spacing:.06em;font-weight:400;color:rgba(5,40,55,0.55)">Due 45 days before departure</span></div>
        <div class="pr-sec-txt">
          <span style="display:block;margin-bottom:1.5mm;">&#10551;&nbsp; $570 USD per person &mdash; via authorised forex partner</span>
          <span style="display:block;">&#10551;&nbsp; 5% GST + 2% TCS on full package value &mdash; payable in INR</span>
        </div>
      </div>

      <div class="pr-sec">
        <div class="pr-sec-lbl">Approximate Breakdown &nbsp;<span style="font-size:11pt;letter-spacing:.06em;font-weight:400;color:rgba(5,40,55,0.55)">at &#8377;96 / USD &nbsp;&middot;&nbsp; indicative only</span></div>
        <div class="pr-sec-txt" style="font-size:16pt;line-height:1.70;">
          <span style="display:flex;justify-content:space-between;max-width:165mm;">
            <span>Land Package &nbsp;<span style="font-size:12pt;color:rgba(5,40,55,0.58)">(&#8377;20,000 + $570 USD)</span></span>
            <span>&#8377;74,720</span>
          </span>
          <span style="display:flex;justify-content:space-between;max-width:165mm;">
            <span>5% GST</span><span>&#8377;3,736</span>
          </span>
          <span style="display:flex;justify-content:space-between;max-width:165mm;">
            <span>2% TCS</span><span>&#8377;1,494</span>
          </span>
          <span style="display:flex;justify-content:space-between;max-width:165mm;font-size:18pt;font-weight:700;margin-top:1.5mm;padding-top:2mm;border-top:.5px solid rgba(10,110,138,.22);">
            <span>Grand Total</span>
            <span style="color:#052837;">&#8377;79,950</span>
          </span>
        </div>
        <div class="pr-sec-note">TCS is refundable / adjustable against tax liability via ITR filing.</div>
      </div>

      <div class="pr-sec">
        <div class="pr-sec-lbl">Tips &amp; Gratuities &nbsp;<span style="font-size:11pt;letter-spacing:.06em;font-weight:400;color:rgba(5,40,55,0.55)">Not included &mdash; payable on ground</span></div>
        <div class="pr-sec-txt">
          &#10551;&nbsp; $25 USD per person &mdash; for guides, drivers &amp; hotel staff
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
        "Comfortable resort accommodation in Phu Quoc as per the group package.",
        "Vietnam visa assistance &mdash; fully coordinated by Bidesh &amp; Beyond on your behalf.",
        "All airport transfers and sightseeing transfers as per the itinerary.",
        "Dedicated trip manager throughout the entire tour.",
        "Entry tickets to all attractions mentioned in the itinerary.",
        "Daily breakfast, lunch &amp; dinner as specified in the itinerary.",
        "Phu Quoc Grand World visit with Venice-style gondola ride.",
        "Evening light and cultural show experience at Grand World.",
        "Vinpearl Safari visit in North Phu Quoc.",
        "VinWonders Phu Quoc visit including entertainment zones and Sea Shell Aquarium.",
        "4-Island Speedboat Tour around Southern Phu Quoc.",
        "Hon Thom Island, Aquatopia Water Park and Hon Thom Cable Car experience.",
        "Sunset Town visit with the iconic Kiss Bridge.",
        "Leisure day in Phu Quoc for beach, resort and personal relaxation time.",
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
        "Roundtrip international airfares (India &harr; Phu Quoc) &mdash; to be booked by the traveller.",
        "Travel &amp; medical insurance &mdash; strongly recommended; please arrange before departure.",
        "Tips &amp; gratuities &mdash; approx. $25 USD per person for guides, drivers &amp; hotel staff.",
        "Packaged drinking water, alcoholic beverages &amp; soft drinks.",
        "Optional activities &mdash; water sports, snorkelling add-ons, spa, massage, beach clubs and personal experiences.",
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
  <p style="font-family:'EB Garamond',serif;font-size:13.5pt;color:rgba(5,40,55,0.78);line-height:1.45;margin:0 0 5mm;">The following policy applies from the date of written cancellation received by Bidesh &amp; Beyond. The &#8377;20,000 booking advance is non-refundable under all circumstances.</p>

  <table style="width:100%;border-collapse:collapse;margin-bottom:5.5mm;">
    <thead>
      <tr>
        <th style="{TH}border-radius:3px 0 0 0;width:38%;">Cancellation Window</th>
        <th style="{TH}text-align:center;width:29%;white-space:nowrap;">&#8377;20,000 Advance</th>
        <th style="{TH}text-align:center;white-space:nowrap;border-radius:0 3px 0 0;">$570 USD Final Payment</th>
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
        <td style="{TD}text-align:center;color:#1A6B1A;font-weight:700;">50% Refundable<span style="{SUB}">~$285 refundable (processing &amp; conversion charges applicable)</span></td>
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
      <strong>Vietnam Visa</strong>
      <p>Indian passport holders require appropriate Vietnam entry documentation. Bidesh &amp; Beyond provides visa assistance &mdash; submit a scanned copy of your passport (front &amp; last page) at least 30 days before departure to ensure seamless processing.</p>
    </li>
    <li>
      <strong>Weather &amp; Sea Conditions</strong>
      <p>November in Phu Quoc is generally pleasant, though tropical showers and sea-condition changes can occur. Speedboat tours and cable car operations depend on weather, safety and local authority permissions.</p>
    </li>
    <li>
      <strong>Optional Activities</strong>
      <p>Activities such as additional water sports, snorkelling upgrades, spa treatments, massages, beach clubs and cafe visits are optional and at the traveller&rsquo;s own expense unless specifically mentioned under inclusions.</p>
    </li>
    <li>
      <strong>Time Management</strong>
      <p>Phu Quoc sightseeing operates on a punctual tourism schedule. All guests must be at the designated pickup point at the assigned reporting time. Delayed guests may need to arrange independent transport at their own cost.</p>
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
    pages += [pricing(), inclusions(), exclusions(), cancellation(), notes()]
    return (
        '<!DOCTYPE html><html lang="en"><head>'
        '<meta charset="utf-8">'
        '<title>Phu Quoc 2026 — Bidesh &amp; Beyond</title>'
        f'<style>{base_css}</style>'
        f'<style>{EXTRA_CSS}</style>'
        f'</head><body style="background:transparent">{FOOTER}'
        + "".join(pages)
        + '</body></html>'
    )


async def main():
    html = build()
    Path(TMP).write_text(html, encoding="utf-8")
    print("Rendering Phu Quoc A4 PDF...")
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
