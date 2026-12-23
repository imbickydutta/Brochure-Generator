"""April 2–10, 2027 copy of the Vietnam Puja group itinerary."""
import asyncio
from datetime import date, timedelta
from decimal import Decimal
from html import escape
from pathlib import Path
import re
import tempfile

from PIL import Image
from pillow_heif import register_heif_opener
from playwright.async_api import async_playwright
import generate_vietnam_puja_special_a4 as source

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "output/vietnam/Vietnam - Bidesh and Beyond - April 2027.pdf"
START_DATE = date(2027, 4, 2)
PRIMARY = "+91 7001347896"
CANCELLATION_EMAIL = "bideshandbeyond@gmail.com"
# Read the established Vietnam contact directly from the original generator.
SECONDARY = re.search(r"\+84[\d ]+", source.va4.FOOTER).group().strip()
CACHE = Path(tempfile.gettempdir()) / "vietnam_mar2027_archive"
EDITED_PHOTOS = BASE / "images/vietnam/archive/processed_group_photos"
STAY_PHOTOS = BASE / "images/vietnam/stays"
LOGO = (BASE / "images/kenya/logov3_nobg_600.png").as_uri()
PHOTO_REPLACEMENTS = {
    "IMG_1464.JPG": ("golden_bridge_before_day05_natural.png", "Golden Bridge · Stone hands"),
    "IMG_0299.JPG": ("golden_bridge_group.png", "Golden Bridge · The group"),
    "IMG_1501.HEIC": ("hoi_an_group.png", "Hoi An · The full group"),
    "IMG_1188.JPG": ("marble_mountains_group.png", "Marble Mountains · The group"),
    "IMG_1422.JPG": ("sun_world_group.png", "Ba Na Hills · Sun World"),
}

STAYS = {
    "01": ("Da Nang by the Sea", 2, (
        ("danang-exterior", "Beachfront hotel at dusk", "center 28%"),
        ("danang-room", "My Khe Beach from the window", "54% center"),
        ("danang-pool", "Infinity pool overlooking the sea", "37% center"),
    )),
    "03": ("A Night in Ba Na Hills", 1, (
        ("bana-exterior", "The hilltop French Village from above", "center"),
        ("bana-room", "Wood accents and soft window light", "center"),
        ("bana-lounge", "Stone-walled lounge", "center"),
    )),
    "04": ("Hanoi · First Stay", 2, (
        ("hanoi-first-exterior", "Curved balconies above Tong Dan Street", "center"),
        ("hanoi-first-room", "Tall windows and warm wood tones", "center"),
        ("hanoi-first-lobby", "Blue armchairs by reception", "42% center"),
    )),
    "06": ("Overnight on Ha Long Bay", 1, (
        ("cruise-exterior", "The ship among limestone islands", "center"),
        ("cruise-cabin", "Limestone views from the cabin", "43% center"),
        ("cruise-deck", "Sun loungers with a bay view", "center"),
    )),
    "07": ("Hanoi · Final Night", 1, (
        ("hanoi-final-exterior", "The tower lit up after dark", "center top"),
        ("hanoi-final-room", "Soft lighting and wood panelling", "center"),
        ("hanoi-final-lobby", "Gold accents in the lobby", "center"),
    )),
}

STAY_CSS = """
.stay-pg {
  background: #1a6549; color: #f5efe6; padding: 10mm 12mm 12mm;
  position: relative; overflow: hidden;
}
.stay-pg .pg-logo { top: 9mm; right: 12mm; }
.stay-label {
  color: #f4d35e; font: 700 10.5pt/1.3 Manrope, sans-serif;
  letter-spacing: .11em; text-transform: uppercase; margin: 0 0 1.5mm;
}
.stay-title {
  color: #fff9ed; font: 600 32pt/1.06 'EB Garamond', serif; margin: 0 0 1.6mm;
}
.stay-dates { font: 600 11pt/1.35 Manrope, sans-serif; margin: 0 0 4.5mm; }
.stay-gallery { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 3mm; }
.stay-gallery figure { margin: 0; min-width: 0; }
.stay-gallery figure:first-child { grid-column: 1 / -1; }
.stay-gallery img { display: block; width: 100%; height: 88mm; object-fit: cover; }
.stay-gallery figure:first-child img { height: 119mm; }
.stay-pg[data-day="06"] .stay-gallery img { height: 98mm; }
.stay-pg[data-day="06"] .stay-gallery figure:first-child img { height: 109mm; }
.stay-gallery figcaption {
  color: #fff9ed; background: #103e30; border-bottom: .5px solid rgba(244,211,94,.45);
  padding: 1.7mm 2.7mm; font: 700 12pt/1.35 Manrope, sans-serif;
}
"""

