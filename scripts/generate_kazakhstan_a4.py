"""Kazakhstan winter edition of the Bidesh & Beyond A4 brochure."""

import asyncio
import re
from decimal import Decimal
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote

import fitz
from playwright.async_api import async_playwright

from compress_bali_pdf import compress_pdf
import generate_bali_a4 as bali
import generate_kenya_a4 as a4


BASE = Path(__file__).resolve().parents[1]
CONTENT = BASE / "content"
IMAGES = BASE / "images/Kazakhstan/pages"
HOTEL_IMAGES = BASE / "images/Kazakhstan/hotels"
SIGHT_IMAGES = BASE / "images/Kazakhstan/sights"
OUT = BASE / "output/kazakhstan/Kazakhstan in Winter - Bidesh and Beyond.pdf"
LOGO = (BASE / "images/kenya/logov3_nobg_600.png").as_uri()
QR = (CONTENT / "BideshAndBeyond_Links_QR_With_Logo.png").as_uri()
LINKS = "https://bideshandbeyond.com/links"
PHONE = '<a href="tel:+917001347896">+917001347896</a>'
WHATSAPP = '<a href="https://wa.me/84382154314">+84 38 215 4314</a>'
CANCELLATION_EMAIL = "bideshandbeyond@gmail.com"
BOOKING_INR = Decimal("30000")
BALANCE_USD = Decimal("900")
INDICATIVE_FX = Decimal("94")
GST_RATE = Decimal(".05")
TCS_RATE = Decimal(".02")
TIPS_USD = 40
PHOTO_COMPRESSION = ((1450, 72), (1360, 70), (1320, 68), (1280, 66), (1200, 66))

DAY_LABELS = {
    "01": ("Ishim Waterfront", "Indian Dinner"),
    "02": ("Lake Burabay", "Local Lunch", "Khan Shatyr"),
    "03": ("Baiterek Monument", "Nurzhol Boulevard", "Hazrat Sultan Mosque"),
    "04": ("Panfilov Park", "Arbat Street"),
    "05": ("Lower Kolsai Lake", "Lunch in Saty", "Kaindy Lake"),
    "06": ("Indian Buffet Lunch", "Kok Tobe Hill", "Farewell Dinner"),
    "07": ("Lunch", "Alma-Arasan Gorge", "Airport Transfer"),
}
DAY_POSITIONS = {"01": "39% center", "04": "53% center", "05": "48% center"}

HOTEL_GALLERIES = {
    "Astana": (
        ("astana-full-exterior", "Hotel exterior"),
        ("astana-king", "Premium King Room"),
        ("astana-deluxe", "Deluxe Room"),
        ("astana-dining", "Breakfast room"),
    ),
    "Almaty": (
        ("almaty-residence-exterior", "Full Almaty hotel exterior"),
        ("almaty-residence-king", "Spacious king-bed suite with sitting area"),
        ("almaty-residence-lobby", "Almaty hotel lobby"),
    ),
}

SIGHT_GALLERIES = {
    "02": ("Day 02", "Burabay & Khan Shatyr", (
        ("burabay-blue-bay", "Zhumbaktas at Blue Bay", "center"),
        ("okzhetpes-refined", "Okzhetpes", "center"),
        ("khan-shatyr", "Khan Shatyr · Time permitting", "center"),
    )),
    "03": ("Days 01–03", "Astana Landmarks", (
        ("grand-mosque", "Astana Grand Mosque", "center"),
        ("baiterek-refined", "Baiterek Monument", "center"),
        ("ishim-waterfront", "Ishim Waterfront", "center"),
    )),
    "04": ("Days 04 & 07", "Almaty & Kazakh Traditions", (
        ("ascension-cathedral-refined", "Ascension Cathedral · Panfilov Park", "center"),
        ("arbat-street-refined", "Arbat Street", "center"),
        ("huns-ethnovillage", "Huns Ethnovillage", "center"),
    )),
    "06": ("Days 05–06", "Alpine Lakes & Mountains", (
        ("shymbulak-refined", "Shymbulak", "center"),
        ("kolsai-lakes", "Kolsai Lakes", "center"),
        ("kaindy-lake-refined", "Kaindy Lake", "center"),
    )),
}

