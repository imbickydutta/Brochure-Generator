"""Wild Horizons edition; preserves all earlier Kenya generators and PDFs."""
import asyncio
import re
import tempfile
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from html import escape
from playwright.async_api import async_playwright
from compress_bali_pdf import compress_pdf
import generate_kenya_a4 as a4
import generate_kenya_a4_v2_extended as ext
from generate_kenya_27oct_a4_extended import HOTEL_CSS, _hotel_page, prep_hotel_photos

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / 'output/kenya/Wild Horizons of Kenya - Bidesh and Beyond.pdf'
g = a4.g
ADVANCE_INR = 45_000
EXCHANGE_RATE = 94
GST_RATE = Decimal('0.05')
TCS_RATE = Decimal('0.02')
BALANCE_USD = 1_760
TIPS_USD = 50
CALL_NUMBER = '+91 7001723202'
WHATSAPP_NUMBER = '+91 7001347896'
CANCELLATION_EMAIL = 'bideshandbeyond@gmail.com'


def inr(amount):
    digits = str(Decimal(amount).quantize(Decimal('1'), rounding=ROUND_HALF_UP))
    prefix, tail = digits[:-3], digits[-3:]
    return '₹' + (re.sub(r'\B(?=(\d{2})+$)', ',', prefix) + ',' if prefix else '') + tail


CONTACT_LINKS = (
    f'<a href="tel:{CALL_NUMBER.replace(" ", "")}">Call {CALL_NUMBER}</a>'
    f' &nbsp;·&nbsp; <a href="https://wa.me/{WHATSAPP_NUMBER.replace(" ", "").lstrip("+")}">'
    f'WhatsApp {WHATSAPP_NUMBER}</a>'
)

DAYS = [
('Nairobi to Amboseli', 'Into the Shadow of Kilimanjaro', 'Amboseli Sopa Lodge', 'Lunch, dinner', 'd02', [
('Arrival', 'Meet your safari driver-guide at JKIA and transfer to Amboseli, approximately 4–4.5 hours, subject to road conditions.'),
('Afternoon', 'Lodge check-in and lunch, followed by a planned 4–6 PM game drive, subject to arrival timing.'),
('Evening', 'Dinner and overnight at the lodge. Mountain views and wildlife sightings depend on conditions.')]),
('Amboseli National Park', 'A Day Among the Elephants', 'Amboseli Sopa Lodge', 'Breakfast, hot park lunch, dinner', 'd03', [
('Safari', 'Explore Amboseli on a full-day game drive, with a hot lunch planned inside the park.'),
('Leisure', 'Return around 4 PM for poolside relaxation and Kilimanjaro views, weather permitting.'),
('Evening', 'Lodge bonfire, subject to operations, followed by dinner. Bar purchases are extra unless expressly included.')]),
('Amboseli to Lake Naivasha', 'The Cliffs of Hell’s Gate', 'Lake Naivasha Sopa Resort', 'Breakfast, lunch, dinner', 'd04', [
('Transfer', 'Drive to Lake Naivasha, approximately 5.5–6 hours; check in and have lunch, subject to road conditions.'),
('Adventure', 'Afternoon visit to Hell’s Gate National Park with cycling; vehicle-assisted exploration is planned for non-riders.'),
('Evening', 'Return to the lakeside resort for dinner. Activities depend on arrival time and park access.')]),
('Lake Naivasha to Lake Nakuru', 'Lake, Island & Rhino Country', 'Sarova Lion Hill Game Lodge', 'Breakfast, lunch, dinner', 'd05', [
('Morning', 'Boat safari on Lake Naivasha and a guided walking safari at Crescent Island.'),
('Transfer', 'Check out and drive to Lake Nakuru, approximately 1.5–2 hours; lodge check-in and lunch.'),
('Safari', 'Evening game drive in Lake Nakuru National Park, searching for rhinos, giraffes and other wildlife.')]),
('Lake Nakuru to Masai Mara', 'Into the Legendary Mara', 'PrideInn Mara Camp', 'Breakfast, lunch, dinner', 'd06', [
('Morning', 'Early Nakuru game drive, followed by breakfast and check-out. Flamingo numbers vary with lake conditions.'),
('Transfer', 'Drive to Masai Mara, approximately 5.5–6 hours. Lunch timing depends on departure and road conditions.'),
('Safari', 'Afternoon game drive, followed by dinner and overnight at camp.')]),
('Masai Mara National Reserve', 'Big Five & Golden Skies', 'PrideInn Mara Camp', 'Packed breakfast, bush lunch, dinner', 'd07', [
('Dawn', 'Depart early with packed breakfast for a full day of wildlife viewing. Big Five sightings are never guaranteed.'),
('Bush lunch', 'Enjoy a picnic lunch at an approved location in the reserve and continue game viewing.'),
('Sundowner', 'A Mara sundowner with drinks and snacks is planned, subject to operator arrangements and park rules; return for dinner.')]),
('Masai Mara to Nairobi', 'Culture, Giraffes & Farewell', 'Hyatt Place Nairobi Westlands', 'Breakfast, packed lunch, farewell dinner', 'd01', [
('Culture', 'Early check-out and a Maasai village visit with cultural interaction.'),
('Transfer', 'Drive to Nairobi, approximately 5.5–6 hours, with a packed lunch. Visit the Giraffe Centre.'),
('Farewell', 'Check in at the hotel, then enjoy a farewell dinner at an Indian restaurant.')]),
('Nairobi departure', 'Until the Next Adventure', 'Departure — no overnight stay', 'Breakfast or packed breakfast', 'd08', [
('Early flights', 'Airport transfer timing will be confirmed against the booked flight; packed breakfast is planned for early departures.'),
('Later flights', 'Breakfast at the hotel and free time before your scheduled airport transfer. Late checkout is subject to availability and charges.'),
('Departure', 'Transfer to Jomo Kenyatta International Airport for your onward flight.')]),
]