CANCELLATION_CSS = """
.refund-pg { padding: 11mm 13mm 13mm; color: #f5efe6; }
.refund-pg .logo-wm { opacity: .05; }
.refund-pg .canc-note { color: #f5efe6; text-align: left; line-height: 1.43; margin: 0 0 4mm; }
.refund-pg .canc-rule { margin-bottom: 5mm; }
.refund-table {
  width: 100%; border-collapse: collapse; color: #f5efe6;
  font: 16pt/1.38 'EB Garamond', serif;
}
.refund-table th, .refund-table td { text-align: left; vertical-align: top; padding: 3.6mm 4mm; }
.refund-table thead { background: #103e30; color: #f4d35e; font: 700 11pt/1.35 Manrope, sans-serif; }
.refund-table thead th:first-child { width: 37%; }
.refund-table thead th:nth-child(2) { width: 27%; }
.refund-table tbody tr { background: #245d49; border-bottom: .6px solid rgba(244,211,94,.32); }
.refund-table tbody tr:nth-child(even) { background: #1d503e; }
.refund-table tbody th { font-weight: 700; }
.refund-table td strong { display: block; margin-bottom: 1mm; }
.refund-table tbody span { display: block; font-size: 14pt; font-weight: 400; }
.refund-extra, .refund-contact { margin-top: 5mm; padding-top: 4mm; border-top: .5px solid rgba(244,211,94,.55); }
.refund-extra h3, .refund-contact h3 {
  color: #f4d35e; font: 700 11pt/1.35 Manrope, sans-serif;
  letter-spacing: .11em; text-transform: uppercase; margin: 0 0 3mm;
}
.refund-extra dl { display: grid; grid-template-columns: 1fr 1fr; gap: 4mm 8mm; margin: 0; }
.refund-extra dt { font: 700 12pt/1.35 Manrope, sans-serif; margin-bottom: 1.2mm; }
.refund-extra dd, .refund-contact p { margin: 0; color: #f5efe6; font: 14.5pt/1.37 'EB Garamond', serif; }
.refund-contact { display: flex; justify-content: space-between; align-items: end; gap: 5mm; }
.refund-contact h3 { margin: 0 0 1mm; }
.refund-contact a { color: #f4d35e; font-weight: 700; }
"""

READABILITY_CSS = """
.cover .cv-grad, .cover .cv-f1, .cover .cv-f2, .cover .cv-rule { display:none; }
.cover .cv-cnt { padding: 13mm 12mm 0; }
.cover .cv-cnt > :is(.cv-brand, .cv-pre, .cv-title, .cv-sub, .cv-dest, .cv-dates, .cv-host) {
  text-shadow:.7px 1.1px 0 #FFF7E6 !important;
}
.cover .cv-brand, .cover .cv-pre, .cover .cv-sub, .cover .cv-dest, .cover .cv-dates {
  font-family:'Manrope',sans-serif !important;
  font-weight:600 !important;
  line-height:1.35;
}
.cover .cv-brand, .cover .cv-pre { letter-spacing:.18em !important; }
.cover .cv-brand { color:#15392B !important; font-size:16pt !important; margin-bottom:2mm; }
.cover .cv-pre { color:#744607 !important; font-size:14pt !important; margin-bottom:3mm; }
.cover .cv-cnt > .cv-title {
  color:#0C4D38 !important; font-size:64pt; font-weight:700; letter-spacing:.025em;
  text-shadow:1.4px 1.8px 0 #FFF7E6 !important;
}
.cover .cv-sub { color:#842849 !important; font-size:17pt; letter-spacing:.08em; margin-bottom:6mm; }
.cover .cv-dest { color:#15392B !important; font-size:13.5pt !important; letter-spacing:.045em !important; margin-bottom:4mm; }
.cover .cv-dates { color:#744607 !important; font-size:19pt !important; letter-spacing:.08em !important; margin-bottom:2.5mm; }
.cover .cv-host {
  font-family:Georgia,serif !important;
  font-size:19pt !important;
  font-weight:400 !important;
  color:#15392B !important;
}
.intro .in-stat-l {
  font-size:9pt !important;
  letter-spacing:.06em !important;
  color:rgba(245,237,220,.82) !important;
}
.day .d-lbl {
  font-family:'Manrope',sans-serif !important;
  font-size:11.5pt !important;
  font-weight:600 !important;
  letter-spacing:.10em !important;
  color:#F5EDDC !important;
  background:rgba(8,40,26,.50) !important;
  padding:1.5mm 5mm !important;
  border-radius:20px;
  width:fit-content;
  max-width:100%;
  box-sizing:border-box;
  line-height:1.5 !important;
  -webkit-text-stroke:0 !important;
  text-shadow:none !important;
}
.day .d-title {
  font-family:'EB Garamond',serif !important;
  font-weight:600 !important;
  color:#FFF9ED !important;
  text-shadow:1px 1px 0 rgba(0,0,0,.65),-1px -1px 0 rgba(0,0,0,.3) !important;
}
"""


