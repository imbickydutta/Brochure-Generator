#!/usr/bin/env python3
"""Egypt Brochure — A4 (210 × 297mm).
Uses the EXACT same CSS from generate_kenya_a4.py + the v2 overrides from
generate_kenya_a4_v2.py. Page builders follow the same HTML class structure
as generate_kenya_pdf.py. Only the content is Egypt-specific.
"""
import asyncio, os
from pathlib import Path
from playwright.async_api import async_playwright
import generate_kenya_a4 as ka4   # provides ka4.CSS, ka4.W, ka4.H

BASE = "/Users/bickydutta/Brochure Generator"
OUT  = f"{BASE}/output/egypt/Egypt_A4.pdf"
TMP  = "/private/tmp/egypt_a4.html"
IMGS = f"{BASE}/images/egypt/pages"
FNTS = f"{BASE}/fonts"
LOGO = f"{BASE}/images/kenya/logov3_nobg.png"

W, H = ka4.W, ka4.H   # "210mm", "297mm"

def I(name): return f"file://{IMGS}/{name}.jpg"

# ─── Itinerary ────────────────────────────────────────────────────────────────
# (num, date_lbl, loc, title, body, [(label, text)…], img_key, bg_pos, font)
DAYS = [
    ("00", "Sept 28, 2026", "Kolkata → Mumbai", "Journey Begins",
     "Fly from Kolkata (or any city across India) to Mumbai, arriving by 9:00 PM. Meet your fellow travellers for a pre-departure briefing before our international flight the next morning — the very first step of an unforgettable odyssey.",
     [], "d00", "center 35%", "akhenaton"),

    ("01", "Sept 29, 2026", "Arrival &amp; Alexandria", "Arrival in Egypt &amp; Alexandria",
     "Arrive at Cairo International Airport around 9:30 AM. Our local Egyptian representative &mdash; holding a Bidhan Bar Vlogs placard &mdash; greets you and we board our luxury Mercedes-Benz coach for a scenic 3-hour drive to Alexandria.",
     [("Lunch",    "Delicious Indian lunch at a local restaurant en route."),
      ("Check-in", "Sea-facing hotel in Alexandria, overlooking the Mediterranean."),
      ("Dinner",   "Leisurely dinner soaking in the coastal ambiance of the harbor."),
      ("Overnight","Stay in Alexandria.")],
     "d01", "center 40%", "greek"),

    ("02", "Sept 30, 2026", "Alexandria Tour", "Catacombs &amp; Cairo Transfer",
     "After breakfast, explore Alexandria &mdash; once home to the world&rsquo;s greatest library. Visit the Catacombs of Kom El Shoqafa (a Wonder of the Middle Ages), the Citadel of Qaitbay, and the stunning modern Bibliotheca Alexandrina.",
     [("Lunch",    "Fresh seafood lunch by the harbor — a Mediterranean highlight."),
      ("Shopping", "Drive back to Cairo via Khan el-Khalili Bazaar — 1.5 hrs of spices, lamps &amp; souvenirs."),
      ("Check-in", "Giza hotel with a breathtaking direct view of the Great Pyramids."),
      ("Dinner",   "Rooftop restaurant dinner with the pyramids illuminated under the night sky."),
      ("Overnight","Stay in Giza.")],
     "d02", "center 30%", "greek"),

    ("03", "Oct 01, 2026", "Cairo Heights", "Pyramids &amp; Sphinx",
     "Wake up to an iconic pyramid view. Full day at the Giza Plateau — the Great Pyramid of Khufu (sole surviving Wonder of the Ancient World), the Sphinx, and a camel ride across the desert sands with panoramic views of all nine pyramids.",
     [("Sakkara",  "Egypt&rsquo;s oldest stone structure — the Step Pyramid of Djoser, Titi Pyramid &amp; Ka Gemni Tomb with ancient hieroglyphics."),
      ("Lunch",    "Egyptian Barbeque lunch at a local restaurant."),
      ("Evening",  "Transfer to Giza Railway Station to board the overnight luxury sleeping train to Aswan."),
      ("Overnight","Onboard the train — private 2-berth cabin with bedding &amp; dinner service.")],
     "d03", "center center", "akhenaton"),

    ("04", "Oct 02, 2026", "Aswan &amp; Nile Cruise", "Philae Temple &amp; the Felucca",
     "Wake to the gentle rhythm of the train rolling along the Nile. Breakfast served onboard as rural Egypt unfolds outside. Arrive in Aswan around 9:15 AM and transfer to your 5-star Nile Cruise.",
     [("Philae Temple","Reach the magnificent Temple of Goddess Isis via a serene Felucca ride across the Nile."),
      ("Gallery",  "Explore a local essence &amp; oil gallery — aromatic oils used for healing since ancient times."),
      ("Sunset",   "Return to the cruise for golden views over the Nile — a photographer&rsquo;s delight."),
      ("Overnight","Onboard the cruise in Aswan.")],
     "d04", "center center", "akhenaton"),

    ("05", "Oct 03, 2026", "Abu Simbel &amp; Kom Ombo", "Temples &amp; Sailing",
     "Early start (~5:00 AM) with breakfast boxes for the Abu Simbel Temples — a 3-hour drive through the silent Sahara. Witness the temples of Ramses II and Queen Nefertari, UNESCO masterpieces rescued from the rising Nile in 1964.",
     [("Return",   "Back to cruise by 1:30 PM for lunch onboard."),
      ("Kom Ombo", "Sail to the Twin Temple of Sobek, the Crocodile God &mdash; visited at sunset."),
      ("Evening",  "Sail towards Edfu with dinner &amp; entertainment onboard."),
      ("Overnight","Onboard the cruise, anchored at Edfu.")],
     "d05", "center 35%", "akhenaton"),

    ("06", "Oct 04, 2026", "Esna Lock &amp; Luxor", "A Relaxed Day on the Nile",
     "After several early mornings, today begins slower. Wake at your own pace and enjoy a relaxed breakfast onboard while sailing the scenic Nile, watching small villages drift by.",
     [("Esna Lock",      "Experience the 1906 British-engineered Esna Lock — lowers ships 8 metres &amp; predates the Panama Canal."),
      ("Luxor Temple",   "Arrive Luxor by late afternoon to visit the stunning Luxor Temple at golden sunset."),
      ("Farewell Dinner","Last dinner onboard the cruise. Settle any extra cruise bills (Wi-Fi, beverages)."),
      ("Overnight",      "Onboard the cruise in Luxor.")],
     "d06", "center 40%", "greek"),

    ("07", "Oct 05, 2026", "Luxor West Bank", "Valley of the Kings",
     "After breakfast, check out and explore the West Bank of Luxor — the royal burial ground of the Pharaohs.",
     [("Valley of the Kings","Burial site of Tutankhamun and Egypt&rsquo;s greatest rulers."),
      ("More Highlights",    "Alabaster Workshop, Karnak Temple (largest temple complex in the world) &amp; Colossi of Memnon."),
      ("Optional",           "Sunrise Hot Air Balloon Ride over Luxor — ~$95 USD (pickup 4:10 AM, 50 mins)."),
      ("Transfer",           "Indian lunch, then drive through desert highway to Hurghada (~4&ndash;5 hrs)."),
      ("Overnight",          "Beachfront resort on the Red Sea with lavish buffet dinner.")],
     "d07", "center 30%", "akhenaton"),

    ("08", "Oct 06, 2026", "Red Sea Relaxation", "Resort &amp; Island Day",
     "A relaxed day by the Red Sea Riviera. Enjoy your resort&rsquo;s private beach, swim, or sip drinks by the pool — breakfast, lunch &amp; dinner with unlimited soft drinks are included.",
     [("Optional Excursion","Red Sea Island Experience (Orange Bay / Giftun / OlaOla) — $65 USD per person. Yacht cruise, snorkeling, beach lunch &amp; soft drinks."),
      ("Farewell Dinner",   "Join our group Farewell Dinner as we celebrate an unforgettable journey through Egypt."),
      ("Overnight",         "Stay in Hurghada.")],
     "d08", "center 65%", "akhenaton"),

    ("09", "Oct 07, 2026", "Return to Cairo", "Grand Egyptian Museum",
     "After breakfast, check out and drive to Cairo by private coach — packed lunch boxes provided onboard. Enjoy scenic desert landscapes and Red Sea coastal roads along the way. Arrive Cairo around 2:30 PM.",
     [("Grand Museum","The Grand Egyptian Museum — world&rsquo;s largest archaeological museum, with 100,000+ ancient treasures including the full Tutankhamun collection."),
      ("Hotel",       "Check into your downtown hotel. Free evening for shopping or personal exploration."),
      ("Dinner",      "Dinner at an Indian restaurant."),
      ("Overnight",   "Final night in Cairo.")],
     "d09", "center center", "akhenaton"),

    ("10", "Oct 08, 2026", "Departure", "Farewell, Egypt",
     "After breakfast, check out and transfer to Cairo International Airport for your return flight to India. Carry home a thousand memories of ancient Egypt and the stories that time never forgot.",
     [], "d10", "center 40%", "akhenaton"),
]