PHOTO_CREDITS = (
    ("Kolsai Lakes", "Paliy.M.", "Moldau in Winter.jpg", "4.0"),
    ("Burabay", "N. Kazbekov", "Burabay winter.jpg", "4.0"),
    ("Grand Mosque", "Lucha", "Astana Grand Mosque - main prayer hall.jpg", "4.0"),
    ("Ascension Cathedral", "A. Romanenko", "Ascension Cathedral, Almaty at winter night.jpg", "3.0"),
    ("Kaindy", "MariSimonova", "Снегопад над озером Каинды.jpg", "4.0"),
    ("Shymbulak", "Matti Blume", "Fun park, Shymbulak, Almaty (P1180199) (cropped).jpg", "4.0"),
    ("Alma-Arasan", "Nikolai Bulykin", "Алма-Арасан сверху зимой (6).jpg", "4.0"),
    ("Blue Bay", "Evgeniy Emelyanov", "Зимний Голубой залив. Жумбактас, Окжетпес, Кокшетау. Бурабай.jpg", "4.0"),
    ("Okzhetpes", "Kejurim", "View of the Okzhetpes from Burabay lake in winter.jpg", "4.0"),
    ("Baiterek", "אמר מר", "Baiterek.jpg", "4.0"),
    ("Ascension Cathedral in winter", "Andyrejoices", "Zenkov Cathedral Winter.jpg", "3.0"),
    ("Arbat Street", "Nikolai Bulykin", "Алматы, Жибек Жолы.jpg", "4.0"),
    ("Shymbulak in February", "Kurmanbek", "Shymbulak mountain in February 2024 10.jpg", "4.0"),
)

