#!/usr/bin/env python3
"""South Africa A4 v2 Extended — DMC itinerary edition, 17-26 Oct 2026.
Uses the same light South Africa theme and commercial pages as the current
Durga Puja brochure, but swaps in the revised DMC-facing itinerary.
"""
import asyncio, os, re
from pathlib import Path

from playwright.async_api import async_playwright

import generate_southafrica_a4 as sa_base
import generate_southafrica_a4_v2 as sa_v2
import generate_southafrica_a4_v2_extended as sa_ext
import generate_kenya_a4 as ka4


BASE = "/Users/bickydutta/Brochure Generator"
OUT  = f"{BASE}/output/southafrica/South Africa During Puja - Bidesh & Beyond.pdf"
TMP  = "/private/tmp/southafrica_dmc_17_26_a4_v2_ext.html"
LOGO = f"{BASE}/images/kenya/logov3_nobg_600.png"
I    = sa_base.I


DMC_DAYS = [
    ("01", "Oct 17, 2026", "Arrival · Johannesburg", "Arrival & City Orientation",
     "Arrive at OR Tambo International Airport, Johannesburg, where your professional English-speaking guide welcomes the group. Begin with a guided city orientation before transferring to your hotel for check-in, followed by Indian lunch and dinner.",
     [("Arrival", "OR Tambo International Airport meet-and-greet with professional guide."),
      ("City Orientation", "A relaxed guided introduction to Johannesburg before hotel check-in."),
      ("Meals", "Lunch and dinner at Indian restaurants."),
      ("Overnight", "Johannesburg.")],
     "d01", "center 40%", "cormorant"),

    ("02", "Oct 18, 2026", "Johannesburg → Panorama Route → Kruger", "The Panorama Road to Kruger",
     "After an early breakfast, check out and travel towards Kruger via South Africa's spectacular Panorama Route. Dramatic canyons, viewpoints, mountain roads and forested escarpments turn the journey into a highlight of its own.",
     [("Blyde River Canyon", "One of the world's largest green canyons, with sweeping cliff and river views."),
      ("God's Window", "A legendary viewpoint where the escarpment opens into vast Lowveld panoramas."),
      ("Graskop Gorge Lift", "Descend into indigenous forest and experience the gorge up close."),
      ("Overnight", "Kruger / Hazyview accommodation.")],
     "d03", "center 40%", "cormorant"),

    ("03", "Oct 19, 2026", "Kruger National Park", "The Big Five Safari",
     "The wilderness takes centre stage today with a full-day safari inside world-renowned Kruger National Park. Set out in an open vehicle with an expert ranger and track Africa's most iconic wildlife across one of the continent's greatest reserves.",
     [("Open Vehicle Safari", "Full-day Kruger National Park game drive with expert ranger guidance."),
      ("The Big Five", "Search for lion, leopard, elephant, rhino and buffalo in their natural habitat."),
      ("Wildlife Photography", "Golden light, open savannah and unforgettable safari moments."),
      ("Overnight", "Kruger / Hazyview accommodation.")],
     "d02", "center 35%", "cormorant"),

    ("04", "Oct 20, 2026", "Kruger → Johannesburg → George", "Garden Route Arrival",
     "Begin early with a packed breakfast and transfer back to Johannesburg. From OR Tambo International Airport, board the domestic flight to George, gateway to the Garden Route. On arrival, meet the local representative and transfer towards George / Mossel Bay for an evening at leisure.",
     [("Packed Breakfast", "Early check-out from Kruger / Hazyview accommodation."),
      ("Transfer", "Road transfer to Johannesburg and onward domestic flight to George."),
      ("Garden Route", "Arrive in George / Mossel Bay and settle into the coastal rhythm."),
      ("Overnight", "George.")],
     "d04", "center 35%", "cormorant"),

    ("05", "Oct 21, 2026", "Tsitsikamma · Knysna", "Storms River & Lagoon Sunset",
     "Proceed towards Tsitsikamma National Park, one of South Africa's most spectacular coastal wilderness destinations. Walk through indigenous forest, cross the Storms River Suspension Bridge, enjoy dramatic Indian Ocean views, and end the day with Knysna Heads and a private sunset lagoon cruise.",
     [("Tsitsikamma", "National park visit with forest trails and wild coastline viewpoints."),
      ("Storms River", "Walk to the iconic suspension bridge at the river mouth."),
      ("Kayaking & Lilo", "Adventure experience at Tsitsikamma, subject to operational conditions."),
      ("Knysna", "Knysna Heads and private sunset lagoon cruise."),
      ("Overnight", "George.")],
     "d06", "center 45%", "cormorant"),

    ("06", "Oct 22, 2026", "Oudtshoorn", "Caves, Ostriches & Wonder",
     "Travel inland for a full-day Oudtshoorn heritage experience in the Ostrich Capital of the World. Explore ancient limestone chambers, visit a renowned wildlife ranch, and discover the region's famous ostrich farming story.",
     [("Cango Caves", "Guided tour through spectacular limestone caverns and formations."),
      ("Cango Wildlife Ranch", "A conservation-focused wildlife encounter in Oudtshoorn."),
      ("Safari Ostrich Farm", "Farm tour and insight into South Africa's ostrich heritage."),
      ("Overnight", "George.")],
     "d05", "center 40%", "cormorant"),

    ("07", "Oct 23, 2026", "Garden Route → Hermanus → Cape Town", "Whales, Vineyards & the Cape",
     "Check out after breakfast and drive the scenic route towards Hermanus for a unique whale watching boat ride. Continue through beautiful mountain passes, vineyard landscapes and wine estates towards Cape Town, with premium wine tasting included if time allows.",
     [("Garden Route Drive", "Scenic transfer through coastal landscapes and mountain passes."),
      ("Hermanus", "Whale watching boat ride, subject to sea and weather conditions."),
      ("Wine Tasting", "Premium wine tasting if routing and time allow."),
      ("Overnight", "Cape Town.")],
     "d07", "center 40%", "cormorant"),

    ("08", "Oct 24, 2026", "Cape Peninsula", "The Edge of a Continent",
     "Set out for one of the world's most spectacular coastal journeys as the Cape Peninsula unfolds in dramatic cliffs, ocean roads and wildlife encounters. Return to Cape Town in the evening for dinner at Gold Restaurant.",
     [("Seal Island", "Boat cruise to view Cape fur seals at Duiker Island."),
      ("Chapman's Peak", "A legendary cliff-hugging coastal drive above the Atlantic."),
      ("Cape Point", "Cape Point Nature Reserve and Flying Dutchman Funicular Ride."),
      ("Boulders Beach", "Visit the African penguin colony and Cape of Good Hope photo stop."),
      ("Overnight", "Cape Town.")],
     "d09", "center 40%", "cormorant"),

    ("09", "Oct 25, 2026", "Cape Town", "Table Mountain & the City",
     "A full-day Cape Town city experience brings together Table Mountain, historic neighbourhoods and classic city viewpoints. Guests may choose the optional twelve-minute helicopter ride over Cape Town before the evening's premium farewell gala dinner at an Indian restaurant.",
     [("Table Mountain", "Cableway experience, weather permitting."),
      ("City Highlights", "Company's Garden drive-through, Bo-Kaap, Greenmarket Square and Signal Hill photo stop."),
      ("Optional Helicopter Ride", "Optional twelve-minute scenic ride over Cape Town, quoted separately."),
      ("Farewell Dinner", "Premium farewell gala dinner at an Indian restaurant."),
      ("Overnight", "Cape Town.")],
     "d10", "center 45%", "cormorant"),

    ("10", "Oct 26, 2026", "Cape Town → Departure", "Leisure Morning & Departure",
     "Enjoy a relaxed final morning in Cape Town with time for shopping, cafes, waterfront walks or optional sightseeing. Check out and transfer to Cape Town International Airport for your departure flight back to India.",
     [("V&A Waterfront", "Free time for souvenir shopping, local cafes and a leisure walk along the waterfront."),
      ("Check-out", "Complete hotel check-out as per schedule."),
      ("Transfer", "Proceed to Cape Town International Airport for departure."),
      ("Journey Ends", "Depart with unforgettable South Africa memories.")],
     "d11", "center center", "cormorant"),
]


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
    <div class="cv-sub">Wildlife, Garden Route &amp; the Cape</div>
    <div class="cv-rule"></div>
    <div class="cv-dest">Johannesburg &nbsp;&middot;&nbsp; Kruger &nbsp;&middot;&nbsp; Garden Route &nbsp;&middot;&nbsp; Hermanus &nbsp;&middot;&nbsp; Cape Town</div>
    <div class="cv-rule"></div>
    <div class="cv-dates">Oct 17 &ndash; Oct 26, 2026 &nbsp;&middot;&nbsp; 10 Days</div>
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
      <p class="in-q">&ldquo;From open safari plains stalked by the Big Five to whale-rich coastlines and the very edge of the Cape &mdash; South Africa unfolds in unforgettable contrasts.&rdquo;</p>
      <p class="in-p">Join Bidesh &amp; Beyond on a 10-day premium South Africa journey through Johannesburg, the Panorama Route, Kruger National Park, the Garden Route, Hermanus whale country and Cape Town&rsquo;s iconic coastline.</p>
    </div>
    <div class="in-stats">
      <div class="in-stat"><div class="in-stat-n">10</div><div class="in-stat-l">Days of<br>Adventure</div></div>
      <div class="in-stat"><div class="in-stat-n">5</div><div class="in-stat-l">Signature<br>Regions</div></div>
      <div class="in-stat"><div class="in-stat-n" style="font-size:13pt;line-height:1.3">Big<br>Five</div><div class="in-stat-l" style="margin-top:2mm">Kruger<br>Safari</div></div>
      <div class="in-stat"><div class="in-stat-n" style="font-size:13pt;line-height:1.3">Cape<br>Coast</div><div class="in-stat-l" style="margin-top:2mm">Whales &amp;<br>Peninsula</div></div>
    </div>
  </div>
