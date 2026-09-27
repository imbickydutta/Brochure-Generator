#!/usr/bin/env python3
"""Egypt Brochure — mobile 9:16 portrait, 210×375mm, large readable text."""
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

OUT  = "/Users/bickydutta/Brochure Generator/Egypt_v2.pdf"
TMP  = "/private/tmp/egypt_brochure.html"
IMGS = "/Users/bickydutta/Brochure Generator/images/opt"
FNTS = "/Users/bickydutta/Brochure Generator/fonts"

# Page dimensions: 9:16 ratio — looks native on any phone
W, H = "210mm", "375mm"

def I(name): return f"file://{IMGS}/{name}.jpg"

# font: "akhenaton" = Cinzel Decorative (Pharaonic/ancient Egypt)
#        "greek"    = Caesar Dressing   (Greco-Roman Alexandria, Ptolemaic temples)
DAYS = [
    ("00","Sept 28, 2026","Kolkata → Mumbai","Journey Begins",
     "Fly from Kolkata (or any city across India) to Mumbai, arriving by 9:00 PM. Meet your fellow travellers for a pre-departure briefing before our international flight the next morning — the very first step of an unforgettable odyssey.",
     [], "d00", "center 35%", "akhenaton"),

    ("01","Sept 29, 2026","Arrival &amp; Alexandria","Arrival in Egypt &amp; Alexandria",
     "Arrive at Cairo International Airport around 9:30 AM. Our local Egyptian representative &mdash; holding a Bidhan Bar Vlogs placard &mdash; greets you and we board our luxury Mercedes-Benz coach for a scenic 3-hour drive to Alexandria.",
     [("Lunch","Delicious Indian lunch at a local restaurant en route."),
      ("Check-in","Sea-facing hotel in Alexandria, overlooking the Mediterranean."),
      ("Dinner","Leisurely dinner soaking in the coastal ambiance of the harbor."),
      ("Overnight","Stay in Alexandria.")],
     "d01","center 40%","greek"),

    ("02","Sept 30, 2026","Alexandria Tour","Catacombs &amp; Cairo Transfer",
     "After breakfast, explore Alexandria &mdash; once home to the world&rsquo;s greatest library. Visit the Catacombs of Kom El Shoqafa (a Wonder of the Middle Ages), the Citadel of Qaitbay, and the stunning modern Bibliotheca Alexandrina.",
     [("Lunch","Fresh seafood lunch by the harbor — a Mediterranean highlight."),
      ("Shopping","Drive back to Cairo via Khan el-Khalili Bazaar — 1.5 hrs of spices, lamps &amp; souvenirs."),
      ("Check-in","Giza hotel with a breathtaking direct view of the Great Pyramids."),
      ("Dinner","Rooftop restaurant dinner with the pyramids illuminated under the night sky."),
      ("Overnight","Stay in Giza.")],
     "d02","center 30%","greek"),

    ("03","Oct 01, 2026","Cairo Heights","Pyramids &amp; Sphinx",
     "Wake up to an iconic pyramid view. Full day at the Giza Plateau — the Great Pyramid of Khufu (sole surviving Wonder of the Ancient World), the Sphinx, and a camel ride across the desert sands with panoramic views of all nine pyramids.",
     [("Sakkara","Egypt&rsquo;s oldest stone structure — the Step Pyramid of Djoser, Titi Pyramid &amp; Ka Gemni Tomb with ancient hieroglyphics."),
      ("Lunch","Egyptian Barbeque lunch at a local restaurant."),
      ("Evening","Transfer to Giza Railway Station to board the overnight luxury sleeping train to Aswan."),
      ("Overnight","Onboard the train — private 2-berth cabin with bedding &amp; dinner service.")],
     "d03","center center","akhenaton"),

    ("04","Oct 02, 2026","Aswan &amp; Nile Cruise","Philae Temple &amp; Felucca Ride",
     "Wake to the gentle rhythm of the train rolling along the Nile. Breakfast served onboard as rural Egypt unfolds outside. Arrive in Aswan around 9:15 AM and transfer to your 5-star Nile Cruise.",
     [("Philae Temple","Reach the magnificent Temple of Goddess Isis via a serene Felucca ride across the Nile."),
      ("Gallery","Explore a local essence &amp; oil gallery — aromatic oils used for healing since ancient times."),
      ("Sunset","Return to the cruise for golden views over the Nile — a photographer&rsquo;s delight."),
      ("Overnight","Onboard the cruise in Aswan.")],
     "d04","center center","akhenaton"),

    ("05","Oct 03, 2026","Abu Simbel &amp; Kom Ombo","Temples &amp; Sailing",
     "Early start (~5:00 AM) with breakfast boxes for the Abu Simbel Temples — a 3-hour drive through the silent Sahara. Witness the temples of Ramses II and Queen Nefertari, UNESCO masterpieces rescued from the rising Nile in 1964.",
     [("Return","Back to cruise by 1:30 PM for lunch onboard."),
      ("Kom Ombo","Sail to the Twin Temple of Sobek, the Crocodile God &mdash; visited at sunset."),
      ("Evening","Sail towards Edfu with dinner &amp; entertainment onboard."),
      ("Overnight","Onboard the cruise, anchored at Edfu.")],
     "d05","center 35%","akhenaton"),

    ("06","Oct 04, 2026","Esna Lock &amp; Luxor","A Relaxed Day on the Nile",
     "After several early mornings, today begins slower. Wake at your own pace and enjoy a relaxed breakfast onboard while sailing the scenic Nile, watching small villages drift by.",
     [("Esna Lock","Experience the 1906 British-engineered Esna Lock — lowers ships 8 metres &amp; predates the Panama Canal."),
      ("Luxor Temple","Arrive Luxor by late afternoon to visit the stunning Luxor Temple at golden sunset."),
      ("Farewell Dinner","Last dinner onboard the cruise. Settle any extra cruise bills (Wi-Fi, beverages)."),
      ("Overnight","Onboard the cruise in Luxor.")],
     "d06","center 40%","greek"),

    ("07","Oct 05, 2026","Luxor West Bank","Valley of the Kings",
     "After breakfast, check out and explore the West Bank of Luxor — the royal burial ground of the Pharaohs.",
     [("Valley of the Kings","Burial site of Tutankhamun and Egypt&rsquo;s greatest rulers."),
      ("More Highlights","Alabaster Workshop, Karnak Temple (largest temple complex in the world) &amp; Colossi of Memnon."),
      ("Optional","Sunrise Hot Air Balloon Ride over Luxor — ~$95 USD (pickup 4:10 AM, 50 mins)."),
      ("Transfer","Indian lunch, then drive through desert highway to Hurghada (~4&ndash;5 hrs)."),
      ("Overnight","Beachfront resort on the Red Sea with lavish buffet dinner.")],
     "d07","center 30%","akhenaton"),

    ("08","Oct 06, 2026","Red Sea Relaxation","Resort &amp; Island Day",
     "A relaxed day by the Red Sea Riviera. Enjoy your resort&rsquo;s private beach, swim, or sip drinks by the pool — breakfast, lunch &amp; dinner with unlimited soft drinks are included.",
     [("Optional Excursion","Red Sea Island Experience (Orange Bay / Giftun / OlaOla) — $65 USD per person. Yacht cruise, snorkeling, beach lunch &amp; soft drinks."),
      ("Farewell Dinner","Join our group Farewell Dinner as we celebrate an unforgettable journey through Egypt."),
      ("Overnight","Stay in Hurghada.")],
     "d08","center 65%","akhenaton"),

    ("09","Oct 07, 2026","Return to Cairo","Grand Egyptian Museum",
     "After breakfast, check out and drive to Cairo by private coach — packed lunch boxes provided onboard. Enjoy scenic desert landscapes and Red Sea coastal roads along the way. Arrive Cairo around 2:30 PM.",
     [("Grand Museum","The Grand Egyptian Museum — world&rsquo;s largest archaeological museum, with 100,000+ ancient treasures including the full Tutankhamun collection."),
      ("Hotel","Check into your downtown hotel. Free evening for shopping or personal exploration."),
      ("Dinner","Dinner at an Indian restaurant."),
      ("Overnight","Final night in Cairo.")],
     "d09","center center","akhenaton"),

    ("10","Oct 08, 2026","Departure","Farewell, Egypt",
     "After breakfast, check out and transfer to Cairo International Airport for your return flight to India. Carry home a thousand memories of ancient Egypt and the stories that time never forgot.",
     [], "d10","center 40%","akhenaton"),
]

