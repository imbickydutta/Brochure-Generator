#!/usr/bin/env python3
"""Kenya Safari Brochure — A4 v2 Extended, Naivasha joiner edition.
Client-specific copy for guests skipping Days 01-03 and joining at Lake Naivasha.
The original extended Kenya generator is not modified.
"""
import asyncio, os, re
from pathlib import Path
from PIL import Image as PILImage
from playwright.async_api import async_playwright
import generate_kenya_a4_v2 as v2
import generate_kenya_a4 as a4
import generate_kenya_pdf as g

BASE  = "/Users/bickydutta/Brochure Generator"
OUT   = f"{BASE}/output/kenya/Kenya_A4_v2_Extended_Naivasha_Join.pdf"
TMP   = "/private/tmp/kenya_a4_v2_ext_naivasha_join.html"
CACHE = "/private/tmp/kenya_archive_cache_v2_naivasha_join"

CAPTIONED_DIR = f"{BASE}/images/kenya/archive/Kenya Pictures with captions added"
LOGO          = f"{BASE}/images/kenya/logov3_nobg.png"

# Short metadata shown below each image in the white postcard border
METADATA = {
    "kenya_giraffe_centre.png":         "Nairobi · Giraffe Centre",
    "kenya_safari_fleet.png":           "Nairobi · Safari fleet",
    "kenya_safari_dinner.png":          "Nairobi · Camp dinner",
    "kenya_sundowners_kilimanjaro.png":  "Amboseli · Kilimanjaro at dusk",
    "kenya_amboseli_kimana_gate.png":   "Amboseli NP · Kimana Gate",
    "kenya_bonfire_bush.png":           "Bush camp · Bonfire night",
    "kenya_convoy_amboseli.png":        "Amboseli · Full group",
    "kenya_cycling_hells_gate.png":     "Hell's Gate NP · Cycle trail",
    "kenya_lake_nakuru.png":            "Lake Nakuru NP · Lanet Gate",
    "kenya_golden_hour_mara.png":       "Masai Mara · Sunset drive",
    "kenya_wild_mara_plains.png":       "Masai Mara · Open plains",
    "kenya_lunch_acacia.png":           "Masai Mara · Bush picnic",
    "kenya_sundowners_mara.png":        "Masai Mara · Sundowners",
    "kenya_maasai_warriors.png":        "Masai Mara · Maasai boma",
    "kenya_sekenani_gate.png":          "Masai Mara NR · Sekenani Gate",
}