# ─── Egypt-specific CSS additions on top of Kenya A4 base ─────────────────────
# Mirrors exactly what generate_kenya_a4_v2.py does as overrides:
EXTRA_CSS = f"""
/* ── Egypt title font — Caesar Dressing for all day titles ── */
.d-title {{ font-family:'Caesar Dressing',cursive; font-weight:400; letter-spacing:.04em; }}

/* ── clear mobile dark gradient from d-cnt ── */
.d-cnt {{ background:none; }}

/* ── v2: remove photo gradient so images show through ── */
.d-grad {{ display:none !important; }}

/* ── v2: day number — solid gold, zero-blur outline shadow ── */
.d-num {{
  color:rgba(212,175,55,0.92) !important;
  text-shadow:
    2px  2px 0 rgba(0,0,0,0.70),
   -1px -1px 0 rgba(0,0,0,0.55),
    2px -1px 0 rgba(0,0,0,0.55),
   -1px  2px 0 rgba(0,0,0,0.55) !important;
}}

/* ── v2: date label — Cinzel gold, zero-blur outline shadow ── */
.d-lbl {{
  font-family:'Cinzel',serif !important; color:#FFD966 !important;
  text-shadow:1px 1px 0 rgba(0,0,0,0.60), -1px -1px 0 rgba(0,0,0,0.40),
              1px -1px 0 rgba(0,0,0,0.30), -1px 1px 0 rgba(0,0,0,0.30) !important;
}}

/* ── v2: title — white, zero-blur outline shadow (Kenya v2 style — no compositing layer) ── */
.d-title {{
  color:#FFFFFF !important;
  text-shadow:
    2px  2px 0 rgba(0,0,0,0.38),
   -1px -1px 0 rgba(0,0,0,0.25),
    2px -1px 0 rgba(0,0,0,0.20),
   -1px  2px 0 rgba(0,0,0,0.20) !important;
}}

/* ── v2: cover logo — bigger and fully visible ── */
.cv-logo-tr {{ width:24mm !important; height:24mm !important; opacity:1.0 !important; }}

/* ── v2: fixed footer repeats on every printed page ── */
.v2-footer {{
  position:fixed; bottom:0; left:0; right:0; height:9mm; z-index:200;
  display:flex; align-items:center; justify-content:space-between;
  padding:0 12mm;
  background:rgba(14,8,2,0.92);
  border-top:.5px solid rgba(155,123,26,0.45);
}}
.v2-ft-brand {{
  font-family:'Cinzel',serif; font-size:6.5pt; letter-spacing:.32em;
  color:rgba(212,175,55,0.88); text-transform:uppercase;
}}
.v2-ft-phones {{
  font-family:'Manrope',sans-serif; font-size:8pt; font-weight:600;
  letter-spacing:.04em; color:rgba(255,255,255,0.92);
  display:flex; align-items:center; gap:3mm;
}}
.v2-ft-sep {{ color:rgba(212,175,55,0.45); }}
.v2-ft-wa  {{ color:rgba(212,175,55,0.72); font-size:7pt; font-weight:400; }}

/* ── v2: pricing page layout + new section-based classes ── */
.pricing {{
  padding:14mm 16mm !important;
  justify-content:center !important;
  align-items:stretch !important;
}}
.pr-cnt {{ display:flex; flex-direction:column; width:100%; }}
.pr-pg-title {{
  font-family:'Cinzel Decorative',serif; font-size:19pt; font-weight:700;
  color:#F5EFE6; margin-bottom:3mm;
}}
.pr-pg-rule {{
  width:100%; height:.5px;
  background:linear-gradient(to right,rgba(212,175,55,.70),transparent);
  margin-bottom:6mm;
}}
.pr-sections {{ display:flex; flex-direction:column; width:100%; }}
.pr-sec {{
  padding:5mm 0;
  border-bottom:.5px solid rgba(212,175,55,.18);
}}
.pr-sec:last-child {{ border-bottom:none; padding-bottom:0; }}
.pr-sec-lbl {{
  font-family:'Cinzel',serif; font-size:9pt; font-weight:700;
  letter-spacing:.14em; color:#D4AF37; text-transform:uppercase;
  margin-bottom:2mm;
}}
.pr-sec-txt {{
  font-family:'EB Garamond',serif; font-size:14.5pt;
  color:rgba(232,220,196,.82); line-height:1.58;
}}

/* ── inclusions / exclusions: tighter gap + footer clearance ── */
.inc {{ padding-bottom:14mm !important; }}
.inc-list {{ gap:6mm !important; }}

/* ── v2: notes — tighter spacing so Force Majeure + contact box both fit ── */
.notes {{ padding:8mm 13mm !important; }}
.notes .notes-h {{ margin-bottom:4mm !important; }}
.nl {{ gap:1.5mm !important; }}
.nl li {{ padding:2.5mm 7mm !important; }}
.ct {{ margin-top:3mm !important; }}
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

# ─── Page builders — same HTML class structure as generate_kenya_pdf.py ────────

def cover():
    return f"""<div class="page">
  <div class="cv-bg" style="background:url('{I('cover')}') center 45% / cover no-repeat"></div>
  <div class="cv-grad"></div>
  <div class="cv-f1"></div><div class="cv-f2"></div>
  <img class="cv-logo-tr" src="file://{LOGO}" alt="">
  <div class="cv-cnt">
    <div class="cv-brand">Bidesh &amp; Beyond</div>
    <div class="cv-pre">Presents</div>
    <h1 class="cv-title">EGYPT</h1>
    <div class="cv-sub">The Ultimate Experience</div>
    <div class="cv-rule"></div>
    <div class="cv-dest">Alexandria &nbsp;&middot;&nbsp; Cairo &nbsp;&middot;&nbsp; Nile Cruise &nbsp;&middot;&nbsp; Hurghada</div>
    <div class="cv-rule"></div>
    <div class="cv-dates">Sep 28 &ndash; Oct 08, 2026 &nbsp;&middot;&nbsp; 10 Days</div>
    <div class="cv-host">A curated group journey with Bidhan Bar Vlogs</div>
  </div>