CSS = f"""
@import url('file://{FNTS}/fonts.css');

*, *::before, *::after {{
  box-sizing: border-box; margin: 0; padding: 0;
  -webkit-print-color-adjust: exact !important;
  print-color-adjust: exact !important;
}}
@page {{ size: {W} {H} portrait; margin: 0; }}
html, body {{ width: {W}; background: #1A1A1A; font-family: 'EB Garamond', serif; }}

.page {{
  width: {W}; height: {H};
  position: relative; overflow: hidden;
  page-break-after: always; page-break-inside: avoid;
}}
.last {{ page-break-after: auto; }}

/* ═══════════ SHARED PAGE LOGO ═══════════ */
.pg-logo {{
  position:absolute; top:7mm; right:7mm; z-index:20;
  width:14mm; height:14mm;
  object-fit:contain; opacity:0.28;
}}

/* ═══════════ COVER MID ORNAMENT ═══════════ */
.cv-mid {{
  position:absolute; top:53%; left:0; right:0; z-index:12;
  text-align:center; padding:0 22mm;
}}
.cv-mid-rule {{
  display:flex; align-items:center; justify-content:center; gap:4mm;
}}
.cv-mid-rule-line {{
  flex:1; height:.5px;
  background:rgba(212,175,55,0.35);
}}
.cv-mid-diamond {{
  width:5px; height:5px;
  border:.6px solid rgba(212,175,55,0.55);
  transform:rotate(45deg); flex-shrink:0;
}}
.cv-mid-cities {{
  font-family:'Cinzel',serif; font-size:7pt;
  letter-spacing:.45em; color:rgba(232,220,196,0.52);
  text-transform:uppercase; margin:3.5mm 0;
}}

/* ═══════════ COVER ═══════════ */
.cv-bg {{
  position:absolute; inset:0;
  background:url('{I("cover")}') center 45% / cover no-repeat;
}}
.cv-grad {{
  position:absolute; inset:0;
  background:linear-gradient(to bottom,
    rgba(26,26,26,0.10)  0%,
    rgba(26,26,26,0.45) 38%,
    rgba(26,26,26,0.92) 65%,
    rgba(26,26,26,0.99) 100%);
}}
.cv-f1 {{ position:absolute; inset:8mm;  border:.6px solid rgba(212,175,55,.40); }}
.cv-f2 {{ position:absolute; inset:12mm; border:.3px solid rgba(212,175,55,.18); }}
.cv-f1::before,.cv-f1::after {{
  content:''; position:absolute;
  border-color:rgba(212,175,55,.75); border-style:solid;
}}
.cv-f1::before {{ top:-1.5px;left:-1.5px; width:12mm;height:12mm; border-width:1.5px 0 0 1.5px; }}
.cv-f1::after  {{ bottom:-1.5px;right:-1.5px; width:12mm;height:12mm; border-width:0 1.5px 1.5px 0; }}
.cv-cnt {{
  position:absolute; inset:0; z-index:10;
  display:flex; flex-direction:column; align-items:center;
  justify-content:flex-end; padding:0 18mm 28mm; text-align:center;
}}
.cv-brand {{
  font-family:'Cinzel',serif; font-size:7.5pt; letter-spacing:.55em;
  color:rgba(212,175,55,.55); text-transform:uppercase; margin-bottom:8mm;
}}
.cv-logo-tr {{
  position:absolute; top:18mm; right:18mm; z-index:20;
  width:22mm; height:22mm;
  object-fit:contain; opacity:0.72;
}}
.cv-pre {{
  font-family:'Cinzel',serif; font-size:6.5pt; letter-spacing:.35em;
  color:rgba(212,175,55,.40); text-transform:uppercase; margin-bottom:5mm;
}}
.cv-title {{
  font-family:'Cinzel Decorative',serif; font-size:58pt; font-weight:900;
  color:#F5EFE6; letter-spacing:.06em; line-height:1; margin-bottom:3mm;
}}
.cv-sub {{
  font-family:'Cinzel',serif; font-size:12pt; letter-spacing:.18em;
  color:#D4AF37; text-transform:uppercase; margin-bottom:10mm;
}}
.cv-rule {{
  width:44mm; height:.5px;
  background:linear-gradient(to right,transparent,rgba(212,175,55,.7),transparent);
  margin:0 auto 10mm;
}}
.cv-dates {{
  font-family:'Manrope',sans-serif; font-size:9pt; letter-spacing:.22em;
  color:rgba(232,220,196,.85); text-transform:uppercase; margin-bottom:3.5mm;
}}
.cv-host {{
  font-family:'Manrope',sans-serif; font-size:9pt; font-weight:300; font-style:italic;
  color:rgba(212,175,55,.45);
}}

/* ═══════════ INTRO ═══════════ */
.intro {{ display:flex; flex-direction:column; background:#1A1A1A; }}
.in-img {{
  height:145mm; flex-shrink:0; position:relative;
  background:url('{I("d05")}') center 35% / cover no-repeat;
}}
.in-img-ov {{
  position:absolute; inset:0;
  background:linear-gradient(to bottom,
    rgba(26,26,26,.10) 0%,rgba(26,26,26,.65) 70%,rgba(26,26,26,1) 100%);
}}
.in-img-lbl {{
  position:absolute; bottom:10mm; left:0; right:0; text-align:center;
  font-family:'Cinzel',serif; font-size:7pt; letter-spacing:.45em;
  color:rgba(212,175,55,.55); text-transform:uppercase;
}}
.in-body {{
  flex:1; padding:12mm 16mm 14mm;
  display:flex; flex-direction:column; justify-content:space-between;
}}
.in-orn {{ display:flex; align-items:center; gap:4mm; margin-bottom:7mm; }}
.in-orn-l {{ flex:1; height:.5px; background:linear-gradient(to right,transparent,#D4AF37); }}
.in-orn-r {{ flex:1; height:.5px; background:linear-gradient(to left,transparent,#D4AF37); }}
.in-orn-d {{ width:6px; height:6px; background:#D4AF37; transform:rotate(45deg); flex-shrink:0; }}
.in-lbl {{
  font-family:'Cinzel',serif; font-size:12pt; letter-spacing:.40em;
  color:#D4AF37; text-transform:uppercase; text-align:center; margin-bottom:8mm;
}}
.in-q {{
  font-family:'EB Garamond',serif; font-size:21pt; font-weight:400; font-style:italic;
  color:#F5EFE6; line-height:1.68; text-align:center; margin-bottom:9mm;
}}
.in-p {{
  font-family:'EB Garamond',serif; font-size:16pt; font-weight:400;
  color:rgba(232,220,196,.85); line-height:1.80; text-align:center;
}}
.in-stats {{ display:flex; margin-top:auto; padding-top:12mm; }}
.in-stat {{
  flex:1; text-align:center; padding:7mm 2mm;
  border:.5px solid rgba(212,175,55,.22);
}}
.in-stat+.in-stat {{ border-left:none; }}
.in-stat-n {{
  font-family:'Cinzel Decorative',serif; font-size:30pt; font-weight:700;
  color:#D4AF37; line-height:1; margin-bottom:3mm;
}}
.in-stat-l {{
  font-family:'Manrope',sans-serif; font-size:10pt; letter-spacing:.12em;
  color:rgba(232,220,196,.45); text-transform:uppercase; line-height:1.6;
}}

/* ═══════════ DAY PAGES ═══════════ */
.day {{ position:relative; }}
.d-bg {{ position:absolute; inset:0; background-size:cover; }}
.d-grad {{
  position:absolute; inset:0;
  /* dark at bottom for card readability, image subtly visible at top */
  background:linear-gradient(to top,
    rgba(26,26,26,0.98)  0%,
    rgba(26,26,26,0.88) 38%,
    rgba(26,26,26,0.68) 65%,
    rgba(26,26,26,0.52) 100%);
}}
.d-cnt {{
  position:absolute; top:0; bottom:0; left:0; right:0;
  padding:10mm 18mm;
  display:flex; flex-direction:column;
  justify-content:center; align-items:stretch;
}}

/* big faded number + gold line */
.d-num-row {{
  display:flex; align-items:center; gap:5mm; margin-bottom:5mm;
}}
.d-num {{
  font-family:'Cinzel',serif; font-weight:700; font-size:96pt;
  line-height:1; color:rgba(212,175,55,0.28); flex-shrink:0;
}}
.d-gold-rule {{ flex:1; height:.5px; background:rgba(212,175,55,0.35); }}

/* date label */
.d-lbl {{
  font-family:'Manrope',sans-serif; font-size:12pt;
  letter-spacing:.18em; color:#D4AF37;
  text-transform:uppercase; margin-bottom:5mm;
}}

/* title variants — swapped per day era */
.d-title {{
  font-weight:700; font-size:50pt; color:#F5EFE6;
  line-height:1.18; margin-bottom:8mm;
  text-transform:uppercase;
}}
.d-title.akhenaton {{ font-family:'Cinzel Decorative',serif; }}
.d-title.greek      {{
  font-family:'Caesar Dressing',cursive;
  font-weight:400; font-size:48pt; letter-spacing:.04em;
}}

/* card — centered with max-width so it floats as a distinct element */
.d-card {{
  background:rgba(26,26,26,0.72);
  border:.5px solid rgba(212,175,55,0.22);
  padding:9mm 8mm;
  max-width:92%; margin-left:auto; margin-right:auto;
}}
.d-body {{
  font-family:'EB Garamond',serif; font-weight:400;
  font-size:22pt; color:rgba(232,220,196,.90);
  line-height:1.72; margin-bottom:8mm;
}}
.d-body-only {{ margin-bottom:0; }}
.d-acts {{ list-style:none; display:flex; flex-direction:column; gap:6mm; }}
.d-acts li {{
  display:flex; align-items:flex-start; gap:4mm;
  font-family:'EB Garamond',serif;
  font-size:21pt; color:rgba(232,220,196,.82); line-height:1.62;
}}
.d-dot {{ color:#D4AF37; flex-shrink:0; font-size:21pt; margin-top:-.5mm; }}
.d-acts li b {{ color:#F5EFE6; font-weight:600; font-family:'Manrope',sans-serif; font-size:15pt; }}

/* branding */
.d-brd {{
  margin-top:8mm;
  font-family:'Cinzel',serif; font-size:7pt;
  letter-spacing:.50em; color:rgba(212,175,55,.22);
  text-transform:uppercase; text-align:center;
}}

/* ═══════════ PRICING ═══════════ */
.pricing {{
  background:#1A1A1A; display:flex; flex-direction:column;
  align-items:center; justify-content:center; padding:0 14mm; position:relative;
}}
.pr-wm {{
  position:absolute; inset:0;
  background:url('{I("d03")}') center / cover no-repeat; opacity:.06;
}}
.pr-cnt {{ position:relative; z-index:1; width:100%; text-align:center; }}
.pr-pre {{
  font-family:'Cinzel',serif; font-size:8pt; letter-spacing:.55em;
  color:#D4AF37; text-transform:uppercase; margin-bottom:11mm;
}}
.pr-amt {{
  font-family:'Cinzel',serif; font-size:50pt; font-weight:700;
  color:#F5EFE6; line-height:1; margin-bottom:4mm;
}}
.pr-usd {{
  font-family:'Manrope',sans-serif; font-size:18pt;
  font-weight:300; color:#E8DCC4; margin-bottom:3mm;
}}
.pr-pp {{
  font-family:'Manrope',sans-serif; font-size:7.5pt; letter-spacing:.35em;
  color:rgba(232,220,196,.40); text-transform:uppercase; margin-bottom:13mm;
}}
.pr-rule {{
  width:50mm; height:.5px;
  background:linear-gradient(to right,transparent,rgba(212,175,55,.7),transparent);
  margin:0 auto 13mm;
}}
.pr-tbl {{ width:100%; border-collapse:collapse; margin-bottom:12mm; }}
.pr-tbl td {{
  padding:6mm 0; border-bottom:.5px solid rgba(212,175,55,.12);
  font-family:'EB Garamond',serif; font-size:16pt;
}}
.pr-tbl td:first-child {{ color:rgba(232,220,196,.65); text-align:left; }}
.pr-tbl td:last-child  {{ color:#F5EFE6; font-weight:600; text-align:right; }}
.pr-note {{
  font-family:'EB Garamond',serif; font-size:14pt;
  color:rgba(212,175,55,.70); line-height:1.75; margin-bottom:11mm;
}}
.pr-box {{
  border:.5px solid rgba(212,175,55,.28); padding:8mm 9mm;
  font-family:'EB Garamond',serif; font-size:15pt;
  color:rgba(232,220,196,.65); line-height:1.75;
}}
.pr-box strong {{ color:#F5EFE6; font-family:'Manrope',sans-serif; font-size:13pt; }}

/* ═══════════ INCLUSIONS ═══════════ */
.inc {{ background:#1A1A1A; padding:16mm 14mm 14mm; display:flex; flex-direction:column; }}
.inc-h {{
  font-family:'Cinzel',serif; font-size:12pt; letter-spacing:.45em;
  color:#D4AF37; text-transform:uppercase; text-align:center; margin-bottom:4mm;
}}
.inc-sub {{
  font-family:'Cinzel Decorative',serif; font-size:30pt; font-weight:700;
  color:#F5EFE6; text-align:center; margin-bottom:6mm;
}}
.inc-rule {{
  width:34mm; height:.5px;
  background:linear-gradient(to right,transparent,rgba(212,175,55,.7),transparent);
  margin:0 auto 12mm;
}}
.inc-col-t {{
  font-family:'Cinzel',serif; font-size:11pt; letter-spacing:.28em;
  color:#D4AF37; text-transform:uppercase;
  padding-bottom:5mm; margin-bottom:7mm;
  border-bottom:.5px solid rgba(212,175,55,.28);
}}
.inc-list {{ list-style:none; display:flex; flex-direction:column; gap:7mm; flex:1; }}
.inc-list li {{
  display:flex; gap:4mm; align-items:flex-start;
  font-family:'EB Garamond',serif; font-size:16pt;
  color:rgba(232,220,196,.75); line-height:1.60;
}}
.it  {{ color:#D4AF37; flex-shrink:0; font-size:16pt; margin-top:.5mm; }}
.ix  {{ color:rgba(180,120,30,.60); flex-shrink:0; font-size:16pt; margin-top:.5mm; line-height:1; }}

/* ═══════════ NOTES ═══════════ */
.notes {{ background:#111; padding:14mm; display:flex; flex-direction:column; }}
.notes-h {{
  font-family:'Cinzel',serif; font-size:12pt; letter-spacing:.45em;
  color:#D4AF37; text-transform:uppercase; text-align:center; margin-bottom:11mm;
}}
.nl {{ list-style:none; display:flex; flex-direction:column; gap:6mm; flex:1; }}
.nl li {{
  padding:6mm 7mm;
  border-left:2px solid rgba(212,175,55,.30);
  background:rgba(212,175,55,.022);
}}
.nl li strong {{
  display:block; margin-bottom:3mm;
  font-family:'Manrope',sans-serif; font-size:13pt;
  font-weight:600; color:#F5EFE6; letter-spacing:.04em;
}}
.nl li p {{
  font-family:'EB Garamond',serif; font-size:14pt;
  color:rgba(232,220,196,.65); line-height:1.72;
}}
.ct {{
  border:.5px solid rgba(212,175,55,.30);
  padding:9mm; text-align:center; margin-top:9mm;
}}
.ct-l {{
  font-family:'Cinzel',serif; font-size:11pt; letter-spacing:.40em;
  color:#D4AF37; text-transform:uppercase; margin-bottom:4.5mm;
}}
.ct-n {{
  font-family:'Cinzel',serif; font-size:30pt; font-weight:700;
  color:#F5EFE6; letter-spacing:.03em; margin-bottom:3mm;
}}
.ct-s {{
  font-family:'Manrope',sans-serif; font-size:10pt;
  letter-spacing:.18em; color:rgba(232,220,196,.35); text-transform:uppercase;
}}

/* ═══════════ CANCELLATION POLICY ═══════════ */
.canc {{ background:#111; padding:14mm 14mm 10mm; display:flex; flex-direction:column; }}
.canc-h {{
  font-family:'Cinzel',serif; font-size:12pt; letter-spacing:.45em;
  color:#D4AF37; text-transform:uppercase; text-align:center; margin-bottom:4mm;
}}
.canc-sub {{
  font-family:'Cinzel Decorative',serif; font-size:26pt; font-weight:700;
  color:#F5EFE6; text-align:center; margin-bottom:3mm;
}}
.canc-rule {{
  width:34mm; height:.5px;
  background:linear-gradient(to right,transparent,rgba(212,175,55,.7),transparent);
  margin:0 auto 9mm;
}}
.canc-note {{
  font-family:'EB Garamond',serif; font-size:14pt;
  color:rgba(232,220,196,.55); line-height:1.68; text-align:center; margin-bottom:10mm;
}}
.canc-tiers {{ display:flex; flex-direction:column; gap:0; flex:1; justify-content:space-evenly; }}
.canc-tier {{
  padding:10mm 10mm;
  border-left:3px solid;
  background:rgba(245,239,230,.022);
}}
.canc-tier.green {{ border-color:rgba(80,180,100,.65); }}
.canc-tier.gold  {{ border-color:rgba(212,175,55,.75); }}
.canc-tier.red   {{ border-color:rgba(200,60,60,.55); }}
.canc-tier-hd {{
  display:flex; align-items:center; gap:3mm; margin-bottom:3.5mm;
}}
.canc-icon {{ font-size:17pt; flex-shrink:0; line-height:1; }}
.canc-icon.green {{ color:rgba(80,200,110,.90); }}
.canc-icon.gold  {{ color:#D4AF37; }}
.canc-icon.red   {{ color:rgba(210,70,70,.85); }}
.canc-window {{
  font-family:'Manrope',sans-serif; font-size:11.5pt; font-weight:600;
  color:#F5EFE6; letter-spacing:.02em;
}}
.canc-refund {{
  font-family:'Cinzel',serif; font-size:20pt; font-weight:700;
  color:rgba(232,220,196,.92); line-height:1.3; margin-bottom:3mm;
}}
.canc-desc {{
  font-family:'EB Garamond',serif; font-size:14pt;
  color:rgba(232,220,196,.52); line-height:1.62;
}}
"""