# The cover, day overlays, gallery and closing sections keep the Bali A4 layout.
WINTER_CSS = """
html, body { background: white; }
:root { --ice: #eaf5fa; --frost: #f8fcfe; --ink: #123546; --blue: #275d76; --line: #99becd; }
a { color: var(--blue); }
.cover, .day { background: var(--ice) !important; }
.cv-grad {
  background: linear-gradient(to bottom, rgba(249,252,255,.83), rgba(249,252,255,.77) 23%,
    rgba(249,252,255,0) 39%, rgba(249,252,255,0) 70%,
    rgba(249,252,255,.69) 80%, rgba(249,252,255,.88) 96%) !important;
}
.cv-f1, .cv-f2, .cv-f1::before, .cv-f1::after { border-color: rgba(39,93,118,.43); }
.cover .cv-cnt { justify-content: space-between; padding: 21mm 14mm 23mm; }
.cover .cv-title { font-size: 60pt !important; letter-spacing: .04em; color: var(--ink); }
.cover .cv-brand, .cover .cv-pre, .cover .cv-sub, .cover .cv-dest,
.cover .cv-dates, .cover .cv-duration { color: var(--ink) !important; text-shadow: none !important; }
.cover .cv-brand { font-size: 17pt !important; font-weight: 700; letter-spacing: .22em !important; }
.cover .cv-pre { font-weight: 600; letter-spacing: .16em !important; }
.cover .cv-sub { font-size: 16pt !important; font-weight: 700; letter-spacing: .08em !important; }
.cover .cv-rule { margin-bottom: 4mm; }
.cover .cv-dates { font-size: 25pt !important; font-weight: 700; letter-spacing: .08em !important; margin-bottom: 2mm; }
.cover .cv-duration { font: 700 15pt/1.35 'Manrope',sans-serif; margin-bottom: 4mm; }
.cover .cv-dest { font-size: 14pt !important; font-weight: 600; letter-spacing: .08em !important; margin: 0; }
.cv-rule, .in-orn-l { background: linear-gradient(to right,transparent,var(--line)) !important; }
.cv-rule { background: linear-gradient(to right,transparent,var(--line),transparent) !important; }
.in-orn-r { background: linear-gradient(to left,transparent,var(--line)) !important; }
.in-orn-d { background: var(--blue) !important; }
.intro, .hotel-pg, .pricing, .inc, .canc, .notes { background: white !important; }
.in-img-ov {
  background: linear-gradient(to bottom, transparent 36%, rgba(255,255,255,.22) 60%,
    rgba(255,255,255,.90) 91%, white 100%) !important;
}
.in-img .in-img-lbl, .in-lbl, .in-stat-n, .ht-eyebrow, .ht-attrs { color: var(--blue) !important; }
.in-img .in-img-lbl { text-shadow: none !important; font-size: 9pt !important; }
.in-stat { border-color: #c8dfe8; background: var(--frost); }
.in-stat-l { color: var(--ink) !important; letter-spacing: .08em; }
.in-lbl { font-size: 15pt !important; letter-spacing: .24em; }
.in-p { color: var(--ink) !important; font-size: 16.5pt !important; }
.in-body { padding-bottom: 13mm !important; }
.day .d-bg { background-color: var(--ice) !important; }
.day .d-cnt { padding: 19mm 16mm 14mm; }
.day .d-num-row { margin-bottom: 2.5mm; }
.day .d-num {
  color: #e5f6ff !important; font-size: 74pt !important;
  text-shadow: 1px 2px 0 #193c4e;
}
.day .d-gold-rule { background: rgba(221,241,251,.65) !important; }
.day .d-lbl {
  font: 500 12pt/1.4 'Manrope', sans-serif !important;
  color: #f4faff !important; background: rgba(18,53,70,.92) !important;
  padding: 1.5mm 3.5mm !important; margin-bottom: 3mm; text-shadow: none !important;
  -webkit-text-stroke: 0 !important; letter-spacing: .05em; max-width: 100%;
}
.day .d-title {
  color: #102f40 !important; margin: 0 0 4mm;
  font-family: 'EB Garamond',serif; font-size: 38pt; font-weight: 600; line-height: 1.14;
  text-shadow: 1px 1px 0 #e9f6fd, -1px 0 0 #e9f6fd; text-wrap: balance;
}
.day-05 .d-title { color: #f7fcff !important; text-shadow: 1px 1px 0 #143748; }
.day .d-card {
  background: rgba(246,252,255,.84) !important;
  border: .5px solid rgba(215,236,245,.88) !important; padding: 4.5mm 7mm 5.5mm;
}
.day .d-body, .day .d-acts li, .day .d-acts li b { color: var(--ink) !important; }
.day .d-acts { gap: 2.5mm; }
.day .d-body, .day .d-acts li { font-size: 17.5pt; line-height: 1.42; }
.day .d-body:not(.d-body-only) { margin-bottom: 3.5mm; }
.day .d-acts li b { font-size: 13.5pt; }
.day .d-dot { color: var(--blue) !important; }
.day .day-note, .day .day-meals {
  font: 15.5pt/1.4 'EB Garamond',serif; color: var(--ink);
  border-top: .5px solid #c2dbe5; padding-top: 2.3mm; margin-top: 3.2mm;
}
.day .day-meals b { font-family: 'Cinzel',serif; font-size: 12.5pt; }
.ht-rule { background: linear-gradient(to right,transparent,var(--line),transparent); }
.hotel-pg .ht-sub { color: var(--ink); font-size: 14.5pt; }
.hotel-pg .ht-attrs { font-size: 11pt; letter-spacing: .1em; }
.hotel-pg img.ht-hero, .hotel-pg img.ht-img { object-position: center; }
.hotel-pg img.ht-hero { object-fit: contain; background: var(--frost); }
.astana-hotel, .sights { padding: 10mm 12mm 13mm; }
.astana-hotel .ht-eyebrow, .sights .ht-eyebrow {
  font: 700 10.5pt/1.35 'Manrope',sans-serif; text-align: left;
  letter-spacing: .11em; color: var(--blue); margin-bottom: 2.5mm;
}
.astana-hotel .ht-title, .sights .ht-title {
  font: 600 32pt/1.08 'EB Garamond',serif; text-align: left;
  letter-spacing: 0; margin-bottom: 5mm; color: var(--ink);
}
.astana-hotel .ht-rule, .sights .ht-rule { display: none; }
.astana-hotel .ht-sub {
  font: 400 15.5pt/1.36 'EB Garamond',serif; text-align: left;
  margin-bottom: 5mm; max-width: 164mm;
}
.astana-hotel .ht-gallery {
  display: grid; grid-template-columns: minmax(0,1.8fr) minmax(0,1fr); gap: 3mm;
  margin-bottom: 3mm;
}
.astana-hotel .ht-gallery figure, .sights .ht-gallery figure { margin: 0; min-width: 0; }
.astana-hotel .ht-hero { height: 135mm; margin: 0; }
.astana-hotel .ht-row {
  display: grid; grid-template-rows: repeat(2,minmax(0,1fr)); height: 144mm; margin: 0;
}
.astana-hotel .ht-row figure { display: flex; flex-direction: column; min-height: 0; }
.astana-hotel .ht-img { width: 100%; height: 0; flex: 1; }
.astana-hotel .ht-gallery > figure:last-child { grid-column: 1 / -1; }
.astana-hotel .ht-wide { display: block; width: 100%; height: 53mm; object-fit: cover; }
.astana-hotel .ht-attrs {
  margin-top: 1.5mm; font: 700 10.5pt/1.35 'Manrope',sans-serif;
  text-transform: none; text-align: left; letter-spacing: .02em; color: var(--blue);
}
.almaty-hotel .ht-img:first-child { flex: 1.25; }
.sights .ht-gallery .ht-hero { object-fit: cover; height: 123mm; margin: 0; }
.sights .ht-row { margin-top: 3mm; }
.sights .ht-row figure { flex: 1; }
.sights .ht-gallery .ht-img { width: 100%; height: 93mm; }
.gallery-caption {
  padding: 1.7mm 2.7mm; background: #eef6fa; color: var(--ink);
  border-bottom: .5px solid #c2d9e4; font: 700 12pt/1.35 'Manrope',sans-serif;
}
.pricing { justify-content: flex-start !important; padding-top: 15mm !important; }
.pricing .pr-cnt { text-align: center; }
.pr-pg-title { margin-bottom: 3mm; }
.pr-sec { padding: 4.5mm 0; }
.pr-breakdown { width: 100%; border-collapse: collapse; color: var(--ink);
                font: 16.5pt/1.5 'EB Garamond',serif; text-align: left; }
.pr-breakdown :is(th,td) { padding: 0.7mm 1mm; }
.pr-breakdown th { font-weight: 400; }
.pr-breakdown td { text-align: right; white-space: nowrap; }
.pr-breakdown tr:last-child { border-top: .5px solid var(--line); font-size: 18pt; }
.pr-breakdown tr:last-child :is(th,td) { font-weight: 700; }
.pricing .pr-sec-note { color: var(--blue); font-size: 13pt; }
.pr-sec-lbl, .inc-h, .canc-h, .notes-h, .nl li strong, .ct-l { color: var(--blue) !important; }
.pr-pg-title, .inc-sub, .canc-sub, .ct-n { color: var(--ink) !important; }
.pr-sec-txt, .inc-list li, .nl li p, .canc-note { color: var(--ink) !important; }
.inc-list { flex: 0; gap: 6mm !important; }
.inc-list li { font-size: 17pt !important; }
.inc-col-t { color: var(--blue) !important; }
.inc-list .it, .inc-list .ix { color: var(--blue) !important; }
.terms-table {
  border-collapse: collapse; width: 100%; margin-top: 2mm;
  color: var(--ink); font: 16pt/1.45 'EB Garamond',serif;
}
.terms-table th, .terms-table td { padding: 4.5mm; border-bottom: .5px solid #c8dfe8; text-align: left; }
.terms-table thead { background: var(--blue); color: white; font: 11pt 'Cinzel',serif; }
.terms-table tbody tr:nth-child(odd) { background: var(--ice); }
.terms-table tbody td:first-child { width: 42%; font-weight: 700; }
.terms-table tbody td:not(:first-child) { width: 29%; }
.terms-policy { margin-top: 6mm; color: var(--ink); }
.terms-policy h3 { font: 700 11pt 'Cinzel',serif; letter-spacing: .12em; color: var(--blue); }
.terms-policy ul { list-style: none; display: grid; grid-template-columns: 1fr 1fr; gap: 3mm 6mm;
                   margin: 3mm 0 0; font: 15pt/1.45 'EB Garamond',serif; }
.terms-contact { border-top: .5px solid var(--line); margin-top: 6mm; padding-top: 4mm;
                  font: 17pt/1.4 'EB Garamond',serif; color: var(--ink); }
.terms-contact a { font-weight: 700; }
.notes { padding-bottom: 13mm !important; }
.notes .nl { justify-content: flex-start !important; flex: 0 !important; }
.notes .nl li { margin-bottom: 3mm; border-left-color: var(--line) !important; }
.notes .ct { display: flex; align-items: center; justify-content: center; gap: 6mm; padding: 4mm; }
.ct .ct-n { font-size: 16pt; }
.ct .ct-phone { font: 600 13pt/1.6 'Manrope',sans-serif; color: var(--ink); }
.ct-phone span { font-size: 10.5pt; font-weight: 400; }
.pr-contact span { font-size: 14pt; }
.booking-qr { width: 34mm; height: 34mm; display: block; }
.v2-footer { background: #143a4d; border-top-color: var(--line); gap: 3mm; padding: 0 8mm; }
.v2-ft-brand, .v2-ft-dest, .v2-ft-phones, .v2-ft-phones a { color: #edf7fb; white-space: nowrap; }
.v2-ft-brand { font-size: 7.5pt; letter-spacing: .09em; }
.v2-ft-dest { font-size: 7.5pt; letter-spacing: .07em; }
.v2-ft-phones { font-size: 8.5pt; letter-spacing: 0; gap: 1.7mm; }
"""