</div>"""


def intro():
    return f"""<div class="page intro">
  <img class="pg-logo" src="file://{LOGO}" alt="">
  <div class="in-img" style="background:url('{I('intro_grp')}') center 40% / cover no-repeat">
    <div class="in-img-ov"></div>
    <div class="in-img-lbl">Egypt &nbsp;&middot;&nbsp; September &ndash; October 2026</div>
  </div>
  <div class="in-body">
    <div>
      <div class="in-orn">
        <div class="in-orn-l"></div><div class="in-orn-d"></div><div class="in-orn-r"></div>
      </div>
      <div class="in-lbl">A Journey Through Antiquity</div>
      <p class="in-q">&ldquo;Trace the footsteps of pharaohs, cruise the timeless Nile, and stand before monuments that have captivated the world for millennia.&rdquo;</p>
      <p class="in-p">Join Bidhan Bar Vlogs on an exclusive 10-day journey through Egypt&rsquo;s most iconic landscapes &mdash; from the Pyramids of Giza to the temples of Abu Simbel, from a 5-star Nile Cruise to the crystal waters of the Red Sea.</p>
    </div>
    <div class="in-stats">
      <div class="in-stat"><div class="in-stat-n">10</div><div class="in-stat-l">Days of<br>Discovery</div></div>
      <div class="in-stat"><div class="in-stat-n">5</div><div class="in-stat-l">Cities &amp;<br>Destinations</div></div>
      <div class="in-stat"><div class="in-stat-n">1</div><div class="in-stat-l">5-Star<br>Nile Cruise</div></div>
      <div class="in-stat"><div class="in-stat-n" style="font-size:13pt;line-height:1.3">Expert<br>Guide</div><div class="in-stat-l" style="margin-top:2mm">Egyptologist<br>Throughout</div></div>
    </div>
  </div>