</div>"""


def inclusions():
    inc = [
        "All airport transfers within South Africa &mdash; arrivals, departures &amp; inter-city transfers.",
        "Premium hotel &amp; safari lodge accommodation throughout the confirmed itinerary.",
        "Johannesburg city orientation before check-in.",
        "Panorama Route sightseeing &mdash; Blyde River Canyon, God&rsquo;s Window &amp; Graskop Gorge Lift.",
        "Full-day Kruger National Park open vehicle game drive with expert ranger.",
        "Tsitsikamma National Park, Storms River Suspension Bridge, kayaking &amp; lilo experience.",
        "Knysna Heads and private sunset lagoon cruise.",
        "Guided tour of Cango Caves, Cango Wildlife Ranch &amp; Safari Ostrich Farm.",
        "Hermanus whale watching boat ride, subject to sea and weather conditions.",
        "Premium wine tasting if time allows.",
        "Full Cape Peninsula tour &mdash; Seal Island, Chapman&rsquo;s Peak, Cape Point, Flying Dutchman Funicular, Boulders Beach &amp; Cape of Good Hope.",
        "Table Mountain Cableway, weather permitting, and Cape Town city highlights.",
        "Daily breakfast and meals as specified in the itinerary.",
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
        "Domestic flight: Johannesburg &rarr; George, if quoted or billed separately.",
        "Travel &amp; Medical Insurance &mdash; strongly recommended, please arrange before departure.",
        "Tips &amp; Gratuities for guides, drivers, safari rangers &amp; hotel staff (approx. USD $50 per person).",
        "Minibar, in-room water bottles, hotel extras &amp; any add-ons not listed under inclusions.",
        "Optional activities &mdash; Cape Town helicopter ride, Mossel Bay Zipline, Bloukrans Bungy, Bloukrans Bridge Walk, Caledon Zipline, Robben Island, skydiving &amp; other optional sightseeing.",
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
        <div class="pr-sec-txt">&#8377;40,000 per person &nbsp;&middot;&nbsp; Payable at booking</div>
        <div style="font-family:'EB Garamond',serif;font-size:14pt;color:rgba(130,70,10,0.86);margin-top:1.5mm;line-height:1.4;font-style:italic;">
          &#9888;&nbsp; This booking amount is <strong>non-refundable</strong>.
        </div>
      </div>

      <div class="pr-sec">
        <div class="pr-sec-lbl">Step 2 &mdash; Final Payment &nbsp;<span style="font-size:10pt;letter-spacing:.06em;font-weight:400;color:rgba(30,20,5,0.58)">Due 45 days before departure</span></div>
        <div class="pr-sec-txt">
          <span style="display:block;margin-bottom:1.5mm;">&#10551;&nbsp; ZAR 33,000 per person &mdash; final balance</span>
          <span style="display:block;">&#10551;&nbsp; 5% GST + 2% TCS on full package value &mdash; payable during final payment</span>
        </div>
      </div>

      <div class="pr-sec">
        <div class="pr-sec-lbl">Approximate Breakdown &nbsp;<span style="font-size:10pt;letter-spacing:.06em;font-weight:400;color:rgba(30,20,5,0.58)">at 1 ZAR = &#8377;5.89</span></div>
        <div class="pr-sec-txt" style="font-size:16pt;line-height:1.70;">
          <span style="display:flex;justify-content:space-between;max-width:165mm;">
            <span>Booking Amount</span>
            <span>&#8377;40,000</span>
          </span>
          <span style="display:flex;justify-content:space-between;max-width:165mm;">
            <span>Final Payment <span style="font-size:12pt;color:rgba(30,20,5,0.58)">(ZAR 33,000)</span></span>
            <span>&#8377;1,94,370</span>
          </span>
          <span style="display:flex;justify-content:space-between;max-width:165mm;">
            <span>Package Value</span><span>&#8377;2,34,370</span>
          </span>
          <span style="display:flex;justify-content:space-between;max-width:165mm;">
            <span>5% GST</span><span>&#8377;11,719</span>
          </span>
          <span style="display:flex;justify-content:space-between;max-width:165mm;">
            <span>2% TCS</span><span>&#8377;4,687</span>
          </span>
          <span style="display:flex;justify-content:space-between;max-width:165mm;font-size:18pt;font-weight:700;margin-top:1.5mm;padding-top:2mm;border-top:.5px solid rgba(27,67,50,.22);">
            <span>Approx. Grand Total</span>
            <span style="color:#1B4332;">&#8377;2,50,776</span>
          </span>
        </div>
        <div style="font-family:'EB Garamond',serif;font-size:14pt;color:rgba(30,20,5,0.62);margin-top:1.5mm;line-height:1.4;">GST + TCS total: &#8377;16,406, payable during final payment. TCS is refundable / adjustable against tax liability via ITR filing.</div>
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
  <p style="font-family:'EB Garamond',serif;font-size:13.5pt;color:rgba(30,20,5,0.78);line-height:1.45;margin:0 0 5mm;">The following policy applies from the date of written cancellation received by Bidesh &amp; Beyond. The &#8377;40,000 booking amount is non-refundable under all circumstances.</p>

  <table style="width:100%;border-collapse:collapse;margin-bottom:5.5mm;">
    <thead>
      <tr>
        <th style="{TH}border-radius:3px 0 0 0;width:38%;">Cancellation Window</th>
        <th style="{TH}text-align:center;width:29%;white-space:nowrap;">&#8377;40,000 Booking</th>
        <th style="{TH}text-align:center;white-space:nowrap;border-radius:0 3px 0 0;">ZAR 33,000 Final</th>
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
      <p>Neutral-coloured clothing is recommended for game drives. Always follow ranger instructions and remain seated during safari drives unless instructed otherwise.</p>
    </li>
    <li>
      <strong>Weather &amp; Sea Conditions</strong>
      <p>Hermanus whale watching, Cape Peninsula cruises, kayaking, lilo and other coastal experiences depend on sea and weather conditions. Safe alternatives may be planned if required.</p>
    </li>
    <li>
      <strong>Optional Activities</strong>
      <p>The Cape Town helicopter ride and other adventure activities are optional, weather-dependent, and payable separately. Age, weight and safety restrictions may apply.</p>
    </li>
    <li>
      <strong>South Africa Visa</strong>
      <p>Indian passport holders require a visa for South Africa. Bidesh &amp; Beyond provides full visa processing. Submit passport scans and required documents at least 45 days before departure.</p>
    </li>
  </ul>
  <div class="ct">
    <div class="ct-l">Bookings &amp; Enquiries</div>
    <div class="ct-n">+91 7001347896</div>
    <div class="ct-s">Spaces are limited &nbsp;&middot;&nbsp; Bidesh and Beyond</div>
  </div>
</div>"""