def image(name):
    path = IMAGES / f"{name}.jpg"
    if not path.is_file():
        raise FileNotFoundError(path)
    return path.as_uri()


def logo(css_class="pg-logo"):
    return f'<img class="{css_class}" src="{LOGO}" alt="">'


def info_logos():
    return logo() + logo("logo-wm")


def load_copy():
    copy = (CONTENT / "kazakhstan_brochure_copy.md").read_text(encoding="utf-8")
    _, *body = re.split(r"^## ", copy.strip(), flags=re.M)
    sections = {}
    for section in body:
        heading, text = section.split("\n", 1)
        sections[heading] = text.strip().split("\n\n")
    return sections


def bullets(block):
    return [line.removeprefix("- ") for line in block.splitlines()]


def cover():
    return f'''<div class="page cover">
  <div class="cv-bg" style="background:url('{image("cover")}') center center / cover no-repeat"></div>
  <div class="cv-grad"></div>
  <div class="cv-f1"></div><div class="cv-f2"></div>
  {logo("cv-logo-tr")}
  <div class="cv-cnt">
    <div class="cv-heading">
      <div class="cv-brand">Bidesh &amp; Beyond</div>
      <div class="cv-pre">Group Tour 2027</div>
      <h1 class="cv-title">Kazakhstan</h1>
      <div class="cv-sub">Winter Across the Steppe &amp; Mountains</div>
    </div>
    <div class="cv-details">
      <div class="cv-rule"></div>
      <div class="cv-dates">24–30 January 2027</div>
      <div class="cv-duration">6 nights · 7 days</div>
      <div class="cv-dest">Astana &nbsp;·&nbsp; Burabay &nbsp;·&nbsp; Almaty &nbsp;·&nbsp; Kolsai &amp; Kaindy</div>
    </div>
  </div>
</div>'''