# ─── Page builders ────────────────────────────────────────────────────────────

def cover():
    return f"""<div class="page">
  <div class="cv-bg"></div><div class="cv-grad"></div>
  <div class="cv-f1"></div><div class="cv-f2"></div>
  <img class="cv-logo-tr" src="{I('logo')}" alt="">
  <div class="cv-mid">
    <div class="cv-mid-rule"><div class="cv-mid-rule-line"></div><div class="cv-mid-diamond"></div><div class="cv-mid-rule-line"></div></div>
    <div class="cv-mid-cities">Alexandria &nbsp;&middot;&nbsp; Cairo &nbsp;&middot;&nbsp; Nile Cruise &nbsp;&middot;&nbsp; Hurghada</div>
    <div class="cv-mid-rule"><div class="cv-mid-rule-line"></div><div class="cv-mid-diamond"></div><div class="cv-mid-rule-line"></div></div>
  </div>
  <div class="cv-cnt">
    <div class="cv-brand">Bidesh &amp; Beyond</div>
    <div class="cv-pre">Presents</div>
    <h1 class="cv-title">EGYPT</h1>
    <div class="cv-sub">The Ultimate Experience</div>
    <div class="cv-rule"></div>
    <div class="cv-dates">Sep 28 &ndash; Oct 08, 2026 &nbsp;&middot;&nbsp; 10 Days</div>
    <div class="cv-host">A curated group journey with Bidhan Bar Vlogs</div>
  </div>
</div>"""