def prep_photos():
    register_heif_opener()
    CACHE.mkdir(exist_ok=True)
    paths = {}
    for _, _, rows in source.ARCHIVE_PAGES:
        for row in rows:
            for item in row:
                name = item[0]
                if name in PHOTO_REPLACEMENTS:
                    edited = EDITED_PHOTOS / PHOTO_REPLACEMENTS[name][0]
                    if not edited.is_file():
                        raise FileNotFoundError(f"Missing processed brochure photo: {edited}")
                    # Edited photos are large lossless PNGs; embed them as compressed JPEGs.
                    dest = CACHE / (edited.stem + "_edited.jpg")
                    if not dest.exists() or dest.stat().st_mtime < edited.stat().st_mtime:
                        with Image.open(edited) as photo:
                            photo = photo.convert("RGB")
                            photo.thumbnail((1100, 1100), Image.Resampling.LANCZOS)
                            photo.save(dest, "JPEG", quality=72, optimize=True, progressive=True)
                    paths[name] = dest.as_posix()
                    continue
                dest = CACHE / (Path(name).stem + ".jpg")
                if not dest.exists():
                    with Image.open(BASE / "images/vietnam/archive" / name) as photo:
                        photo = photo.convert("RGB")
                        photo.thumbnail((900, 900), Image.Resampling.LANCZOS)
                        photo.save(dest, "JPEG", quality=78, optimize=True)
                paths[name] = dest.as_posix()
    return paths


def inr(value):
    integer, _, fraction = format(value, ".2f").partition(".")
    tail, rest = integer[-3:], integer[:-3]
    groups = []
    while rest:
        groups.insert(0, rest[-2:])
        rest = rest[:-2]
    number = ",".join(groups + [tail])
    return number if fraction == "00" else number + "." + fraction


def stay_page(day, title, nights, photos):
    arrival = START_DATE + timedelta(days=int(day))
    departure = arrival + timedelta(days=nights)
    duration = "night" if nights == 1 else "nights"
    dates = f"{arrival.day}–{departure.day} {arrival:%B %Y} · {nights} {duration}"
    panels = []
    for name, caption, position in photos:
        photo = (STAY_PHOTOS / f"{name}.jpg").as_uri()
        caption = escape(caption)
        panels.append(f'<figure><img src="{photo}" alt="{caption}" style="object-position:{position}">'
                      f'<figcaption>{caption}</figcaption></figure>')
    return (
        f'<div class="page stay-pg" data-day="{day}">'
        f'<img class="pg-logo" src="{LOGO}" alt="">'
        '<p class="stay-label">Your Stay</p>'
        f'<h2 class="stay-title">{escape(title)}</h2>'
        f'<p class="stay-dates">{escape(dates)}</p>'
        f'<div class="stay-gallery">{"".join(panels)}</div>'
        '</div>'
    )