def intro(blocks):
    stats = (("7", "Days of<br>Adventure"), ("2", "Cities<br>Astana &amp; Almaty"),
             ("6", "Hotel<br>Nights"), ("3,200 m", "Shymbulak<br>Talgar Pass"))
    stat_html = "".join(
        f'<div class="in-stat"><div class="in-stat-n">{number}</div><div class="in-stat-l">{caption}</div></div>'
        for number, caption in stats
    )
    return f'''<div class="page intro">
  {logo()}
  <div class="in-img" style="background:url('{image("intro")}') center 40% / cover no-repeat">
    <div class="in-img-ov"></div>
    <div class="in-img-lbl">Kazakhstan &nbsp;·&nbsp; January 2027</div>
  </div>
  <div class="in-body">
    <div>
      <div class="in-orn"><div class="in-orn-l"></div><div class="in-orn-d"></div><div class="in-orn-r"></div></div>
      <div class="in-lbl">From the Capital to the Mountains</div>
      <p class="in-q">“Snowbound lakes, mountain skylines and two extraordinary cities.”</p>
      <p class="in-p">{escape(blocks[0])}</p>
    </div>
    <div class="in-stats">{stat_html}</div>
  </div>
</div>'''


def day_page(heading, blocks):
    number, title = heading.removeprefix("Day ").split(" · ", 1)
    date, location = blocks[0].split(" · ", 1)
    body = blocks[1]
    activities = []
    extras = ""
    if number != "00":
        activity_block, *notes, details = blocks[2:]
        activities = [(escape(label), escape(text))
                      for label, text in zip(DAY_LABELS[number], bullets(activity_block))]
        meals, overnight = [line.split(" · ", 1)[1].strip() for line in details.splitlines()]
        extras = "".join(f'<p class="day-note">{escape(note)}</p>' for note in notes)
        extras += (f'<p class="day-meals"><b>Meals</b> &nbsp;{escape(meals)}<br>'
                   f'<b>Overnight</b> &nbsp;{escape(overnight)}</p>')
        date += " 2027"
    key = f"d{number}"
    short_date = (date.partition(", ")[2] or date).replace("January", "Jan")
    page = bali.day_page(number, escape(short_date), escape(location), escape(title), escape(body),
                         activities, key, DAY_POSITIONS.get(number, "center center"))
    page = page.replace('class="page day"', f'class="page day day-{number}"', 1)
    page = page.replace(bali.I(key), image(key)).replace(f"file://{bali.LOGO}", LOGO)
    page = page.replace('  <div class="d-grad"></div>\n', "")
    if extras:
        page = page.replace('    </div>\n    <div class="d-brd">', f'{extras}\n    </div>\n    <div class="d-brd">')
    return re.sub(r'    <div class="d-brd">.*?</div>\n', "", page, count=1)


def gallery_page(eyebrow, title, panels, *, description="", metadata="", css_class=""):
    introduction = f'<div class="ht-sub">{escape(description)}</div>' if description else ""
    footer = f'<div class="ht-attrs">{escape(metadata)}</div>' if metadata else ""
    return f'''<div class="page hotel-pg {css_class}">
  {logo("ht-logo")}
  <div class="ht-eyebrow">{escape(eyebrow)}</div>
  <div class="ht-rule"></div>
  <h2 class="ht-title">{escape(title)}</h2>
  {introduction}
  <div class="ht-gallery">
    {panels[0]}
    <div class="ht-row">{panels[1]}{panels[2]}</div>
    {"".join(panels[3:])}
  </div>
  {footer}
</div>'''