</div>"""


def day_page(num, date_lbl, loc, title, body, acts, img_key, bg_pos, font="akhenaton"):
    acts_html = "".join(
        f'<li><span class="d-dot">&#8226;</span><span><b>{lbl}:</b> {txt}</span></li>\n'
        for lbl, txt in acts
    )
    acts_block = f'<ul class="d-acts">{acts_html}</ul>' if acts else ""
    body_cls   = "d-body" if acts else "d-body d-body-only"
    return f"""<div class="page day" style="background:#0E0905">
  <div class="d-bg" style="background-color:#0E0905;background-image:url('{I(img_key)}');background-position:{bg_pos};background-size:cover;background-repeat:no-repeat"></div>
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
    <div class="d-brd">Bidesh &amp; Beyond &nbsp;&middot;&nbsp; Egypt 2026</div>
  </div>
</div>"""


def pricing():
    return f"""<div class="page pricing">
  <img class="pg-logo" src="file://{LOGO}" alt="">
  <div class="pr-wm" style="background:url('{I('d03')}') center / cover no-repeat; opacity:.06"></div>
  <div class="pr-cnt">
    <div class="pr-pg-title">Booking &amp; Pricing</div>
    <div class="pr-pg-rule"></div>
    <div class="pr-sections">
      <div class="pr-sec">
        <div class="pr-sec-lbl">Total Investment</div>
        <div class="pr-sec-txt">&#8377;98,000 + $930 USD &nbsp;&middot;&nbsp; Per Person</div>
      </div>
      <div class="pr-sec">
        <div class="pr-sec-lbl">Payment Structure</div>
        <div class="pr-sec-txt">Booking amount &#8377;40,000 &nbsp;&#8250;&nbsp; Second instalment &#8377;58,000 (60 days prior) &nbsp;&#8250;&nbsp; Final $930 USD (30 days prior)</div>
      </div>
      <div class="pr-sec">
        <div class="pr-sec-lbl">Tax</div>
        <div class="pr-sec-txt">5% GST and 2% TCS applicable on &#8377;98,000. TCS is refundable/adjustable through your ITR filing.</div>
      </div>
      <div class="pr-sec">
        <div class="pr-sec-lbl">To Reserve Your Place</div>
        <div class="pr-sec-txt">Send a scanned copy of your passport (front &amp; back) along with a booking deposit of &#8377;40,000 to confirm your seat.</div>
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
        "Return airport transfers within Egypt — all arrivals, departures &amp; inter-city.",
        "Accommodation in 4-star &amp; above hotels (Alexandria, Cairo, Giza, Hurghada).",
        "5-star Nile River Cruise — 3 nights (Aswan to Luxor).",
        "Overnight luxury sleeping train Cairo–Aswan — private 2-berth cabin with dinner.",
        "Private Mercedes-Benz coach with washroom for all road transfers.",
        "Daily buffet Breakfast, Lunch &amp; Dinner as specified in the itinerary.",
        "All sightseeing with entrance tickets to every monument.",
        "Abu Simbel Temples excursion (early morning).",
        "Professional English-speaking Egyptologist guide throughout.",
        "Tour escort from India — Bidhan Bar.",
        "Egypt Visa assistance and fees.",
    ]
    il = "\n".join(f'<li><span class="it">&#10022;</span>{x}</li>' for x in inc)
    return f"""<div class="page inc">
  <img class="pg-logo" src="file://{LOGO}" alt="">
  <div class="inc-h">Tour Package</div>
  <div class="inc-sub">What&rsquo;s Included</div>
  <div class="inc-rule"></div>
  <div class="inc-col-t">All of the following is covered in your package</div>
  <ul class="inc-list">{il}</ul>
</div>"""