# Client itinerary: Day 00 remains, then guests join from Lake Naivasha.
# (num, date_label, location, title, body, [(act_label, act_text)…], img_key, bg_pos)
CLIENT_DAYS = [
    ("00", "04 August", "Independent Travel",
     "The Journey Begins",
     "Today marks the start of your independently arranged international travel. Keep your documents ready, rest well, and prepare to join the group journey from tomorrow.",
     [("Documents", "Keep your passport, ETA, insurance, and essential travel papers handy."),
      ("Baggage", "Pack light, comfortable safari wear along with sun protection and personal essentials."),
      ("Tomorrow", "You join the group for the confirmed safari itinerary.")],
     "d00", "center 50%"),

    ("01", "05 August", "Lake Naivasha",
     "Joining the Rift Valley",
     "Today you join the group for the Kenya safari experience from Lake Naivasha, a beautiful lakeside paradise in the Great Rift Valley.",
     [("Airport Arrival", "After clearing immigration, our representative will meet you outside the arrival area."),
      ("Meet-Up", "You will be taken to Mombasa Road, where you meet the rest of the team and join the onward journey."),
      ("Hotel Pick-Up", "If you arrive a day earlier, you will be picked up from your hotel instead."),
      ("Check-in", "Arrive at Lake Naivasha Safari Lodge. Settle in, freshen up, and enjoy a delicious lunch."),
      ("Cycling", "Evening adventure at Hell&rsquo;s Gate National Park &mdash; cycle through dramatic cliffs and volcanic landscapes."),
      ("Overnight", "Lake Naivasha Safari Lodge.")],
     "d04", "center 45%"),

    ("02", "06 August", "Naivasha &rarr; Nakuru &rarr; Masai Mara",
     "Flamingos, Rhinos &amp; the Road to Mara",
     "After breakfast, complete check-out and head to Lake Nakuru National Park &mdash; one of Kenya&rsquo;s most iconic wildlife destinations, set in the heart of the Great Rift Valley.",
     [("Nakuru", "Full-day game drive: Rothschild&rsquo;s giraffes, white &amp; black rhinos, buffaloes, zebras, lions &amp; flamingos."),
      ("Lunch", "Hot lunch served inside the national park, staying immersed in the wilderness."),
      ("Journey", "Continue towards the legendary Masai Mara &mdash; the home of the Great Migration."),
      ("Arrive", "Check in at Masai Mara Safari Lodge. Enjoy dinner surrounded by the endless golden plains."),
      ("Overnight", "Masai Mara.")],
     "d05", "center 40%"),

    ("03", "07 August", "Masai Mara National Reserve",
     "A Day in the Wild",
     "Rise early as the wilderness calls. After breakfast, prepare for an unforgettable day inside one of Africa&rsquo;s greatest wildlife destinations. By 6:00 AM, leave the property for an exhilarating morning game drive.",
     [("Morning", "Early hours are the finest for wildlife viewing &mdash; predators hunt, herds move, the Big Five roam free."),
      ("Bush Picnic", "Beautiful picnic lunch in the heart of Masai Mara &mdash; an unforgettable wilderness memory."),
      ("Afternoon", "Continue exploring: elephants, lions, leopards, cheetahs, giraffes, zebras &amp; wildebeest."),
      ("Evening", "Return to the lodge. Dinner while sharing stories and photographs from your safari moments."),
      ("Overnight", "Masai Mara.")],
     "d06", "center 35%"),

    ("04", "08 August", "Masai Mara National Reserve",
     "The Great Migration",
     "Wake before sunrise because today we chase one of nature&rsquo;s greatest spectacles. Collect packed breakfast from the lodge. Leave by 5:30 AM &mdash; enjoy breakfast inside the Land Cruiser as we travel into the wilderness.",
     [("Mara River", "Witness millions of wildebeest and zebras crossing from Tanzania &mdash; the legendary migration in full force."),
      ("Crocodiles", "Nature&rsquo;s most dramatic survival story: animals battle strong currents as crocodiles wait below."),
      ("Bush Picnic", "Unforgettable picnic lunch surrounded by the landscapes of Masai Mara."),
      ("Sundowner", "Classic African Sundowner &mdash; drinks and snacks watching the golden sunset over the endless savannah."),
      ("Overnight", "Masai Mara.")],
     "d07", "center 50%"),

    ("05", "09 August", "Mara &rarr; Naivasha &rarr; Nairobi",
     "Farewell to the Wild",
     "Your final morning in the African wilderness &mdash; a beautiful closing chapter of culture, nature, and lifelong memories.",
     [("Masai Village", "Visit a traditional Masai village &mdash; explore their culture, traditions &amp; unique bond with the wild."),
      ("Boat Ride", "Boat ride across Lake Naivasha &mdash; hippos, rare bird species, and serene lakeside scenery."),
      ("Walking Safari", "Guided island walk with a forest ranger &mdash; observe wildlife at remarkably close range."),
      ("Departure", "Transfer to Jomo Kenyatta Airport or your hotel if extending your stay. The safari ends &mdash; but Kenya stays with you forever.")],
     "d08", "center 45%"),
]


# Each archive page: (subtitle, inject_after_day, rows)
# Each row: list of (filename, tilt_deg, photo_height_mm [, "centered"])
ARCHIVE_PAGES = [
    ("The Rift Valley", "01", [
        [("kenya_cycling_hells_gate.png",       2.5, 105),
         ("kenya_lake_nakuru.png",             -2.3, 105)],
        [("kenya_bonfire_bush.png",            -2.0,  68),
         ("kenya_golden_hour_mara.png",         1.8, 105)],
    ]),
    ("The Mara Plains", "03", [
        [("kenya_golden_hour_mara.png",         1.8, 105),
         ("kenya_wild_mara_plains.png",         0.9, 105)],
        [("kenya_wild_mara_plains.png",         0.9, 105),
         ("kenya_lunch_acacia.png",            -1.6, 105)],
    ]),
    ("The Mara", "05", [
        [("kenya_sundowners_mara.png",         -1.5,  None),
         ("kenya_maasai_warriors.png",          2.1,  None)],
        [("kenya_sekenani_gate.png",           -0.9, 170, "centered", "top")],
    ]),
]