def hotel_page(city, blocks):
    metadata, *description = blocks
    tiles = zip(("ht-hero", "ht-img", "ht-img", "ht-wide"), HOTEL_GALLERIES[city])
    if city == "Astana":
        panels = [
            gallery_photo(HOTEL_IMAGES, name, caption, kind, "center 60%" if kind == "ht-wide" else "center")
            for kind, (name, caption) in tiles
        ]
    else:
        panels = [
            f'<img class="{kind}" src="{(HOTEL_IMAGES / (name + ".jpg")).as_uri()}" alt="{escape(alt)}">'
            for kind, (name, alt) in tiles
        ]
    return gallery_page(f"Your Stay · {city}", f"Three Nights in {city}", panels,
                        description=" ".join(description), metadata=metadata, css_class=f"{city.lower()}-hotel")


def gallery_photo(directory, name, caption, kind, position="center"):
    return (
        f'<figure><img class="{kind}" src="{(directory / (name + ".jpg")).as_uri()}" '
        f'alt="{escape(caption)}" style="object-position:{position}">'
        f'<figcaption class="gallery-caption">{escape(caption)}</figcaption></figure>'
    )


def sightseeing_page(eyebrow, title, photos):
    panels = [
        gallery_photo(SIGHT_IMAGES, name, caption, kind, position)
        for kind, (name, caption, position) in zip(("ht-hero", "ht-img", "ht-img"), photos)
    ]
    return gallery_page(f"Sightseeing · {eyebrow}", title, panels, css_class="sights")


def rupees(amount):
    whole, fraction = f"{amount:.2f}".split(".")
    if len(whole) > 3:
        prefix = re.sub(r"(?<=\d)(?=(?:\d{2})+$)", ",", whole[:-3])
        whole = f"{prefix},{whole[-3:]}"
    return f"₹{whole}" if fraction == "00" else f"₹{whole}.{fraction}"


def booking(blocks):
    base = BOOKING_INR + BALANCE_USD * INDICATIVE_FX
    gst = (base * GST_RATE).quantize(Decimal("0.01"))
    tcs = ((base + gst) * TCS_RATE).quantize(Decimal("0.01"))
    amounts = (
        ("Tour package", base),
        ("5% GST", gst),
        ("2% TCS on the GST-inclusive package value", tcs),
        ("Estimated total per person", base + gst + tcs),
    )
    rows = "".join(f'<tr><th scope="row">{label}</th><td>{rupees(amount)}</td></tr>'
                   for label, amount in amounts)
    return f'''<div class="page pricing">
  {info_logos()}
  <div class="pr-cnt">
    <h2 class="pr-pg-title">Booking &amp; Pricing</h2>
    <div class="pr-pg-rule"></div>
    <div class="pr-sections">
      <div class="pr-sec">
        <div class="pr-sec-lbl">Step 1 · Booking Confirmation</div>
        <div class="pr-sec-txt">{rupees(BOOKING_INR)} per person at booking</div>
        <div class="pr-sec-note">The booking advance is non-refundable.</div>
      </div>
      <div class="pr-sec">
        <div class="pr-sec-lbl">Step 2 · Final Payment</div>
        <div class="pr-sec-txt">USD {BALANCE_USD} per person plus applicable GST and TCS in INR</div>
        <div class="pr-sec-note">Due 45 days before the 24 January 2027 tour start.</div>
      </div>
      <div class="pr-sec">
        <div class="pr-sec-lbl">Approximate Breakdown</div>
        <table class="pr-breakdown"><tbody>{rows}</tbody></table>
        <div class="pr-sec-note">Illustrative conversion at {rupees(INDICATIVE_FX)} per USD. The INR equivalent depends on the exchange rate at payment.</div>
      </div>
      <div class="pr-sec">
        <div class="pr-sec-lbl">Tips &amp; Gratuities</div>
        <div class="pr-sec-txt">USD {TIPS_USD} per person</div>
        <div class="pr-sec-note">Payable separately during the tour.</div>
      </div>
      <div class="pr-sec">
        <div class="pr-sec-lbl">To Book</div>
        <div class="pr-sec-note">{escape(blocks[0])}</div>
        <div class="pr-sec-txt pr-contact">
          {PHONE}<br>{WHATSAPP} <span>(WhatsApp messages and calls)</span>
        </div>
      </div>
    </div>
  </div>
</div>'''


