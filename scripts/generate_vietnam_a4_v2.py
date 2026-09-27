#!/usr/bin/env python3
"""Vietnam Brochure — A4 v2 (210 × 297mm).
Hero page variant: NO dark gradient overlay — vibrant Golden Bridge image shows fully.
Cover text uses dark ink palette (deep amber + dark forest + dark rose) instead of
light colours, designed to read against the bright colourful background.
All other pages (day pages, info pages) are identical to v1.
"""
import asyncio, os
from pathlib import Path
from playwright.async_api import async_playwright
import generate_kenya_a4 as ka4   # provides ka4.CSS, ka4.W, ka4.H

BASE = "/Users/bickydutta/Brochure Generator"
OUT  = f"{BASE}/output/vietnam/Vietnam_A4_v2.pdf"
TMP  = "/private/tmp/vietnam_a4_v2.html"
IMGS = f"{BASE}/images/vietnam/pages"
FNTS = f"{BASE}/fonts"
LOGO = f"{BASE}/images/kenya/logov3_nobg_600.png"

W, H = ka4.W, ka4.H   # "210mm", "297mm"

def I(name): return f"file://{IMGS}/{name}.jpg"

# ─── Itinerary ────────────────────────────────────────────────────────────────
# (num, date_lbl, loc, title, body, [(label, text)…], img_key, bg_pos, font)
DAYS = [
    ("00", "Oct 16, 2026", "Kolkata → Da Nang", "The Journey Begins",
     "Fly from Kolkata to Da Nang as the Durga Puja Special Vietnam Expedition officially commences. Meet your fellow travellers at Netaji Subhas Chandra Bose International Airport, complete check-in formalities, and prepare to embark on eight unforgettable days across the enchanting land of Vietnam.",
     [], "d00", "center center", "cormorant"),

    ("01", "Oct 17, 2026", "Arrival · Da Nang", "Welcome to Vietnam",
     "Welcome to Vietnam! On arrival at Da Nang International Airport, our local guides whisk you to an Indian lunch, then to your sea-view hotel. The evening unfolds at the towering Lady Buddha and Linh Ung Pagoda before boarding a Han River cruise to witness the iconic Dragon Bridge breathe fire and water into the night sky.",
     [("Lady Buddha",  "Linh Ung Pagoda &mdash; home to the tallest Buddha statue in Vietnam, overlooking the East Sea."),
      ("Dragon Bridge", "Han River cruise with a spectacular fire &amp; water show from the city&rsquo;s iconic symbol."),
      ("Dinner",        "Lavish Indian buffet dinner specially arranged for the group."),
      ("Overnight",     "Premium sea-view hotel in Da Nang.")],
     "d01", "center 40%", "cormorant"),

    ("02", "Oct 18, 2026", "Hoi An · My Khe Beach", "Lanterns, Marble &amp; the Sea",
     "A morning on the pristine white sands of My Khe Beach gives way to the mystical Marble Mountains &mdash; ancient Buddhist caves and temples perched above Da Nang&rsquo;s coastline. As evening paints the sky amber, explore UNESCO-listed Hoi An Ancient Town and release a glowing lantern on the enchanting Hoai River.",
     [("My Khe Beach",          "Morning on one of Asia&rsquo;s most beautiful coastlines &mdash; white sand, turquoise water."),
      ("Marble Mountains",      "Limestone hills with ancient temples, caves &amp; panoramic coastal views."),
      ("Cam Thanh Village",     "Bamboo basket boat ride through lush coconut palm forests."),
      ("Hoi An &amp; Lanterns", "UNESCO Ancient Town at dusk; lantern boat on the Hoai River &mdash; release a wish.")],
     "d02", "center 35%", "cormorant"),

    ("03", "Oct 19, 2026", "Ba Na Hills", "Above the Clouds",
     "Board one of the world&rsquo;s longest non-stop cable cars and ascend into the mist-covered mountains above Da Nang. At the summit, the fairytale Mercure Danang French Village awaits &mdash; cobblestone streets, cool mountain air, and breathtaking views. Overnight at altitude for the rare magic of Ba Na Hills after the crowds are gone.",
     [("Cable Car",    "World&rsquo;s longest non-stop cable car &mdash; panoramic views of forests and waterfalls below."),
      ("French Village", "Charming cobblestone streets, European architecture &amp; beautiful mountain gardens."),
      ("Fantasy Park", "Vietnam&rsquo;s largest indoor amusement centre &mdash; thrills for the whole group."),
      ("Overnight",    "Stay at Mercure Danang French Village Ba Na Hills &mdash; experience the mountain at night.")],
     "d03", "center 40%", "cormorant"),

    ("04", "Oct 20, 2026", "Golden Bridge · Hanoi", "Two Cities, One Perfect Day",
     "Rise before dawn for the ethereal Golden Bridge &mdash; suspended between two colossal stone hands high above the clouds, bathed in the first light of morning. After breakfast, descend via cable car and fly to Hanoi for an Old Quarter Cyclo Tour and the spectacular Grand Voyage show at Mega Grand World.",
     [("Golden Bridge",       "Sunrise on Vietnam&rsquo;s most photographed landmark &mdash; no crowds, cinematic light."),
      ("Flight to Hanoi",     "Fly to Vietnam&rsquo;s vibrant capital where ancient traditions meet modern energy."),
      ("Cyclo Tour",          "Explore the historic Old Quarter on traditional three-wheeled cyclos."),
      ("Grand World &amp; Show", "Gondola canals + spectacular Grand Voyage live show at Mega Grand World (8:30 PM).")],
     "d04", "center 35%", "cormorant"),

    ("05", "Oct 21, 2026", "Ninh Binh", "Halong Bay on Land",
     "From the solemn grandeur of the Ho Chi Minh Mausoleum to the vibrant riot of colour at the Incense Village, the morning traces Hanoi&rsquo;s soul. The afternoon reveals Ninh Binh &mdash; where dramatic limestone peaks rise from emerald rice paddies and a peaceful sampan journey through the UNESCO Trang An Landscape leaves you speechless.",
     [("Ho Chi Minh Mausoleum", "Vietnam&rsquo;s most revered national landmark, surrounded by manicured gardens."),
      ("Incense Village",       "Vietnam&rsquo;s most colourful hidden gem &mdash; a riot of handcrafted incense in full bloom."),
      ("Mua Cave Viewpoint",    "Climb 500 steps for one of the most panoramic views in all of Vietnam."),
      ("Trang An Boat",         "UNESCO World Heritage sampan journey through limestone caves and sacred temples.")],
     "d05", "center 40%", "cormorant"),

    ("06", "Oct 22, 2026", "Halong Bay", "Sailing Through a Wonder",
     "Board a 5-star luxury overnight cruise and sail into UNESCO-listed Halong Bay &mdash; one of the New Seven Natural Wonders of the World. Limestone karsts rise dramatically from the emerald sea in every direction. Kayak through hidden lagoons, watch the sunset paint the sky gold, and try traditional night squid fishing under the stars.",
     [("5&#9733; Halong Cruise", "Board your luxury floating home amidst 2,000 limestone islands in UNESCO Halong Bay."),
      ("Kayaking",               "Paddle through peaceful hidden lagoons and sea caves surrounded by towering karsts."),
      ("Sunset Deck",            "Watch the bay transform gold and pink &mdash; photography paradise on the open deck."),
      ("Night Squid Fishing",    "A cherished Vietnamese tradition &mdash; fish for squid under a star-filled sky.")],
     "d06", "center 45%", "cormorant"),

    ("07", "Oct 23, 2026", "Halong Bay · Hanoi", "Sunrise Serenity &amp; Farewell Gala",
     "Greet the morning with Tai Chi on the sun deck as limestone islands emerge from the mist like silhouettes. After a farewell brunch, return to Hanoi for an evening at the iconic Hoan Kiem Lake, a visit to the legendary Train Street, and a Grand Farewell Gala Dinner celebrating an extraordinary Vietnamese adventure.",
     [("Tai Chi on the Bay",  "Morning meditation as Halong Bay wakes from the mist &mdash; a truly serene experience."),
      ("Hoan Kiem Lake",      "Hanoi&rsquo;s soul &mdash; lanterns, caf&eacute;s, colonial charm &amp; vibrant pedestrian streets."),
      ("Train Street",        "Watch trains pass inches from caf&eacute;s in Hanoi&rsquo;s most legendary urban spectacle."),
      ("Farewell Gala Dinner","Celebrate unforgettable friendships at a grand farewell dinner in Hanoi.")],
     "d07", "center 40%", "cormorant"),

    ("08", "Oct 24, 2026", "Departure", "Until We Meet Again",
     "After a final breakfast in Vietnam, take a quiet moment to reflect on eight extraordinary days across golden bridges, ancient lantern-lit streets, emerald limestone bays, and vibrant capitals. Transfer to Noi Bai International Airport carrying countless photographs, warm friendships, and memories that will last a lifetime.",
     [], "d08", "center center", "cormorant"),
]