HOTEL_STAYS = {
    1: ('Amboseli National Park', '2 nights near the foothills of Mount Kilimanjaro.',
        ('Amboseli - 1.png', 'Amboseli - 2.png', 'Amboseli - 3.png'), 'center 45%'),
    3: ('Lake Naivasha', '1 night on the shores of Lake Naivasha.',
        ('Lake Naivasha - 1.png', 'Lake Naivasha - 2.png', 'Lake Naivasha - 3.png'), 'center 50%'),
    4: ('Lake Nakuru National Park', '1 night at Lake Nakuru National Park.',
        ('Sarova Lion Hill - 1.png', 'Sarova Lion Hill - 2.png', 'Sarova Lion Hill - 3.png'), 'center 50%'),
    5: ('Masai Mara National Reserve', '2 nights in the Masai Mara.',
        ('Masai Mara.png', 'Masai Mara - 2.png', 'Masai Mara - 3.png'), 'center 50%'),
    7: ('Nairobi', '1 night in Nairobi before your onward flight.',
        ('Nairobi - 1.png', 'Nairobi - 2.png', 'Nairobi - 3.png'), 'center 40%'),
}


def hotel_page(day, logo, hotel_photos):
    destination, description, photos, hero_position = HOTEL_STAYS[day]
    photos = tuple(hotel_photos.get(photo) for photo in photos)
    return _hotel_page(
        'Your Stay', destination, description,
        *photos, "", pos1=hero_position, logo_uri=logo,
        image_uri=lambda photo: Path(photo).as_uri(), year=2027,
    )


def info(title, subtitle, items):
    return '<div class="page inc"><div class="inc-h">Wild Horizons of Kenya</div><div class="inc-sub">'+title+'</div><div class="inc-rule"></div><div class="inc-col-t">'+subtitle+'</div><ul class="inc-list">'+''.join('<li><span class="it">✦</span>'+escape(x)+'</li>' for x in items)+'</ul></div>'