def exclusions():
    exc = [
        "International return flights (Kolkata–Cairo–Kolkata) — to be arranged independently.",
        "Travel &amp; Medical Insurance — highly recommended, please arrange before departure.",
        "Tips &amp; Gratuities for guides, drivers &amp; cruise staff (~$9 USD/day, approx. $90 total).",
        "Drinking water &amp; all beverages — alcoholic &amp; non-alcoholic.",
        "Additional cruise bills — Wi-Fi, packaged water, tea, coffee &amp; soft drinks.",
        "Optional Hot Air Balloon Ride over Luxor (~$95 USD per person).",
        "Optional Red Sea activities — island excursions, snorkeling, banana boat, jet ski &amp; diving.",
        "Washroom usage fees en route.",
        "Personal expenses — laundry, phone calls &amp; camera fees.",
        "Anything not explicitly mentioned under Inclusions.",
    ]
    el = "\n".join(f'<li><span class="ix">&ndash;</span>{x}</li>' for x in exc)
    return f"""<div class="page inc">
  <img class="pg-logo" src="file://{LOGO}" alt="">
  <div class="inc-h">Tour Package</div>
  <div class="inc-sub">What&rsquo;s Excluded</div>
  <div class="inc-rule"></div>
  <div class="inc-col-t">The following are the traveller&rsquo;s own responsibility</div>
  <ul class="inc-list">{el}</ul>
</div>"""