ARCHIVE_CSS = """
/* ── From Our Archives collage pages ─────────────────────────────── */
.inc-list { gap: 8.55mm !important; }
.inc-list.included-list { gap: 5mm !important; }

.archive-pg {
  background: #0E0905;
  display: flex; flex-direction: column;
  padding: 10mm 12mm 18mm;
  position: relative; overflow: hidden;
}
.arc-glow {
  position: absolute; inset: 0;
  background: radial-gradient(ellipse at 50% 35%, #1C1208 0%, #0A0603 70%);
}
.arc-wm {
  position: absolute; top: 8mm; right: 8mm;
  width: 18mm; height: 18mm; object-fit: contain;
  opacity: 0.22; z-index: 5;
}
.arc-hdr {
  position: relative; z-index: 10; text-align: center;
  margin-bottom: 5mm; padding-bottom: 3mm;
  border-bottom: .5px solid rgba(212,175,55,.28);
  flex-shrink: 0;
}
.arc-eyebrow {
  font-family: 'Cinzel', serif; font-size: 7pt;
  letter-spacing: .50em; color: #D4AF37;
  text-transform: uppercase; margin-bottom: 1.5mm;
}
.arc-subtitle {
  font-family: 'EB Garamond', serif; font-size: 14pt;
  color: rgba(245,239,230,.65); font-style: italic;
}
.arc-grid {
  position: relative; z-index: 10;
  flex: 1; display: flex; flex-direction: column; gap: 5mm;
  overflow: visible;
}
.arc-row {
  display: flex; gap: 5mm;
  justify-content: center; align-items: flex-start;
}
/* Postcard frame — white border on all sides */
.postcard {
  flex: 1;
  background: #FAFAF7;
  padding: 3mm 3mm 2mm;
  box-shadow: 1px 3px 7px rgba(0,0,0,.28);
  position: relative;
  min-width: 0;
}
.postcard.centered {
  flex: 0 0 78%; max-width: 78%;
}
/* Photo fills the postcard inner area */
.pc-inner {
  position: relative; overflow: hidden; line-height: 0;
}
.pc-photo {
  width: 100%; display: block; object-fit: cover;
}
/* Short metadata line below image in white border space */
.pc-meta {
  font-family: 'EB Garamond', serif;
  font-size: 7pt; font-style: italic;
  color: #5A4A30;
  text-align: center;
  padding: 1.5mm 2mm 0.5mm;
  line-height: 1.2;
  letter-spacing: 0.03em;
}
"""


def prep_photos():
    """Resize and cache all archive photos from CAPTIONED_DIR as compressed JPEGs."""
    os.makedirs(CACHE, exist_ok=True)
    paths = {}
    seen = set()
    for _, _, rows in ARCHIVE_PAGES:
        for row in rows:
            for item in row:
                fname = item[0]
                if fname in seen:
                    continue
                seen.add(fname)
                jpg_name = fname.replace(".png", ".jpg")
                dst = f"{CACHE}/{jpg_name}"
                if not os.path.exists(dst):
                    img = PILImage.open(f"{CAPTIONED_DIR}/{fname}").convert("RGB")
                    img.thumbnail((1000, 1000), PILImage.LANCZOS)
                    img.save(dst, "JPEG", quality=85, optimize=True)
                paths[fname] = dst
    return paths


def find_page_end(html, start_pos):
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


def inject_after_day(html, day_num, new_html):
    pattern = re.compile(r'class="d-num[^"]*"[^>]*>\s*' + re.escape(day_num) + r'\s*<')
    m = pattern.search(html)
    if not m:
        print(f"  Warning: day {day_num} not found")
        return html
    page_start = html.rfind('<div class="page', 0, m.start())
    end = find_page_end(html, page_start)
    return html[:end] + new_html + html[end:]


def make_card(item, photo_paths):
    fname, tilt, h_mm = item[0], item[1], item[2]
    centered = len(item) > 3 and item[3] == "centered"
    obj_pos  = item[4] if len(item) > 4 else "center"
    path = photo_paths[fname]
    cls = 'postcard centered' if centered else 'postcard'
    meta = METADATA.get(fname, "")
    meta_html = f'<div class="pc-meta">{meta}</div>' if meta else ""
    if h_mm is None:
        img_style = "width:100%;height:auto;display:block"
    else:
        img_style = f"height:{h_mm}mm;object-position:{obj_pos} center"
    return (
        f'<div class="{cls}" style="transform:rotate({tilt}deg)">'
        f'<div class="pc-inner">'
        f'<img class="pc-photo" src="file://{path}" style="{img_style}" alt="">'
        f'</div>'
        f'{meta_html}'
        f'</div>'
    )


def make_archive_page(subtitle, rows, photo_paths):
    logo_img = f'<img class="arc-wm" src="file://{LOGO}" alt="">'
    rows_html = "".join(
        f'<div class="arc-row">{"".join(make_card(item, photo_paths) for item in row)}</div>'
        for row in rows
    )
    return (
        f'<div class="page archive-pg">'
        f'<div class="arc-glow"></div>'
        f'{logo_img}'
        f'<div class="arc-hdr">'
        f'<div class="arc-eyebrow">From Our Archives</div>'
        f'<div class="arc-subtitle">{subtitle}</div>'
        f'</div>'
        f'<div class="arc-grid">{rows_html}</div>'
        f'</div>'
    )