def intro():
    return f"""<div class="page intro">
  <img class="pg-logo" src="{I('logo')}" alt="">
  <div class="in-img">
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
      <p class="in-p">Experience the magic of ancient Egypt with Bidesh and Beyond. On this exclusive 10-day journey curated by Bidhan Bar Vlogs, every detail has been crafted to immerse you in one of history&rsquo;s greatest civilisations &mdash; from the Pyramids of Giza to the temples of Abu Simbel, from a 5-star Nile Cruise to the crystal waters of the Red Sea.</p>
    </div>
    <div class="in-stats">
      <div class="in-stat"><div class="in-stat-n">10</div><div class="in-stat-l">Days of<br>Discovery</div></div>
      <div class="in-stat"><div class="in-stat-n">5</div><div class="in-stat-l">Cities &amp;<br>Destinations</div></div>
      <div class="in-stat"><div class="in-stat-n">1</div><div class="in-stat-l">5-Star<br>Nile Cruise</div></div>
      <div class="in-stat"><div class="in-stat-n" style="font-size:14pt;line-height:1.3">Red<br>Sea</div><div class="in-stat-l" style="margin-top:2mm">Island<br>Excursion</div></div>
    </div>
  </div>
</div>"""


def day_page(num, date_lbl, loc, title, body, acts, img_key, bg_pos, font="akhenaton"):
    acts_html = ""
    for label, text in acts:
        acts_html += f'<li><span class="d-dot">•</span><span><b>{label}:</b> {text}</span></li>\n'
    acts_block = f'<ul class="d-acts">{acts_html}</ul>' if acts else ""
    body_cls = "d-body" if acts else "d-body d-body-only"
    return f"""<div class="page day">
  <div class="d-bg" style="background-image:url('{I(img_key)}');background-position:{bg_pos}"></div>
  <div class="d-grad"></div>
  <img class="pg-logo" src="{I('logo')}" alt="">
  <div class="d-cnt">
    <div class="d-num-row">
      <span class="d-num">{num}</span>
      <div class="d-gold-rule"></div>
    </div>
    <div class="d-lbl">{date_lbl} | {loc}</div>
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
  <img class="pg-logo" src="{I('logo')}" alt="">
  <div class="pr-wm"></div>
  <div class="pr-cnt">
    <div class="pr-pre">Investment</div>
    <div class="pr-amt">&#8377;98,000</div>
    <div class="pr-usd">+ $930 USD</div>
    <div class="pr-pp">Per Person</div>
    <div class="pr-rule"></div>
    <table class="pr-tbl">
      <tr><td>Booking Amount (on confirmation)</td><td>&#8377;40,000</td></tr>
      <tr><td>Second Instalment (60 days prior)</td><td>&#8377;58,000</td></tr>
      <tr><td>Final Payment (30 days prior)</td><td>$930 USD</td></tr>
    </table>
    <p class="pr-note">5% GST and 2% TCS are applicable on the INR amount (&#8377;98,000).<br>TCS is refundable/adjustable through your Income Tax Return (ITR) filing.</p>
    <div class="pr-box">
      <strong>To Reserve Your Place:</strong> A scanned copy of your passport (front &amp; back)
      along with a booking deposit of &#8377;40,000 confirms your seat.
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
  <img class="pg-logo" src="{I('logo')}" alt="">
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
        "Tips &amp; Gratuities for guides, drivers &amp; cruise staff (~$9 USD/day per person, approx. $90 total).",
        "Drinking water &amp; all beverages — alcoholic &amp; non-alcoholic.",
        "Additional cruise bills — Wi-Fi, packaged water, tea, coffee &amp; soft drinks.",
        "Optional Hot Air Balloon Ride over Luxor (~$95 USD per person).",
        "Optional Felucca ride &amp; Red Sea activities — island excursions, snorkeling, banana boat, jet ski, diving &amp; parasailing.",
        "Washroom usage fees en route.",
        "Personal expenses — laundry, phone calls &amp; camera fees.",
        "Anything not explicitly mentioned under Inclusions.",
    ]
    el = "\n".join(f'<li><span class="ix">&ndash;</span>{x}</li>' for x in exc)
    return f"""<div class="page inc">
  <img class="pg-logo" src="{I('logo')}" alt="">
  <div class="inc-h">Tour Package</div>
  <div class="inc-sub">What&rsquo;s Excluded</div>
  <div class="inc-rule"></div>
  <div class="inc-col-t">The following are not covered and are the traveller&rsquo;s responsibility</div>
  <ul class="inc-list">{el}</ul>