# ─── Vietnam-specific CSS additions on top of Kenya A4 base ───────────────────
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
 * PALETTE — "Royal Jade" (Vietnam premium print)
 *   #1A6B4A  Royal Green    — background (deep forest/emerald, regal depth)
 *   #08281A  Deep Forest    — card overlay (depth on top of royal green)
 *   #F4D35E  Saffron Gold   — primary accent (Hoi An lanterns, Golden Bridge)
 *   #F06C9B  Lotus Rose     — secondary accent (Vietnam's national flower)
 *   #FFFFFF  Pure White     — body text
 */

/* ── Vietnam: Cormorant italic for day titles ── */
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

/* ── day number — saffron gold ── */
.d-num {{
  color:rgba(244,211,94,0.97) !important;
  text-shadow:
    2px 2px 0 rgba(0,0,0,0.60),
   -1px -1px 0 rgba(0,0,0,0.32);
}}

/* ── date label — lotus rose fill, dark stroke, no shadow ── */
.d-lbl {{
  font-family:'Cinzel',serif !important;
  color:#F06C9B !important;
  -webkit-text-stroke:0.3px rgba(18,6,3,0.55) !important;
  text-shadow:none !important;
}}

/* ── title — pure white ── */
.d-title {{
  color:#FFFFFF !important;
  text-shadow:
    1px 1px 0 rgba(0,0,0,0.55),
   -1px -1px 0 rgba(0,0,0,0.25);
}}