def booking(logo):
    land = ADVANCE_INR + BALANCE_USD * EXCHANGE_RATE
    gst, tcs = land * GST_RATE, land * TCS_RATE
    rows = (
        ('Land package', land),
        ('5% GST', gst),
        ('2% TCS', tcs),
        ('Estimated total per person', land + gst + tcs),
    )
    breakdown = ''.join(f'<tr><th scope="row">{label}</th><td>{inr(amount)}</td></tr>'
                        for label, amount in rows)
    return f'''<div class="page booking-page pricing-page">
      <img class="text-logo" src="{logo}" alt="">
      <img class="text-watermark" src="{logo}" alt="">
      <h2 class="booking-title">Booking &amp; Pricing</h2>
      <div class="canc-rule"></div>
      <section><h3>Step 1 · Booking Confirmation</h3>
        <p>{inr(ADVANCE_INR)} per person at booking</p>
        <p class="booking-note">The booking advance is non-refundable under the cancellation policy.</p>
      </section>
      <section><h3>Step 2 · Final Payment</h3>
        <p>USD {BALANCE_USD:,} per person</p>
        <p>5% GST and 2% TCS on the land package, payable in INR</p>
        <p class="booking-note">Confirm the final payment deadline when booking.</p>
      </section>
      <section><h3>Price Breakdown <span>{inr(EXCHANGE_RATE)} per USD</span></h3>
        <table class="booking-breakdown">{breakdown}</table>
        <p class="booking-note">GST and TCS are each calculated on the land-package value. INR figures are rounded to the nearest rupee.</p>
      </section>
      <section><h3>Tips &amp; Gratuities <span>Payable separately</span></h3>
        <p>USD {TIPS_USD} per person, payable separately on tour</p>
      </section>
      <section><h3>To Book</h3>
        <p>Contact Bidesh &amp; Beyond to confirm availability and payment instructions.</p>
        <p class="booking-contact">{CONTACT_LINKS}</p>
        <p class="booking-note">International flights are arranged separately.</p>
      </section>
    </div>'''


def cancellation(logo):
    return f'''<div class="page booking-page policy-page">
      <img class="text-logo" src="{logo}" alt="">
      <img class="text-watermark" src="{logo}" alt="">
      <div class="canc-h">Terms &amp; Conditions</div>
      <h2 class="booking-title">Cancellation &amp; Refund Policy</h2>
      <div class="canc-rule"></div>
      <p class="booking-note">Confirm this policy and the applicable supplier terms when booking.</p>
      <p>Cancellation takes effect when Bidesh &amp; Beyond receives your written request. The {inr(ADVANCE_INR)} booking advance is non-refundable.</p>
      <table class="policy-table">
        <thead><tr><th>Before departure</th><th>{inr(ADVANCE_INR)} advance</th><th>USD {BALANCE_USD:,} balance</th></tr></thead>
        <tbody>
          <tr><th scope="row">45 days or more</th><td>Non-refundable</td><td><strong>No obligation</strong><small>If the balance is unpaid and has yet to fall due</small></td></tr>
          <tr><th scope="row">30–44 days</th><td>Non-refundable</td><td><strong>50% refundable</strong><small>Of the USD balance paid, less applicable fees</small></td></tr>
          <tr><th scope="row">Less than 30 days<small>Including no-show</small></th><td>Non-refundable</td><td><strong>No refund</strong></td></tr>
        </tbody>
      </table>
      <section><h3>Other Provisions</h3>
        <div class="policy-provisions">
          <p><strong>Force majeure</strong> · Disruptions beyond our control are subject to supplier recovery and applicable booking terms.</p>
          <p><strong>Itinerary changes</strong> · Routes, activities or accommodation may change for safety, wildlife or operational reasons.</p>
          <p><strong>Processing and conversion</strong> · Applicable transaction, currency conversion and payment processing fees are deducted from eligible refunds.</p>
          <p><strong>Refund timing</strong> · Approved refunds are normally processed within 14–21 working days, subject to banking and supplier timelines.</p>
        </div>
      </section>
      <p class="policy-contact">Email cancellation requests to <a href="mailto:{CANCELLATION_EMAIL}">{CANCELLATION_EMAIL}</a>.</p>
      <p class="booking-contact">{CONTACT_LINKS}</p>
    </div>'''