</div>"""


def cancellation():
    return f"""<div class="page canc">
  <img class="pg-logo" src="{I('logo')}" alt="">
  <div class="canc-h">Terms &amp; Conditions</div>
  <div class="canc-sub">Cancellation Policy</div>
  <div class="canc-rule"></div>
  <p class="canc-note">We understand that travel plans may sometimes change unexpectedly. To maintain transparency and ensure smooth coordination of flights, hotels, transportation &amp; all arrangements, the following policy applies.</p>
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
      <div class="canc-desc">No refund applicable. Confirmed bookings, flights, hotels &amp; operational arrangements have already been committed on your behalf.</div>
    </div>
  </div>
</div>"""


def notes():
    return f"""<div class="page last notes">
  <img class="pg-logo" src="{I('logo')}" alt="">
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
      <p>Bidesh and Beyond is not liable for changes caused by natural disasters, strikes, political unrest, airline delays, or other events beyond our control. Additional costs arising from such events are the traveller&rsquo;s responsibility.</p>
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
    for row in DAYS:
        num, date_lbl, loc, title, body, acts, img_key, bg_pos, font = row
        pages.append(day_page(num, date_lbl, loc, title, body, acts, img_key, bg_pos, font))
    pages += [pricing(), inclusions(), exclusions(), cancellation(), notes()]
    return f"""<!DOCTYPE html><html lang="en"><head>
<meta charset="utf-8">
<title>Egypt 2026 — Bidesh &amp; Beyond</title>
<style>{CSS}</style>
</head><body>{"".join(pages)}</body></html>"""


async def main():
    Path(TMP).write_text(build(), encoding="utf-8")
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        # 9:16 viewport: 794px wide × 1414px tall
        page = await browser.new_page(viewport={"width": 794, "height": 1414})
        await page.emulate_media(media="print")
        await page.goto(f"file://{TMP}", wait_until="domcontentloaded")
        await page.wait_for_timeout(500)
        await page.pdf(path=OUT, width=W, height=H,
                       landscape=False, print_background=True,
                       margin={"top":"0","right":"0","bottom":"0","left":"0"})
        await browser.close()
        print(f"Done → {OUT}")

if __name__ == "__main__":
    asyncio.run(main())