/* ── saffron rule ── */
.d-gold-rule {{ background:rgba(244,211,94,0.42) !important; }}

/* ── card: deep forest overlay on royal green bg ── */
.d-card {{
  background:rgba(8,40,26,0.82) !important;
  border:.5px solid rgba(244,211,94,0.28) !important;
}}

/* ── bullet dot: lotus rose ── */
.d-dot {{ color:rgba(240,108,155,0.88) !important; }}

/* ── body paragraph: pure white ── */
.d-body, .d-body-only {{ color:rgba(255,255,255,0.93) !important; }}

/* ── activity descriptions: explicitly white (base is warm cream at 82%) ── */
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

/*
 * V2 COVER: NO gradient — vibrant Golden Bridge hero image shows fully.
 * Dark ink palette for text readability against bright colourful background:
 *   #0E3D24  Deep Forest   — brand, destinations (high contrast on warm image)
 *   #5A3A00  Dark Amber    — VIETNAM title, dates (dark gold that still reads "golden")
 *   #7A1040  Dark Rose     — pre-title, subtitle, host (deep rose, still feels pink)
 */

/* ── v2: completely transparent cover gradient — image shows fully ── */
.cv-grad {{ background:transparent !important; }}

/* ── v2: dark amber frame borders (visible on bright hero image) ── */
.cv-f1 {{ border-color:rgba(80,50,0,0.48) !important; }}
.cv-f2 {{ border-color:rgba(80,50,0,0.22) !important; }}
.cv-f1::before,.cv-f1::after {{ border-color:rgba(80,50,0,0.72) !important; }}