def cancellation_page(booking_inr, balance_usd):
    advance = f"₹{inr(booking_inr)}"
    half_balance = balance_usd / 2
    return f'''<div class="page canc refund-pg">
  <img class="pg-logo" src="{LOGO}" alt="">
  <img class="logo-wm" src="{LOGO}" alt="">
  <div class="canc-h">Terms &amp; Conditions</div>
  <h2 class="canc-sub">Cancellation &amp; Refund Policy</h2>
  <div class="canc-rule"></div>
  <p class="canc-note">Cancellation windows are based on when Bidesh &amp; Beyond receives your written request. The {advance} booking advance is non-refundable.</p>
  <table class="refund-table">
    <thead><tr>
      <th scope="col">Cancellation window</th>
      <th scope="col">{advance} booking advance</th>
      <th scope="col">USD {balance_usd} final payment</th>
    </tr></thead>
    <tbody>
      <tr><th scope="row">45 days or more before departure</th><td>Non-refundable</td>
        <td><strong>No payment due</strong></td></tr>
      <tr><th scope="row">30–44 days before departure</th><td>Non-refundable</td>
        <td><strong>50% refund</strong><span>USD {half_balance} equivalent if paid in full, before applicable fees.</span></td></tr>
      <tr><th scope="row">Less than 30 days before departure<span>Including no-shows</span></th><td>Non-refundable</td>
        <td><strong>No refund</strong></td></tr>
    </tbody>
  </table>
  <section class="refund-extra">
    <h3>Other Provisions</h3>
    <dl>
      <div><dt>Force majeure</dt><dd>No refund applies if natural disasters, extreme weather, government orders, civil unrest, airline disruptions, pandemics, or other events beyond our control disrupt the tour.</dd></div>
      <div><dt>Itinerary changes</dt><dd>Bidesh &amp; Beyond may change, replace or omit parts of the itinerary for safety or operational reasons without liability.</dd></div>
      <div><dt>Processing &amp; conversion charges</dt><dd>We deduct any transaction, currency conversion or payment gateway fees from applicable refunds.</dd></div>
      <div><dt>Refund timeline</dt><dd>We process approved refunds within 14–21 working days, subject to banking and payment processing times.</dd></div>
    </dl>
  </section>
  <section class="refund-contact">
    <div><h3>Written cancellations</h3><p>Send your request to <a href="mailto:{CANCELLATION_EMAIL}">{CANCELLATION_EMAIL}</a>.</p></div>
    <div><h3>Enquiries</h3><p><a href="tel:{PRIMARY.replace(' ', '')}">{PRIMARY}</a></p></div>
  </section>
</div>'''