def cancellation():
    return f"""<div class="page canc">
  <img class="pg-logo" src="file://{LOGO}" alt="">
  <div class="canc-h">Terms &amp; Conditions</div>
  <div class="canc-sub">Cancellation Policy</div>
  <div class="canc-rule"></div>
  <p class="canc-note">We understand that travel plans may sometimes change unexpectedly. To maintain transparency and ensure smooth coordination of all arrangements, the following policy applies.</p>
  <div class="canc-tiers">
    <div class="canc-tier red" style="border-color:rgba(180,130,30,.70);background:rgba(212,175,55,.04);">
      <div class="canc-tier-hd">
        <span class="canc-icon" style="color:#D4AF37;">&#9888;</span>
        <span class="canc-window">Seat Reservation Charges</span>
      </div>
      <div class="canc-refund" style="color:#D4AF37;">Non-Refundable</div>
      <div class="canc-desc">Seat reservation charges are non-refundable under any circumstances, regardless of the date of cancellation.</div>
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
  <div class="notes-h">Important Information</div>
  <ul class="nl">
    <li>
      <strong>Activity Level</strong>
      <p>This tour involves moderate walking, sometimes on uneven surfaces or sand at archaeological sites. Comfortable walking shoes are essential. May not be suitable for individuals with severe mobility limitations.</p>
    </li>
    <li>
      <strong>Time Management</strong>
      <p>Group travel requires punctuality. Adherence to scheduled departure times ensures all planned activities are completed without delay to the rest of the group.</p>
    </li>
    <li>
      <strong>Itinerary Flexibility</strong>
      <p>While every effort is made to follow the itinerary as planned, the sequence of sightseeing or hotel assignments may be adjusted due to local conditions, flight schedules, or circumstances beyond our control.</p>
    </li>
    <li>
      <strong>Force Majeure</strong>
      <p>Bidesh and Beyond is not liable for changes caused by natural disasters, strikes, political unrest, airline delays, or other events beyond our control. Additional costs from such events are the traveller&rsquo;s responsibility.</p>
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
    # Strip !important from .d-bg background-position so per-page inline bg_pos values take effect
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
        '<title>Egypt 2026 — Bidesh &amp; Beyond</title>'
        f'<style>{base_css}</style>'
        f'<style>{EXTRA_CSS}</style>'
        # Inline style on body overrides any remaining stylesheet rule without needing !important
        f'</head><body style="background:transparent">{FOOTER}'
        + "".join(pages)
        + '</body></html>'
    )


async def main():
    html = build()
    Path(TMP).write_text(html, encoding="utf-8")
    print("Rendering Egypt A4 PDF…")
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