/* ── v2 cover text: dark forest for brand / destinations ── */
.cv-brand {{ color:#0E3D24 !important; font-size:14pt !important; letter-spacing:.40em !important; }}
.cv-pre   {{ color:#7A1040 !important; font-size:12pt !important; letter-spacing:.28em !important; }}

/* ── VIETNAM: deep amber ink ── */
.cv-title {{
  color:#5A3A00 !important;
  text-shadow:none !important;
}}

/* ── subtitle: dark rose ── */
.cv-sub {{ color:#7A1040 !important; }}

/* ── rule: dark amber gradient ── */
.cv-rule {{ background:linear-gradient(to right,transparent,rgba(80,50,0,0.60),transparent) !important; }}

/* ── destinations: dark forest, no shadow (ka4 base has a blur shadow — strip it) ── */
.cv-dest {{
  color:#0E3D24 !important;
  font-size:10pt !important;
  letter-spacing:.12em !important;
  text-shadow:none !important;
}}

/* ── dates: Cinzel, dark amber ── */
.cv-dates {{
  font-family:'Cinzel',serif !important;
  font-size:12pt !important;
  letter-spacing:.18em !important;
  color:#5A3A00 !important;
  text-transform:uppercase !important;
}}

/* ── host: Cormorant italic, dark rose ── */
.cv-host {{
  font-family:'Cormorant',serif !important;
  font-size:16pt !important;
  font-weight:400 !important;
  font-style:italic !important;
  letter-spacing:.03em !important;
  color:#7A1040 !important;
}}

/* ── intro page: deep jade background + lotus rose accents ── */
.intro {{ background:#1A6B4A !important; }}
.in-img-ov {{
  background:linear-gradient(to bottom,
    rgba(26,107,74,0)    0%,
    rgba(26,107,74,0.08) 45%,
    rgba(26,107,74,0.45) 72%,
    rgba(26,107,74,0.82) 88%,
    rgba(26,107,74,0.94) 100%) !important;
}}
.in-img-lbl {{
  color:rgba(255,255,255,0.92) !important;
  font-size:8.5pt !important;
  text-shadow:1px 1px 0 rgba(0,0,0,0.55),-1px -1px 0 rgba(0,0,0,0.28) !important;
}}
.in-orn-l  {{ background:linear-gradient(to right,transparent,#F06C9B) !important; }}
.in-orn-r  {{ background:linear-gradient(to left,transparent,#F06C9B) !important; }}
.in-orn-d  {{ background:#F06C9B !important; }}
.in-lbl    {{ color:#F06C9B !important; }}
.in-stat-n {{ color:rgba(244,211,94,0.97) !important; }}

/* ── fixed footer — very deep jade with lotus rose border ── */
.v2-footer {{
  position:fixed; bottom:0; left:0; right:0; height:9mm; z-index:200;
  display:flex; align-items:center; justify-content:space-between;
  padding:0 12mm;
  background:rgba(4,28,22,0.97);
  border-top:.5px solid rgba(240,108,155,0.50);
}}
.v2-ft-brand {{
  font-family:'Cinzel',serif; font-size:6.5pt; letter-spacing:.32em;
  color:rgba(244,211,94,0.90); text-transform:uppercase;
}}
.v2-ft-phones {{
  font-family:'Manrope',sans-serif; font-size:8pt; font-weight:600;
  letter-spacing:.04em; color:rgba(237,233,223,0.92);
  display:flex; align-items:center; gap:3mm;
}}
.v2-ft-sep {{ color:rgba(240,108,155,0.45); }}
.v2-ft-wa  {{ color:rgba(244,211,94,0.72); font-size:7pt; font-weight:400; }}

/* ── info pages: deep jade background ── */
.pricing {{ background:#1A6B4A !important; padding:14mm 16mm !important;
            justify-content:center !important; align-items:stretch !important; }}
.inc  {{ background:#1A6B4A !important; padding-bottom:14mm !important; }}
.canc {{ background:#1A6B4A !important; }}
.notes {{ background:#1A6B4A !important; padding:8mm 13mm !important; }}

/* ── pricing layout ── */
.pr-cnt {{ display:flex; flex-direction:column; width:100%; }}
.pr-pg-title {{
  font-family:'Cinzel Decorative',serif; font-size:23pt; font-weight:700;
  color:#EDE9DF; margin-bottom:3mm;
}}
.pr-pg-rule {{
  width:100%; height:.5px;
  background:linear-gradient(to right,rgba(244,211,94,.72),transparent);
  margin-bottom:6mm;
}}
.pr-sections {{ display:flex; flex-direction:column; width:100%; }}
.pr-sec {{
  padding:5mm 0;
  border-bottom:.5px solid rgba(244,211,94,.18);
}}
.pr-sec:last-child {{ border-bottom:none; padding-bottom:0; }}
.pr-sec-lbl {{
  font-family:'Cinzel',serif; font-size:11pt; font-weight:700;
  letter-spacing:.14em; color:#F4D35E; text-transform:uppercase;
  margin-bottom:2.5mm;
}}
.pr-sec-txt {{
  font-family:'EB Garamond',serif; font-size:18pt;
  color:rgba(237,233,223,.88); line-height:1.55;
}}

/* ── inclusions / exclusions: tighter to fit 13 items without cropping ── */
.inc-list {{ gap:3.5mm !important; }}
.inc-list li {{ font-size:15pt !important; color:rgba(255,255,255,0.92) !important; }}

/* ── info page headings: saffron replaces base #D4AF37 gold on jade ── */
.inc-h, .canc-h, .notes-h {{ color:#F4D35E !important; }}

/* ── exclusion dash: visible on royal green ── */
.ix {{ color:rgba(244,211,94,0.90) !important; }}
.inc-col-t {{
  color:#F4D35E !important;
  border-bottom-color:rgba(244,211,94,.28) !important;
}}

/* ── pricing body text (was cream at 88%) ── */
.pr-sec-txt {{ color:rgba(255,255,255,0.90) !important; }}

/* ── cancellation note: was 55% opacity cream — near-invisible on jade ── */
.canc-note {{ margin-bottom:7mm !important; font-size:16pt !important;
              color:rgba(255,255,255,0.86) !important; }}

/* ── notes: body text (was 70%), strong headings, border tints ── */
.notes .notes-h {{ margin-bottom:4mm !important; }}
.nl {{ gap:1.5mm !important; }}
.nl li {{
  padding:2.5mm 7mm !important;
  border-left-color:rgba(244,211,94,.35) !important;
  background:rgba(255,255,255,.04) !important;
}}
.nl li strong {{ color:#FFFFFF !important; }}
.nl li p {{ color:rgba(255,255,255,0.86) !important; }}

/* ── contact box ── */
.ct {{ margin-top:3mm !important; border-color:rgba(244,211,94,.35) !important; }}
.ct-l {{ color:#F4D35E !important; }}
.ct-s {{ color:rgba(255,255,255,0.55) !important; }}
/* ── canc tier overrides for royal green background ── */
.canc-tier {{ background:rgba(255,255,255,.05) !important; }}
.canc-window {{ color:#FFFFFF !important; }}
.canc-refund {{ color:rgba(255,255,255,.95) !important; }}
.canc-desc {{ color:rgba(255,255,255,0.80) !important; }}
"""

FOOTER = (
    '<div class="v2-footer">'
    '<span class="v2-ft-brand">Bidesh &amp; Beyond</span>'
    '<span class="v2-ft-phones">'
    '+91 70037 99172'
    '<span class="v2-ft-sep">&nbsp;&middot;&nbsp;</span>'
    '+84 38 215 4314&nbsp;<span class="v2-ft-wa">(WhatsApp)</span>'
    '</span>'
    '</div>'
)

# ─── Page builders ────────────────────────────────────────────────────────────

def cover():
    return f"""<div class="page">
  <div class="cv-bg" style="background:url('{I('cover')}') center 45% / cover no-repeat"></div>
  <div class="cv-grad"></div>
  <div class="cv-f1"></div><div class="cv-f2"></div>
  <img class="cv-logo-tr" src="file://{LOGO}" alt="">
  <div class="cv-cnt">
    <div class="cv-brand">Bidesh &amp; Beyond</div>
    <div class="cv-pre">Durga Puja Special 2026</div>
    <h1 class="cv-title">VIETNAM</h1>
    <div class="cv-sub">Golden Bridges &amp; Emerald Waters</div>
    <div class="cv-rule"></div>
    <div class="cv-dest">Danang &nbsp;&middot;&nbsp; Ba Na Hills &nbsp;&middot;&nbsp; Hoi An &nbsp;&middot;&nbsp; Hanoi &nbsp;&middot;&nbsp; Halong Bay &nbsp;&middot;&nbsp; Ninh&nbsp;Binh</div>
    <div class="cv-rule"></div>
    <div class="cv-dates">Oct 16 &ndash; Oct 24, 2026 &nbsp;&middot;&nbsp; 9 Days</div>
    <div class="cv-host">A curated group journey with Bidhan Bar Vlogs</div>
  </div>
</div>"""


def intro():
    return f"""<div class="page intro">
  <img class="pg-logo" src="file://{LOGO}" alt="">
  <div class="in-img" style="background:url('{I('intro')}') center 40% / cover no-repeat">
    <div class="in-img-ov"></div>
    <div class="in-img-lbl">Vietnam &nbsp;&middot;&nbsp; October 2026</div>
  </div>
  <div class="in-body">
    <div>
      <div class="in-orn">
        <div class="in-orn-l"></div><div class="in-orn-d"></div><div class="in-orn-r"></div>
      </div>
      <div class="in-lbl">A Journey Through Southeast Asia</div>
      <p class="in-q">&ldquo;From golden bridges floating above the clouds to emerald bays filled with limestone wonders &mdash; Vietnam is where every moment becomes an unforgettable memory.&rdquo;</p>
      <p class="in-p">Join Bidhan Bar Vlogs on an exclusive 9-day Durga Puja Special through Vietnam&rsquo;s most spectacular destinations &mdash; from the fairytale Ba Na Hills above the clouds and the lantern-lit streets of Hoi An to a luxury Halong Bay cruise and the UNESCO valleys of Ninh Binh.</p>
    </div>
    <div class="in-stats">
      <div class="in-stat"><div class="in-stat-n">9</div><div class="in-stat-l">Days of<br>Adventure</div></div>
      <div class="in-stat"><div class="in-stat-n">6</div><div class="in-stat-l">Iconic<br>Destinations</div></div>
      <div class="in-stat"><div class="in-stat-n">1</div><div class="in-stat-l">5-Star<br>Halong Cruise</div></div>
      <div class="in-stat"><div class="in-stat-n" style="font-size:13pt;line-height:1.3">Expert<br>Guide</div><div class="in-stat-l" style="margin-top:2mm">Throughout<br>Vietnam</div></div>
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
    return f"""<div class="page day" style="background:#1A6B4A">
  <div class="d-bg" style="background-color:#1A6B4A;background-image:url('{I(img_key)}');background-position:{bg_pos};background-size:cover;background-repeat:no-repeat"></div>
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
    <div class="d-brd">Bidesh &amp; Beyond &nbsp;&middot;&nbsp; Vietnam 2026</div>
  </div>
</div>"""


def pricing():
    return f"""<div class="page pricing">
  <img class="pg-logo" src="file://{LOGO}" alt="">
  <img class="logo-wm" src="file://{LOGO}" alt="">
  <div class="pr-wm" style="background:url('{I('d06')}') center / cover no-repeat; opacity:.05"></div>
  <div class="pr-cnt">
    <div class="pr-pg-title">Booking &amp; Pricing</div>
    <div class="pr-pg-rule"></div>
    <div class="pr-sections">
      <div class="pr-sec">
        <div class="pr-sec-lbl">Total Investment</div>
        <div class="pr-sec-txt">&#8377;65,000 + $530 USD &nbsp;&middot;&nbsp; Per Person</div>
      </div>
      <div class="pr-sec">
        <div class="pr-sec-lbl">Payment Structure</div>
        <div class="pr-sec-txt">Booking amount &#8377;65,000 (includes &#8377;25,000 non-refundable seat reservation) &nbsp;&#8250;&nbsp; Final $530 USD due 30 days before departure</div>
      </div>
      <div class="pr-sec">
        <div class="pr-sec-lbl">Tax</div>
        <div class="pr-sec-txt">5% GST and 2% TCS applicable on the INR amount. GST is also applicable on the USD component. TCS is refundable/adjustable through your ITR filing.</div>
      </div>
      <div class="pr-sec">
        <div class="pr-sec-lbl">Tips &amp; Gratuities</div>
        <div class="pr-sec-txt">USD 40 per person &nbsp;&middot;&nbsp; USD 5 per day &nbsp;&middot;&nbsp; Paid on tour directly to local guides, drivers &amp; cruise staff</div>
      </div>
      <div class="pr-sec">
        <div class="pr-sec-lbl">To Reserve Your Place</div>
        <div class="pr-sec-txt">Send a scanned copy of your passport (front &amp; back) along with the booking amount of &#8377;25,000 to confirm your seat.</div>
      </div>
      <div class="pr-sec">
        <div class="pr-sec-lbl">Bookings &amp; Enquiries</div>
        <div class="pr-sec-txt">+91 70037 99172<br>+84 38 215 4314 (WhatsApp)</div>
      </div>
    </div>
  </div>
</div>"""


def inclusions():
    inc = [
        "Return airport transfers within Vietnam &mdash; all arrivals, departures &amp; inter-city.",
        "Premium hotel accommodation in Da Nang (2 nights) and Hanoi (3 nights).",
        "Overnight stay in the French Village at Ba Na Hills (1 night).",
        "5-star Halong Bay overnight luxury cruise (1 night).",
        "Ba Na Hills return cable car tickets.",
        "All sightseeing with entrance tickets to every attraction.",
        "Dragon Bridge Han River cruise &amp; fire and water show.",
        "Hoi An Ancient Town &amp; Hoai River lantern boat ride.",
        "Trang An UNESCO sampan boat journey (Ninh Binh).",
        "Cyclo Tour of Hanoi Old Quarter.",
        "Gondola canal ride at Mega Grand World, Hanoi.",
        "Daily Indian buffet breakfast, lunch &amp; dinner throughout.",
        "Dedicated trip leader throughout the entire tour.",
        "Vietnam Visa &mdash; fully arranged and processed by Bidesh &amp; Beyond on your behalf.",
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
        "International return flights (India &harr; Vietnam) &mdash; to be arranged independently.",
        "Travel &amp; Medical Insurance &mdash; highly recommended, please arrange before departure.",
        "Tips &amp; Gratuities &mdash; USD 40 per person total (USD 5 per day) for guides, drivers &amp; cruise staff.",
        "Minibar, in-room water bottles, cruise add-ons &amp; any hotel extras not listed under inclusions.",
        "Optional water sports &amp; adventure add-on activities.",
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
    return f"""<div class="page canc">
  <img class="pg-logo" src="file://{LOGO}" alt="">
  <img class="logo-wm" src="file://{LOGO}" alt="">
  <div class="canc-h">Terms &amp; Conditions</div>
  <div class="canc-sub">Cancellation Policy</div>
  <div class="canc-rule"></div>
  <p class="canc-note">We understand that travel plans may sometimes change unexpectedly. To maintain transparency and ensure smooth coordination of all arrangements, the following policy applies.</p>
  <div class="canc-tiers">
    <div class="canc-tier red" style="border-color:rgba(180,130,30,.70);background:rgba(244,211,94,.04);">
      <div class="canc-tier-hd">
        <span class="canc-icon" style="color:#F4D35E;">&#9888;</span>
        <span class="canc-window">Seat Reservation Charges</span>
      </div>
      <div class="canc-refund" style="color:#F4D35E;">Non-Refundable</div>
      <div class="canc-desc">The &#8377;25,000 seat reservation is non-refundable under any circumstances, regardless of the date of cancellation.</div>
    </div>
    <div class="canc-tier gold">
      <div class="canc-tier-hd">
        <span class="canc-icon gold">&#9679;</span>
        <span class="canc-window">30 &ndash; 59 days before departure</span>
      </div>
      <div class="canc-refund">50% Refund</div>
      <div class="canc-desc">50% refund of the balance amount paid (excluding seat reservation charges).</div>
    </div>
    <div class="canc-tier red">
      <div class="canc-tier-hd">
        <span class="canc-icon red">&#10007;</span>
        <span class="canc-window">29 days to 1 day before departure</span>
      </div>
      <div class="canc-refund">No Refund</div>
      <div class="canc-desc">No refund applicable. Confirmed bookings, hotels &amp; all operational arrangements have already been committed on your behalf.</div>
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
      <strong>Durga Puja Timing</strong>
      <p>The tour is timed to coincide with the Durga Puja festive season, adding a celebratory atmosphere to the journey. Some popular sites may have more visitors during this period; early morning visits (Golden Bridge, Ba Na Hills) are recommended and planned accordingly.</p>
    </li>
    <li>
      <strong>Physical Activity Level</strong>
      <p>Mua Cave requires climbing approximately 500 stone steps. The tour includes moderate walking at historic sites, bamboo basket boat rides, and optional kayaking. Comfortable, non-slip shoes are essential throughout.</p>
    </li>
    <li>
      <strong>Vietnam Visa</strong>
      <p>Indian passport holders require a visa for Vietnam. Bidesh &amp; Beyond provides full visa assistance. A scanned copy of your passport (front &amp; back) must be submitted at least 30 days before departure.</p>
    </li>
    <li>
      <strong>Force Majeure</strong>
      <p>Bidesh and Beyond is not liable for changes caused by natural events, airline delays, political circumstances, or other events beyond our control. Travel insurance is strongly recommended for all participants.</p>
    </li>
  </ul>
  <div class="ct">
    <div class="ct-l">Bookings &amp; Enquiries</div>
    <div class="ct-n">+91 70037 99172</div>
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
        '<title>Vietnam 2026 — Bidesh &amp; Beyond</title>'
        f'<style>{base_css}</style>'
        f'<style>{EXTRA_CSS}</style>'
        f'</head><body style="background:transparent">{FOOTER}'
        + "".join(pages)
        + '</body></html>'
    )


async def main():
    html = build()
    Path(TMP).write_text(html, encoding="utf-8")
    print("Rendering Vietnam A4 PDF…")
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