def build():
    for name, (_, caption) in PHOTO_REPLACEMENTS.items():
        source.METADATA[name] = caption
    source.prep_photos = prep_photos
    html = source.build()
    html = html.replace('class="arc-subtitle">Da Nang &amp; Hoi An</div>',
                        'class="arc-subtitle">Golden Bridge &amp; Hoi An</div>')
    html = html.replace('class="arc-subtitle">Ba Na Hills</div>',
                        'class="arc-subtitle">Marble Mountains &amp; Ba Na Hills</div>')
    html = html.replace(source.va4.DAYS[0][4],
                        "Your Vietnam journey begins at your departure airport, wherever you are in the world. "
                        "We welcome travellers from across the globe, with most of our guests departing from "
                        "Kolkata (CCU). Complete your check-in formalities and fly to Da Nang, ready to meet "
                        "your fellow travellers in Vietnam and begin an unforgettable adventure together.")
    html = html.replace("Kolkata → Da Nang", "Worldwide Departures → Da Nang")
    html = html.replace("At the summit, the fairytale Mercure Danang French Village awaits",
                        "At the summit, the French Village awaits")
    html = html.replace("Stay at Mercure Danang French Village Ba Na Hills",
                        "Stay in the French Village at Ba Na Hills")
    html = html.replace(
        " for an Old Quarter Cyclo Tour and the spectacular Grand Voyage show at Mega Grand World.",
        " for an Old Quarter Cyclo Tour.")
    html = re.sub(r'\s*<li><span class="d-dot">&#8226;</span><span><b>Grand World &amp; Show:</b>.*?</span></li>',
                  '', html)
    html = html.replace(
        "Gondola canal ride at Mega Grand World, Hanoi.",
        "Alpine Coaster and all complimentary rides included with Ba Na Hills admission.")
    html = html.replace("<b>Fantasy Park:</b> Vietnam&rsquo;s largest indoor amusement centre &mdash; thrills for the whole group.",
                        "<b>Alpine Coaster &amp; Fantasy Park:</b> Enjoy the Alpine Coaster and all complimentary rides included with admission, subject to operation and ride rules.")
    html = html.replace('<div class="page">', '<div class="page cover">', 1)
    html = html.replace("Mua Cave Viewpoint", "Hoa Lu Ancient Town")
    html = html.replace("Climb 500 steps for one of the most panoramic views in all of Vietnam.",
                        "Explore traditional-style architecture and local craft stalls at Hoa Lu Ancient Town.")
    html = html.replace("Mua Cave requires climbing approximately 500 stone steps. ", "")
    html = html.replace("Bidhan Bar Vlogs", "Bidesh and Beyond")
    html = html.replace(
        '<div class="in-stat-n">6</div><div class="in-stat-l">Iconic<br>Destinations</div>',
        '<div class="in-stat-n">1</div><div class="in-stat-l">Overnight Stay<br>Ba Na Hills</div>')
    html = html.replace('5-Star<br>Halong Cruise', '5-Star Cruise<br>Halong Overnight')
    html = html.replace("</head>", f"<style>{READABILITY_CSS}{STAY_CSS}{CANCELLATION_CSS}</style></head>", 1)
    trip_dates = [START_DATE + timedelta(days=offset) for offset in range(len(source.va4.DAYS))]
    end_date = trip_dates[-1]
    edition = START_DATE.strftime("%B %Y")
    cover_dates = f"{START_DATE:%b} {START_DATE.day} &ndash; {end_date.day}, {end_date.year}"
    # Replace the complete cover range before replacing the individual dates.
    html = html.replace("Oct 16 &ndash; Oct 24, 2026", cover_dates)
    for (_, old_date, *_), new_date in zip(source.va4.DAYS, trip_dates):
        html = html.replace(old_date, new_date.strftime("%b %d, %Y"))
    html = html.replace("Durga Puja Special 2026", edition)
    html = html.replace("Durga Puja Special", "Spring 2027")
    html = html.replace("9-day Spring 2027 through", "9-day journey through")
    html = html.replace("October 2026", edition)
    html = html.replace("Vietnam 2026", "Vietnam 2027")
    html = html.replace("Durga Puja Timing", "Travel Planning")
    old_note = ("The tour is timed to coincide with the Durga Puja festive season, adding a celebratory "
                "atmosphere to the journey. Some popular sites may have more visitors during this period; "
                "early morning visits (Golden Bridge, Ba Na Hills) are recommended and planned accordingly.")
    html = html.replace(old_note, f"The tour runs from {START_DATE.day} to {end_date.day} {edition}. Please plan your departure "
                        "and return arrangements around these dates. Follow the trip leader&rsquo;s "
                        "instructions for meeting times and daily sightseeing.")
    for old in ("+91 70037 99172", "+91 7003799172", "+917003799172", "+91 8348 128 125"):
        html = html.replace(old, PRIMARY)
    # The closing contact block originally showed only the Indian number.
    html = html.replace(f'<div class="ct-n">{PRIMARY}</div>',
                        f'<div class="ct-n">{PRIMARY}</div>'
                        f'<div style="font-family:Manrope,sans-serif;font-size:13pt;color:#F5EFE6;'
                        f'margin-top:2mm">{SECONDARY} (WhatsApp)</div>')
    booking_inr = Decimal(35000)
    balance_usd = Decimal(870)
    indicative_rate = Decimal(94)
    booking_amount = f"&#8377;{inr(booking_inr)}"
    advance_note = f"The full {booking_amount} booking advance is non-refundable."
    balance_amount = f"USD {balance_usd}"
    payment_terms = "payable in INR at the rate when you pay"
    html = html.replace("&#8377;65,000", booking_amount)
    html = html.replace("Includes &#8377;25,000 non-refundable seat reservation.", advance_note)
    html = html.replace("$530 USD", balance_amount)
    html = html.replace("per person &mdash; via authorised forex partner", f"per person, {payment_terms}")
    package = booking_inr + balance_usd * indicative_rate
    gst = package * Decimal("0.05")
    tcs = ((package + gst) * Decimal("0.02")).quantize(Decimal("0.01"))
    for old, new in (("1,15,880", inr(package)), ("5,794", inr(gst)),
                     ("2,318", inr(tcs)), ("1,23,992", inr(package + gst + tcs))):
        html = html.replace(f"&#8377;{old}", f"&#8377;{new}")
    html = html.replace("at &#8377;96 / USD", f"at &#8377;{indicative_rate} / USD")
    html = html.replace("5% GST + 2% TCS on full package value",
                        "5% GST on full package value, then 2% TCS on package value plus GST")
    html = html.replace("<span>2% TCS</span>", "<span>2% TCS (including GST)</span>")
    html = html.replace("@import url('file:///Users/bickydutta/Brochure Generator/fonts/fonts.css');",
                        (BASE / "fonts/fonts.css").read_text(encoding="utf-8"))
    html = html.replace("file:///Users/bickydutta/Brochure Generator", BASE.as_uri())
    html = re.sub(r"file://([A-Za-z]:/)", r"file:///\1", html)
    cancellation_start = html.index('<div class="page canc">')
    cancellation_end = source.find_page_end(html, cancellation_start)
    html = html[:cancellation_start] + cancellation_page(booking_inr, balance_usd) + html[cancellation_end:]
    for day, stay in STAYS.items():
        html = source.inject_after_day(html, day, stay_page(day, *stay))
    assert all(s in html for s in (
        PRIMARY, SECONDARY, cover_dates, booking_amount, balance_amount,
        payment_terms, f"&#8377;{inr(package + gst + tcs)}", advance_note,
    ))
    assert all(day.strftime("%b %d, %Y") in html for day in trip_dates)
    assert not any(s in html for s in ("&#8377;65,000", "$530 USD", "via authorised forex partner", "at &#8377;96 / USD"))
    assert not any(s in html for s in ("Mega Grand World", "Grand Voyage", "Gondola", "Mua Cave", "500 stone steps", "Bidhan", "Iconic<br>Destinations", "2026", "Durga Puja", "8348 128 125", "70037 99172", "/Users/bickydutta"))
    return html