def package_page(title, subtitle, items, symbol, marker):
    lines = "".join(f'<li><span class="{marker}">{symbol}</span><span>{escape(item)}</span></li>'
                    for item in items)
    return f'''<div class="page inc">
  {info_logos()}
  <div class="inc-h">Tour Package</div>
  <h2 class="inc-sub">{escape(title)}</h2>
  <div class="inc-rule"></div>
  <div class="inc-col-t">{escape(subtitle)}</div>
  <ul class="inc-list">{lines}</ul>
</div>'''


def cancellation(blocks):
    rows = []
    for item in bullets(blocks[1]):
        window, advance, balance = item.split(" · ")
        rows.append(f'<tr><td>{escape(window)}</td><td>{escape(advance)}</td><td>{escape(balance)}</td></tr>')
    provisions = []
    for item in bullets(blocks[2]):
        label, detail = item.split(" · ", 1)
        provisions.append(f'<li><strong>{escape(label)}</strong> · {escape(detail)}</li>')
    email = f'<a href="mailto:{CANCELLATION_EMAIL}">{CANCELLATION_EMAIL}</a>'
    instruction = escape(blocks[3]).replace(CANCELLATION_EMAIL, email)
    return f'''<div class="page canc">
  {info_logos()}
  <div class="canc-h">Terms &amp; Conditions</div>
  <h2 class="canc-sub">Cancellation &amp; Refund Policy</h2>
  <div class="canc-rule"></div>
  <p class="canc-note">{escape(blocks[0])}</p>
  <table class="terms-table">
    <thead><tr><th>Cancellation Window</th><th>{rupees(BOOKING_INR)} Advance</th><th>USD {BALANCE_USD} Balance</th></tr></thead>
    <tbody>{"".join(rows)}</tbody>
  </table>
  <section class="terms-policy"><h3>Other Provisions</h3><ul>{"".join(provisions)}</ul></section>
  <p class="terms-contact">{instruction}</p>
</div>'''


def save_photo_attributions(path):
    credits = ["Image sources for the Kazakhstan winter brochure. Sightseeing gallery photographs "
               "were cropped and resized, and some were adapted with ChatGPT. Adapted images "
               "retain the source licences below."]
    for place, author, filename, version in PHOTO_CREDITS:
        source = "https://commons.wikimedia.org/wiki/File:" + quote(filename.replace(" ", "_"))
        licence = f"https://creativecommons.org/licenses/by-sa/{version}/"
        credits.append(f"{place} | {author} | {source} | CC BY-SA {version} | {licence}")
    credits.append("Ishim River | Radis B, Pexels | https://www.pexels.com/photo/31322614/")
    credits.extend((
        "Astana Grand Mosque exterior | Air Astana | https://assets-eu-01.kc-usercontent.com/d5eab2ce-d0cf-0106-dfb7-ff2154f01a04/76d48201-a710-4d6d-b23b-1cd8493bab60/astana%202.png",
        "Khan Shatyr | Dauren Nabijan | CC0 | https://commons.wikimedia.org/wiki/File:Khan-Shatyr_shopping_mall.jpg",
        "Huns Ethnovillage | Tengrinews | https://en.tengrinews.kz/guide-map_object/57/",
        "Kaindy Lake reference | Jonas Satkauskas | Attribution required | https://commons.wikimedia.org/wiki/File:Kaindy_lake_south-east_Kazakhstan.jpg",
        "Astana hotel exterior | https://avatars.mds.yandex.net/get-altay/18748915/2a0000019e0828e38e041bcb739cbf5b7a90/orig",
        "Astana hotel breakfast room | https://images.bwhhotels.com/is/image/BWHPROD/30104873?wid=1800&qlt=95&fmt=jpg",
        "Almaty hotel exterior | https://images.trvl-media.com/lodging/125000000/124560000/124552300/124552229/c83fb00b.jpg",
        "Almaty king suite | https://images.trvl-media.com/lodging/125000000/124560000/124552300/124552229/e9fb92ed.jpg",
        "Almaty hotel lobby | https://mildom-residence.mildomhotel.com/img/53564cb4872411d7.webp",
    ))
    with fitz.open(path) as document:
        document.set_metadata({**document.metadata, "subject": "\n".join(credits)})
        document.saveIncr()