def travel_notes():
    notes = info('Important Information', 'A little preparation for an extraordinary journey.', [
        'Kenya eTA (Visa): arranged and provided by Bidesh & Beyond as part of your package. Share the required documents with us in advance. Carry a passport valid for at least 6 months from arrival with at least one blank page, your approved eTA and onward travel details.',
        'Inbound travel health insurance: Kenya requires this cover for most short-stay visitors. If you need an eTA, the application will prompt you to buy cover through the official process. Check Kenya’s eCitizen portal for details and exemptions.',
        'Safari practicalities: follow your driver-guide’s instructions, remain inside the vehicle unless permitted to leave, keep a respectful distance from wildlife and observe park entry and exit times. Sightings and Kilimanjaro views cannot be guaranteed.',
        'Weather & packing: bring layers for cool early starts, comfortable closed shoes, sun protection and a light rain jacket. Pack softly and travel light; confirm vehicle luggage limits before departure.',
        'Timing & activities: report promptly for early game drives and transfers. Drive times are approximate; traffic, weather and park conditions may affect the programme. Balloon safaris and other extras require separate arrangements.',
        'Yellow fever vaccination: customers must arrange and pay for vaccination at an authorised centre and carry the original valid certificate. India requires the certificate for travellers returning from Kenya; a first vaccination certificate becomes valid after 10 days. Consult your doctor about suitability or medical exemptions well before travel.'
    ])
    return notes.replace('class="page inc"', 'class="page inc travel-notes"', 1)