async def main():
    html_path = Path(tempfile.gettempdir()) / "vietnam_apr2027_a4.html"
    html_path.write_text(build(), encoding="utf-8")
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel="chrome")
        page = await browser.new_page(viewport={"width": 794, "height": 1123})
        await page.emulate_media(media="print")
        await page.goto(html_path.as_uri(), wait_until="networkidle")
        await page.evaluate("document.fonts.ready")
        broken = await page.locator("img").evaluate_all(
            "imgs => imgs.filter(i => !i.complete || !i.naturalWidth).map(i => i.src)")
        if broken:
            raise RuntimeError(f"Missing images: {broken}")
        if await page.locator(".stay-pg").count() != len(STAYS):
            raise RuntimeError("Missing stay pages")
        overlaps = await page.locator(".stay-pg, .refund-pg").evaluate_all("""pages => pages.filter(page => {
            const content = page.querySelector('.stay-gallery, .refund-contact');
            return content.getBoundingClientRect().bottom >
                page.getBoundingClientRect().bottom - 10 * 96 / 25.4;
        }).map(page => page.querySelector('h2').textContent)""")
        if overlaps:
            raise RuntimeError(f"Content overlaps the footer: {overlaps}")
        await page.pdf(path=str(OUT), width="210mm", height="297mm", print_background=True,
                       margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        await browser.close()
    # Lossless cleanup: drop duplicate objects and recompress streams/fonts.
    import fitz
    raw = OUT.with_suffix(".raw.pdf")
    OUT.replace(raw)
    with fitz.open(raw) as doc:
        # Chromium paints the ivory (#FFF7E6) shadows as extra text. Keep them out of copied text.
        shadow_text = re.compile(rb"(1 \.9686 \.902 RG\s+1 \.9686 \.902 rg\s*/G\d+ gs\s*)(BT\b.*?\bET\b)", re.S)
        for xref in doc[0].get_contents():
            stream = doc.xref_stream(xref)
            marked = shadow_text.sub(rb"\1/Span <</ActualText ()>> BDC \2 EMC ", stream)
            if marked != stream:
                doc.update_stream(xref, marked)
        doc.save(OUT, garbage=4, deflate=True, deflate_fonts=True, clean=True)
    raw.unlink()
    print(f"Created {OUT} ({OUT.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    asyncio.run(main())