def notes(blocks):
    labels = ("Accessible sightseeing", "Winter itinerary flexibility", "Extreme cold in January", "Booking your flights")
    items = "".join(f"<li><strong>{escape(label)}</strong><p>{escape(body)}</p></li>"
                    for label, body in zip(labels, blocks))
    return f'''<div class="page last notes">
  {info_logos()}
  <h2 class="notes-h">Important Information</h2>
  <ul class="nl">{items}</ul>
  <div class="ct">
    <a href="{LINKS}"><img class="booking-qr" src="{QR}" alt="Scan for Bidesh and Beyond links"></a>
    <div><div class="ct-l">Bookings &amp; Enquiries</div>
    <div class="ct-phone">{PHONE}<br>{WHATSAPP} <span>(WhatsApp messages and calls)</span></div>
    <div class="ct-n"><a href="{LINKS}">bideshandbeyond.com/links</a></div></div>
  </div>
</div>'''


def styles():
    fonts = (BASE / "fonts/fonts.css").read_text(encoding="utf-8")
    base = re.sub(r"@import url\([^;]+;", lambda _: fonts, a4.CSS, count=1)
    base = base.replace("background-position:center 40% !important;", "")
    return (
        (base + bali.EXTRA_CSS)
        .replace("file:///Users/bickydutta/Brochure Generator", BASE.as_uri())
        + WINTER_CSS
    )


def build():
    copy = load_copy()
    days = {heading[4:6]: (heading, blocks) for heading, blocks in copy.items()
            if heading.startswith("Day ")}
    pages = [cover(), intro(copy["From the capital to the mountains"])]
    for number, itinerary in days.items():
        pages.append(day_page(*itinerary))
        if number in SIGHT_GALLERIES:
            pages.append(sightseeing_page(*SIGHT_GALLERIES[number]))
        if number == "00":
            pages.append(hotel_page("Astana", copy["Your stay in Astana"]))
        elif number == "03":
            pages.append(hotel_page("Almaty", copy["Your stay in Almaty"]))
    pages += [
        booking(copy["Booking enquiries"]),
        package_page("What’s Included", "Planned services for the 24–30 January departure",
                     bullets(copy["What the journey includes"][0]), "✦", "it"),
        package_page("What’s Excluded", "The following are the traveller’s own responsibility",
                     bullets(copy["What’s excluded"][0]), "–", "ix"),
        cancellation(copy["Cancellation & refund terms"]), notes(copy["Winter travel notes"]),
    ]
    footer = (bali.FOOTER
              .replace("Bali &amp; Nusa Penida &nbsp;&middot;&nbsp; Oct &ndash; Nov 2026",
                       "Kazakhstan &nbsp;&middot;&nbsp; Jan 2027")
              .replace("+91 7001347896", f'{PHONE}<span>·</span><span>{WHATSAPP} (WhatsApp)</span>'))
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<title>Kazakhstan in Winter — Bidesh &amp; Beyond</title>'
            f"<style>{styles()}</style></head><body>{footer}{''.join(pages)}</body></html>")


async def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="kazakhstan_brochure_", dir=OUT.parent) as tmp:
        html = Path(tmp) / "kazakhstan_a4.html"
        pdf = Path(tmp) / OUT.name
        html.write_text(build(), encoding="utf-8")
        async with async_playwright() as playwright:
            await render(playwright.chromium, html, pdf)
        save_photo_attributions(pdf)
        compress_pdf(pdf, PHOTO_COMPRESSION, jpeg_only=True, subsampling=2)
        pdf.replace(OUT)
    print(OUT)


async def render(chromium, html, pdf):
    channel = None if Path(chromium.executable_path).exists() else "chrome"
    browser = await chromium.launch(channel=channel)
    page = await browser.new_page(viewport={"width": 794, "height": 1123})
    await page.emulate_media(media="print")
    await page.goto(html.as_uri(), wait_until="networkidle")
    await page.evaluate("document.fonts.ready")
    broken = await page.locator("img").evaluate_all(
        "images => images.filter(i => !i.complete || !i.naturalWidth).map(i => i.src)"
    )
    if broken:
        raise RuntimeError(f"Missing images: {broken}")
    overflow = await page.locator(".page").evaluate_all("""pages => pages.flatMap((page, i) => {
        const limit = page.getBoundingClientRect().bottom - 9 * 96 / 25.4;
        return Array.from(page.querySelectorAll(
            '.cv-details,.in-stats,.d-card,.ht-attrs,.gallery-caption,.pr-cnt,.inc-list,.terms-contact,.notes .ct'
        )).filter(el => el.getBoundingClientRect().bottom > limit)
          .map(el => `page ${i + 1}: ${el.className}`);
    })""")
    if overflow:
        raise RuntimeError(f"Content overlaps the footer: {', '.join(overflow)}")
    await page.pdf(path=str(pdf), width=a4.W, height=a4.H, print_background=True)
    await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