def apply_dmc_overrides():
    sa_base.DAYS = DMC_DAYS
    sa_base.cover = cover
    sa_base.intro = intro
    sa_base.pricing = pricing
    sa_base.inclusions = inclusions
    sa_base.exclusions = exclusions
    sa_base.cancellation = cancellation
    sa_base.notes = notes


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


def build():
    apply_dmc_overrides()
    html = sa_v2.build()
    dmc_css = """
/* Hide the large center watermark on info pages for this Bidesh-only edition. */
.pricing .logo-wm, .inc .logo-wm, .canc .logo-wm, .notes .logo-wm { display:none !important; }
"""
    html = html.replace("</head>", f"<style>{dmc_css}{sa_ext.HOTEL_CSS}</style></head>", 1)

    print("Preparing hotel photos…")
    p = sa_ext.prep_hotel_photos()

    html = inject_after_day(html, "07", sa_ext.hotel_capetown(p))
    html = inject_after_day(html, "04", sa_ext.hotel_george(p))
    html = inject_after_day(html, "02", sa_ext.hotel_kruger(p))
    html = inject_after_day(html, "01", sa_ext.hotel_sandton(p))
    return html


async def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    print("Building South Africa DMC 17-26 Oct A4 v2 Extended HTML…")
    html = build()
    Path(TMP).write_text(html, encoding="utf-8")
    print("Rendering PDF…")
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 794, "height": 1123})
        await page.emulate_media(media="print")
        await page.goto(f"file://{TMP}", wait_until="domcontentloaded")
        await page.wait_for_timeout(2000)
        await page.pdf(path=OUT, width=ka4.W, height=ka4.H,
                       landscape=False, print_background=True,
                       margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        await browser.close()
        size = os.path.getsize(OUT)
        print(f"Done → {OUT}  ({size // 1024} KB)")


if __name__ == "__main__":
    asyncio.run(main())