def client_cover():
    logo_src = g.K('logo') or ""
    logo_img = f'<img class="cv-logo-tr" src="{logo_src}" alt="">' if logo_src else ""
    return f"""<div class="page">
  <div class="cv-bg" style="{g.BG('cover','center 68%')}"></div>
  <div class="cv-grad"></div>
  <div class="cv-f1"></div><div class="cv-f2"></div>
  {logo_img}
  <div class="cv-cnt">
    <div class="cv-brand">Bidesh &amp; Beyond</div>
    <div class="cv-pre">Presents</div>
    <h1 class="cv-title">KENYA</h1>
    <div class="cv-sub">The Great Migration Safari</div>
    <div class="cv-rule"></div>
    <div class="cv-dest">Lake Naivasha &nbsp;&middot;&nbsp; Lake Nakuru &nbsp;&middot;&nbsp; Masai Mara</div>
    <div class="cv-rule"></div>
    <div class="cv-dates">04 Aug &ndash; 09 Aug, 2026 &nbsp;&middot;&nbsp; 6 Days</div>
    <div class="cv-host">A curated group safari with Bidhan Bar Vlogs</div>
  </div>
</div>"""


def client_intro():
    logo_src = g.K('logo') or ""
    logo_img = f'<img class="pg-logo" src="{logo_src}" alt="">' if logo_src else ""
    return f"""<div class="page intro">
  {logo_img}
  <div class="in-img" style="{g.BG('d07','center 40%')}">
    <div class="in-img-ov"></div>
    <div class="in-img-lbl">Kenya &nbsp;&middot;&nbsp; August 2026</div>
  </div>
  <div class="in-body">
    <div>
      <div class="in-orn">
        <div class="in-orn-l"></div><div class="in-orn-d"></div><div class="in-orn-r"></div>
      </div>
      <div class="in-lbl">Into the Heart of Africa</div>
      <p class="in-q">&ldquo;Golden savannahs stretching endlessly towards the horizon, the thunder of hooves across the legendary plains of Masai Mara &mdash; this is Africa in its purest form.&rdquo;</p>
      <p class="in-p">Join Bidhan Bar Vlogs from Lake Naivasha onwards for an unforgettable safari expedition through Kenya&rsquo;s Rift Valley and Masai Mara, where every sunrise promises adventure and every sunset tells a story of the wild.</p>
    </div>
    <div class="in-stats">
      <div class="in-stat"><div class="in-stat-n">6</div><div class="in-stat-l">Days of<br>Safari</div></div>
      <div class="in-stat"><div class="in-stat-n">3</div><div class="in-stat-l">Parks &amp;<br>Reserves</div></div>
      <div class="in-stat"><div class="in-stat-n">Big<br><span style="font-size:18pt">Five</span></div><div class="in-stat-l" style="margin-top:2mm">Wildlife<br>Experience</div></div>
      <div class="in-stat"><div class="in-stat-n" style="font-size:14pt;line-height:1.3">Great<br>Migration</div><div class="in-stat-l" style="margin-top:2mm">Mara River<br>Crossing</div></div>
    </div>
  </div>
</div>"""