def build():
    ext.CAPTIONED_DIR = (BASE / 'images/kenya/archive/Kenya Pictures with captions added').as_posix()
    ext.CACHE = (Path(tempfile.gettempdir()) / 'kenya_wild_archive').as_posix()
    ext.LOGO = (BASE / 'images/kenya/logov3_nobg.png').as_uri().replace('file://', '')
    photos = ext.prep_photos()
    for edited in (BASE / 'images/kenya/archive/edited').glob('kenya_*.png'):
        photos[edited.name] = edited.as_posix()
    g.IMGS = (BASE / 'images/kenya').as_posix()
    g.K = lambda name: (BASE / 'images/kenya' / (name+'.jpg')).as_uri() if (BASE / 'images/kenya' / (name+'.jpg')).exists() else None
    cover = g.cover().replace('The Great Migration Safari','Wild Horizons of Kenya').replace('A curated group safari with Bidhan Bar Vlogs','A private safari with Bidesh &amp; Beyond')
    wordmark = (BASE / 'images/kenya/kenya-cover-wordmark-v1.png').as_uri()
    cover = cover.replace('<h1 class="cv-title">KENYA</h1>',
                          f'<h1 class="cv-title cv-title-art"><img src="{wordmark}" alt="KENYA"></h1>')
    cover = re.sub(r'<div class="cv-dates">.*?</div>', '<div class="cv-dates">08–16 January 2027 &nbsp;·&nbsp; 7 Nights</div>', cover)
    pages = [cover, g.day_page('00', '08 January 2027', 'Departure for Nairobi', 'The Journey Begins', 'Travel to Nairobi for the safari starting on 09 January. International flights are arranged separately; confirm your arrival time before booking.', [('Flights', 'Flight routing and the return arrival date depend on your chosen airline.'), ('Timing', 'The Kenya itinerary runs 09–16 January, with seven hotel nights. Depart Nairobi on 16 January.')], 'd00', 'center 50%')]
    logo = (BASE / 'images/kenya/logov3_nobg.png').as_uri()
    hotel_dir = BASE / 'images/kenya/hotels'
    hotel_images = [
        photo for _, _, names, _ in HOTEL_STAYS.values() for photo in names
        if (hotel_dir / photo).is_file()
    ]
    hotel_photos = prep_hotel_photos(
        hotel_dir, Path(tempfile.gettempdir()) / 'kenya_wild_hotel_photos', hotel_images,
    )
    for i, (route, title, _hotel, meals, image, acts) in enumerate(DAYS, 1):
        openings = ['Your first African sunrise brings the promise of adventure. Journey towards Kilimanjaro, where elephant herds roam beneath an immense sky.', 'Wake to the wild heart of Amboseli. Today belongs to sweeping plains, ancient elephant trails and the thrill of discovering what lies around the next bend.', 'Trade elephant country for the soaring escarpments of the Great Rift Valley. A lakeside retreat and an exhilarating afternoon await.', 'Three unforgettable ways to meet the wild: by boat, on foot and from your safari vehicle. Let the Rift Valley reveal its extraordinary variety.', 'Follow the call of the savannah into the legendary Masai Mara, where golden grasslands stretch towards the horizon.', 'Before the plains wake, set out into the Mara. Follow fresh tracks, savour a bush picnic and toast a day of adventure beneath the African sky.', 'Carry the spirit of the Mara with you as culture, close encounters and a celebratory farewell bring your safari full circle.', 'One last Kenyan morning, a suitcase full of memories and stories to carry home. Until the wild calls again.']
        pages.append(g.day_page(f'{i:02}', f'{8+i:02} January 2027', escape(route), escape(title), openings[i-1]+'<br><br><b>Meals:</b> '+escape(meals), [(escape(k),escape(v)) for k,v in acts], image, 'center 50%'))
        if i in HOTEL_STAYS:
            pages.append(hotel_page(i, logo, hotel_photos))
        archive_index = {2: 0, 3: 1, 6: 2, 7: 3}.get(i)
        if archive_index is not None:
            subtitle, _, rows = ext.ARCHIVE_PAGES[archive_index]
            pages.append(ext.make_archive_page(subtitle, rows, photos))
    pages.append(info('What’s Included', 'Your safari package includes the following experiences and services.', [
        'All 7 nights of accommodation: Amboseli (2), Lake Naivasha (1), Lake Nakuru (1), Masai Mara (2) and Nairobi (1).',
        'Private 4×4 safari vehicle, safari driver-guide, airport transfers and inter-lodge transfers as described.',
        'Meals from Day 1 lunch to Day 8 breakfast as listed, including packed meals and the Indian farewell dinner.',
        'All national park and reserve entry tickets, scheduled game drives and the private safari vehicle for the itinerary.',
        'Hell’s Gate visit with cycling or vehicle-assisted exploration for non-riders.',
        'Lake Naivasha boat ride, Crescent Island guided walk, Maasai village visit and Giraffe Centre visit.',
        'Mara sundowner experience with drinks and snacks as described in the itinerary.',
        'Kenya eTA (Visa) — arranged and provided by Bidesh & Beyond.'
    ]))
    pages.append(info('What’s Excluded', 'The following expenses are outside the safari package.', [
        f'Safari driver-guide and lodge tipping: USD {TIPS_USD} per person, payable directly on tour.',
        'International flights, travel and medical insurance, and yellow fever vaccination — arranged and paid for by the customer.',
        'Personal purchases, laundry, minibar, room service and other services outside the itinerary: confirm charges directly.',
        'Beverages outside the meals and sundowner included in the itinerary.',
        'Optional balloon safaris, extra activities, early check-in and late checkout.',
        'Any services, meals or activities not specified in the itinerary.'
    ]))
    intro = g.intro().replace('August 2025', 'January 2027').replace('Bidhan Bar Vlogs', 'Bidesh &amp; Beyond').replace('Days of<br>Safari', 'Days in<br>Kenya').replace('>9</div>', '>8</div>').replace('>5</div>', '>4</div>').replace('Great<br>Migration', 'Mara<br>Sundowner').replace('Mara River<br>Crossing', 'Golden Hour<br>Experience')
    pages.insert(1, intro)
    pages[-2:-2] = [booking(logo), cancellation(logo)]
    pages.append(travel_notes())
    for j, content in enumerate(pages):
        if 'class="page inc' in content:
            content = content.replace('><div class="inc-h">', f'><img class="text-logo" src="{logo}" alt=""><img class="text-watermark" src="{logo}" alt=""><div class="inc-h">', 1)
        pages[j] = content
    css = a4.CSS
    css += ext.ARCHIVE_CSS + HOTEL_CSS + '''
.ht-k-placeholder {background:#191510;border:1px dashed #665331;}
.ht-k-sub {color:#d8c8a8;}
.d-grad {display:none!important;}
.inc .inc-list li {font-size:19pt!important;line-height:1.5!important;padding:2mm 0!important;color:#F5EFE6;}
.inc .inc-list {gap:5mm;}
.inc.travel-notes .inc-list li {font-size:16pt!important;line-height:1.45!important;padding:1mm 0!important;}
.inc.travel-notes .inc-list {gap:4mm;}
.d-lbl {display:table!important;width:auto!important;max-width:100%;box-sizing:border-box;background:linear-gradient(90deg,rgba(24,18,9,.46),rgba(24,18,9,.30) 85%,rgba(24,18,9,.08));border:none!important;border-radius:2px;padding:1.8mm 3mm;color:#FFF5DE!important;font-weight:600!important;font-size:13pt!important;letter-spacing:.055em!important;line-height:1.5!important;text-shadow:1px 1px 0 rgba(0,0,0,.65)!important;}
.cv-bg {filter:none!important;opacity:1!important;}
.cv-grad {background:linear-gradient(to bottom,rgba(20,13,5,.78) 0%,rgba(20,13,5,.65) 30%,rgba(20,13,5,.3) 43%,transparent 52%,transparent 100%)!important;}
.cv-brand,.cv-pre,.cv-dest,.cv-host {color:#fff!important;font-weight:600!important;}
.cv-title,.cv-sub,.cv-dates {color:#F9D87B!important;text-shadow:2px 2px 0 #211607!important;}
.cv-cnt {background:none!important;padding:16mm 14mm 12mm!important;}
.cv-brand {font-size:18pt!important;letter-spacing:.22em!important;}
.cv-pre {font-size:13pt!important;}
.cv-title {font-size:60pt!important;}
.cv-title-art {font-size:0!important;line-height:0!important;width:112mm;height:29mm;margin:0 0 3mm!important;flex-shrink:0;}
.cv-title-art img {display:block;width:100%;height:100%;object-fit:contain;}
.cv-sub {font-size:23pt!important;letter-spacing:.08em!important;}
.cv-dest {font-size:14pt!important;line-height:1.7!important;letter-spacing:.04em!important;}
.cv-dates {font-size:18pt!important;letter-spacing:.04em!important;}
.cv-host {font-size:15pt!important;}
.inc {position:relative;}
.text-logo {position:absolute;top:9mm;right:12mm;width:20mm;height:20mm;object-fit:contain;}
.text-watermark {position:absolute;top:32%;left:20%;width:60%;opacity:.055;pointer-events:none;}
.inc > :not(img) {position:relative;z-index:1;}
.booking-page {background:#1a1a1a;color:rgba(232,220,196,.90);font:17pt/1.38 'EB Garamond',serif;}
.booking-page > :not(img) {position:relative;}
.booking-page .text-logo {width:13mm;height:13mm;top:6mm;right:7mm;}
.booking-page .text-watermark {top:50%;left:50%;width:140mm;height:140mm;transform:translate(-50%,-50%);object-fit:contain;opacity:.08;}
.booking-title {font:700 27pt/1.2 'EB Garamond',serif;color:#F5EFE6;text-align:center;margin:0 0 3mm;}
.booking-page .canc-rule {width:100%;margin:0 0 3mm;background:linear-gradient(to right,rgba(212,175,55,.70),transparent);}
.pricing-page {padding:20mm 16mm 13mm;text-align:center;font-size:19pt;}
.pricing-page section {border-bottom:1px solid rgba(212,175,55,.18);padding:4mm 0;}
.pricing-page section:last-child {border-bottom:0;}
.booking-page h3 {font:700 12pt/1.4 Cinzel,serif;letter-spacing:.12em;color:#D4AF37;margin:0 0 1.6mm;}
.booking-page h3 span {font-size:10pt;font-weight:400;letter-spacing:.06em;color:#c0af91;margin-left:1.5mm;}
.booking-page p {margin:0 0 1.5mm;}
.booking-page .booking-note {font-size:14pt;color:#cbbda4;}
.pricing-page section:first-of-type .booking-note {color:#D4AF37;font-style:italic;}
.booking-page strong {color:#D4AF37;}
.booking-page table {width:100%;border-collapse:collapse;}
.booking-breakdown {font-size:18pt;margin:1mm auto 2mm;}
.booking-breakdown th,.booking-breakdown td {padding:1mm 0;text-align:left;font-weight:400;}
.booking-breakdown td {text-align:right;}
.booking-breakdown tr:last-child {border-top:1px solid rgba(212,175,55,.36);}
.booking-breakdown tr:last-child > * {font-weight:700;}
.booking-breakdown tr:last-child td {color:#D4AF37;}
.policy-page {padding:9mm 13mm 13mm;font-size:16pt;}
.policy-page .booking-title {font-size:25pt;color:#d9cdb7;}
.policy-page .canc-rule {margin-bottom:6mm;}
.policy-table {margin:5mm 0;font-size:16pt;}
.policy-table th,.policy-table td {padding:5mm 4.5mm;text-align:left;vertical-align:top;}
.policy-table thead {background:#D4AF37;color:#1a1208;font:700 10.5pt Cinzel,serif;letter-spacing:.06em;}
.policy-table thead th:first-child {width:35%;}
.policy-table th:nth-child(2),.policy-table th:nth-child(3),.policy-table td {text-align:center;}
.policy-table td:nth-child(2),.policy-table tr:last-child td strong {color:#e17d7d;font-weight:700;}
.policy-table tr:nth-child(2) td strong {color:#a2d673;}
.policy-table tbody tr {background:rgba(0,0,0,.22);}
.policy-table tbody tr:nth-child(odd) {background:rgba(212,175,55,.07);}
.policy-table small {display:block;font-size:13pt;font-style:italic;color:#cbbda4;margin-top:.8mm;}
.policy-page section {border-top:1px solid rgba(212,175,55,.36);padding-top:4mm;margin-bottom:4mm;}
.policy-provisions {display:grid;grid-template-columns:1fr 1fr;gap:2mm 6mm;}
.policy-contact {border-top:1px solid rgba(212,175,55,.36);padding-top:3mm;}
.booking-contact {font-size:16pt;}
.booking-contact a,.policy-contact a {color:#D4AF37;}
.contact-footer a {color:inherit;text-decoration:none;}
body > .page:nth-last-child(2) {page-break-after:auto!important;break-after:auto!important;}
.d-num {color:#D4AF37!important;}
.d-title {color:#fff!important;}
.d-body,.d-acts li {color:#F5EFE6!important;}
.contact-footer {position:fixed;bottom:0;left:0;right:0;height:9mm;z-index:200;background:#100d08;border-top:1px solid #9b7b1a;display:flex;align-items:center;justify-content:space-between;padding:0 12mm;color:#F5EFE6;font:9pt Manrope,sans-serif;}
.contact-footer strong {color:#D4AF37;letter-spacing:.12em;}
'''
    css = re.sub(r"@import url\([^;]+;", (BASE/'fonts/fonts.css').read_text(encoding='utf-8'), css)
    html = '<!doctype html><html><head><meta charset="utf-8"><title>Wild Horizons of Kenya</title><style>'+css+'''\n.d-num,.d-title,.cv-dest,.cv-host {text-shadow:1px 1px 0 #000!important;} .d-cnt{isolation:auto!important;} .d-bg{background-position:center!important;} .inc-list li{font-size:14pt;line-height:1.45;padding:3mm 0;} .inc-sub{font-size:26pt;} .cv-sub{font-size:17pt;} </style></head><body>'''+''.join(pages)+'</body></html>'
    html = html.replace('Kenya Safari 2025','Wild Horizons of Kenya')
    html = html.replace('</body>', f'<div class="contact-footer"><strong>BIDESH &amp; BEYOND</strong><span>{CONTACT_LINKS}</span></div></body>')
    html = html.replace('file:///Users/bickydutta/Brochure Generator/fonts/',(BASE/'fonts').as_uri()+'/')
    return html

async def main():
    temp = Path(tempfile.gettempdir())/'kenya_wild_horizons.html'
    temp.write_text(build(), encoding='utf-8')
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel="msedge")
        page = await browser.new_page()
        await page.goto(temp.as_uri(), wait_until='networkidle')
        await page.evaluate('document.fonts.ready')
        await page.pdf(path=str(OUT), format='A4', print_background=True, margin=dict(top='0',bottom='0',left='0',right='0'))
        await browser.close()
    compress_pdf(OUT)
    print(OUT)

if __name__ == '__main__':
    asyncio.run(main())