def client_pricing():
    logo_src = g.K('logo') or ""
    logo_img = f'<img class="pg-logo" src="{logo_src}" alt="">' if logo_src else ""
    return f"""<div class="page pricing">
  {logo_img}
  <div class="pr-wm" style="{g.BG('d06','center 40%')}"></div>
  <div class="pr-cnt">
    <div class="pr-pg-title">Trip Price &amp; Booking Details</div>
    <div class="pr-pg-rule"></div>
    <div class="pr-sections">
      <div class="pr-sec">
        <div class="pr-sec-lbl">Total Trip Price</div>
        <div class="pr-sec-txt">&#8377;50,000 (Non-Refundable Booking Advance) + $1,880 USD Final Payment</div>
      </div>
      <div class="pr-sec">
        <div class="pr-sec-lbl">Final Payment Deadline</div>
        <div class="pr-sec-txt">Balance amount must be paid 21 days before departure.</div>
      </div>
      <div class="pr-sec">
        <div class="pr-sec-lbl">Payment Structure</div>
        <div class="pr-sec-txt">For booking the seat: &#8377;50,000 (Non-Refundable Booking Advance). Remaining final payment of $1,880 USD to be paid through forex remittance 21 days before the travel journey.</div>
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


def client_inclusions():
    inc = [
        "Airport or hotel pick-up for joining the group, followed by all confirmed inter-lodge transfers.",
        "Luxury accommodation in selected 4&#9733; &amp; 5&#9733; safari lodges and hotels.",
        "Stays in Lake Naivasha and Masai Mara.",
        "Brand-new 4&times;4 Land Cruiser safari vehicles throughout the joined safari route.",
        "Daily breakfast, lunch &amp; dinner as specified in the itinerary.",
        "National park and reserve entrance fees for the joined itinerary.",
        "Professional English-speaking safari driver-guides.",
        "Wilderness picnic lunches in Masai Mara.",
        "Classic African Sundowner experience in Masai Mara.",
        "Kenya ETA tourist visa assistance.",
        "Experienced Bengali trip managers from India throughout the joined journey.",
    ]
    il = "\n".join(f'<li><span class="it">&#10022;</span>{x}</li>' for x in inc)
    logo_src = g.K('logo') or ""
    logo_img = f'<img class="pg-logo" src="{logo_src}" alt="">' if logo_src else ""
    return f"""<div class="page inc">
  {logo_img}
  <div class="inc-h">Safari Package</div>
  <div class="inc-sub">What&rsquo;s Included</div>
  <div class="inc-rule"></div>
  <div class="inc-col-t">All of the following is covered in your package</div>
  <ul class="inc-list included-list">{il}</ul>
</div>"""


def client_exclusions():
    exc = [
        "International flights &mdash; to be arranged independently by the guests.",
        "Any domestic flights not specifically mentioned under inclusions.",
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
    logo_src = g.K('logo') or ""
    logo_img = f'<img class="pg-logo" src="{logo_src}" alt="">' if logo_src else ""
    return f"""<div class="page inc">
  {logo_img}
  <div class="inc-h">Safari Package</div>
  <div class="inc-sub">What&rsquo;s Excluded</div>
  <div class="inc-rule"></div>
  <div class="inc-col-t">The following are not covered and are the traveller&rsquo;s responsibility</div>
  <ul class="inc-list">{el}</ul>
</div>"""


def client_safari_notes():
    logo_src = g.K('logo') or ""
    logo_img = f'<img class="pg-logo" src="{logo_src}" alt="">' if logo_src else ""
    return f"""<div class="page notes">
  {logo_img}
  <div class="notes-h">Safari Experience &mdash; Reality Check</div>
  <ul class="nl">
    <li>
      <strong>Wildlife Sightings Are Never Guaranteed</strong>
      <p>A safari in Kenya is a wildlife expedition into natural habitats, not a controlled show. While Masai Mara and Lake Nakuru are among Africa&rsquo;s finest wildlife areas, animals move freely across vast ecosystems and their behavior is governed by nature alone.</p>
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


def apply_client_overrides():
    g.DAYS = CLIENT_DAYS
    g.cover = client_cover
    g.intro = client_intro
    g.pricing = client_pricing
    g.inclusions = client_inclusions
    g.exclusions = client_exclusions
    g.safari_notes = client_safari_notes


def build():
    apply_client_overrides()
    print("Resizing archive photos…")
    photo_paths = prep_photos()

    print("Building base v2 HTML…")
    html = v2.build()
    html = html.replace("Kenya Safari 2025 &mdash; A4", "Kenya Safari &mdash; Naivasha Join", 1)
    html = html.replace("Kenya Safari 2025", "Kenya Safari 2026")

    html = html.replace("</head>", f"<style>{ARCHIVE_CSS}</style></head>", 1)

    arc_pages = {
        day: make_archive_page(subtitle, rows, photo_paths)
        for subtitle, day, rows in ARCHIVE_PAGES
    }

    for day in ["05", "03", "01"]:
        html = inject_after_day(html, day, arc_pages[day])

    return html


async def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    html = build()
    Path(TMP).write_text(html, encoding="utf-8")
    print("Rendering PDF…")
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page   = await browser.new_page(viewport={"width": 794, "height": 1123})
        await page.emulate_media(media="print")
        await page.goto(f"file://{TMP}", wait_until="domcontentloaded")
        await page.wait_for_timeout(2000)
        await page.pdf(path=OUT, width=a4.W, height=a4.H,
                       landscape=False, print_background=True,
                       margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        await browser.close()
        size = os.path.getsize(OUT)
        print(f"Done → {OUT}  ({size // 1024} KB)")


if __name__ == "__main__":
    asyncio.run(main())
