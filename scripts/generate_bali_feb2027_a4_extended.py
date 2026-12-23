"""February 12–20, 2027 edition of the existing Bali extended brochure."""
import asyncio
import re
import tempfile
from pathlib import Path

from playwright.async_api import async_playwright
import generate_bali_jan2027_a4_extended as jan
from bali_feb2027_archive import refresh_archives
from compress_bali_pdf import compress_pdf

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "output/bali/Bali with Nusa Penida - Bidesh and Beyond - Feb. 2027 - 85k.pdf"

COVER_CSS = """
.cover .cv-brand { font-weight:700 !important; color:#F3D780 !important; }
.cover .cv-pre { font-weight:600 !important; color:#F3D780 !important; }
.cover .cv-sub { font-weight:700 !important; color:#FFF5DB !important; }
.cover .cv-dest { font-weight:600 !important; color:#FFFFFF !important; }
.cover .cv-dates { font-weight:700 !important; color:#F3D780 !important; }
.cover .cv-host { font-weight:600 !important; color:#FFFFFF !important; }
.cover .cv-brand, .cover .cv-pre, .cover .cv-sub,
.cover .cv-dest, .cover .cv-dates, .cover .cv-host {
  text-shadow:1px 1px 0 rgba(0,0,0,.65) !important;
}
"""

DAY_LABEL_CSS = """
.day .d-lbl {
  background:rgba(5,28,38,.48) !important;
  color:#F5EDDC !important;
  font-weight:500 !important;
  letter-spacing:.12em !important;
  line-height:1.5 !important;
  padding:1.5mm 5mm !important;
  border:none !important;
  -webkit-text-stroke:0 !important;
  text-shadow:none !important;
  max-width:100%;
  box-sizing:border-box;
}
"""


def stay_page(location, title, subtitle, hero, details, footer):
    hotel_dir = (BASE / "images/bali/hotels").as_uri()
    hero_file, hero_alt = hero
    detail_images = "".join(
        f'<img class="ht-img" src="{hotel_dir}/{filename}" alt="{alt}">'
        for filename, alt in details
    )
    return (
        '<div class="page hotel-pg">'
        f'<img class="ht-logo" src="file://{jan.ext.bali.LOGO}" alt="">'
        f'<div class="ht-eyebrow">Your Stay &nbsp;&middot;&nbsp; {location}</div>'
        '<div class="ht-rule"></div>'
        f'<div class="ht-title">{title}</div>'
        f'<div class="ht-sub">{subtitle}</div>'
        f'<img class="ht-hero" src="{hotel_dir}/{hero_file}" alt="{hero_alt}" style="height:126mm">'
        f'<div class="ht-row">{detail_images}</div>'
        f'<div class="ht-attrs">{footer}</div>'
        '</div>'
    )


def build():
    jan.ext.ARC_DIR = (BASE / "images/bali/archive").as_posix()
    jan.ext.CACHE = (Path(tempfile.gettempdir()) / "bali_archive_cache_feb2027").as_posix()
    html = refresh_archives(jan.build(), jan.ext, BASE)
    html = html.replace('<div class="page">', '<div class="page cover">', 1)
    original_body = jan.ext.bali.DAYS[0][4]
    html = html.replace(original_body,
        "Your Bali journey begins at your departure airport, wherever you are in the world. "
        "We welcome travellers from across the globe, with most of our guests departing from "
        "Kolkata (CCU). Complete your check-in formalities and set off for the Island of Gods, "
        "ready to meet your fellow travellers in Bali and begin an unforgettable island adventure.")
    html = html.replace("Kolkata → Bali", "Worldwide Departures → Bali")
    html = html.replace("</head>", f"<style>{COVER_CSS}{DAY_LABEL_CSS}</style></head>", 1)
    html = html.replace("@import url('file:///Users/bickydutta/Brochure Generator/fonts/fonts.css');",
                        (BASE / "fonts/fonts.css").read_text(encoding="utf-8"))
    for day in range(9):
        html = html.replace(f"Jan {22 + day}, 2027", f"Feb {12 + day:02d}, 2027")
    # Resort and suite photos from Louvre Hotels, with the pool deck from Expedia.
    bali_property_page = stay_page(
        "Bali",
        "A Garden Retreat in Kuta",
        "Tropical gardens and a pool at the heart of the resort",
        ("jineng-resort.jpg", "Elevated view of the resort courtyard and gardens"),
        (
            ("jineng-courtyard.jpg", "Garden courtyard and Balinese-inspired resort architecture"),
            ("jineng-pool.jpg", "Outdoor pool with loungers and umbrellas"),
        ),
        "Tropical Gardens &nbsp;&middot;&nbsp; Outdoor Pool &nbsp;&middot;&nbsp; 5 Nights",
    )
    bali_room_page = stay_page(
        "Bali",
        "Room to Unwind",
        "A restful bedroom and a place to put your feet up",
        ("jineng-bedroom.jpg", "Bedroom with a view into the sitting area"),
        (
            ("jineng-lounge.jpg", "Sitting area with a sofa and daybed"),
            ("jineng-bathroom.jpg", "Bathroom vanity and mirror"),
        ),
        "Bedroom &nbsp;&middot;&nbsp; Sitting Area &nbsp;&middot;&nbsp; Bathroom",
    )
    original_bali_stay = jan.ext.bali.hotel_stay_bali()
    assert html.count(original_bali_stay) == 1
    html = html.replace(original_bali_stay, bali_property_page + bali_room_page, 1)

    # Overhead photos: Expedia. Dusk aerial: Pramana Experience.
    property_page = stay_page(
        "Nusa Penida",
        "Where the Island Meets the Sea",
        "A beachfront retreat in Suana, Nusa Penida",
        ("seven-dreams-aerial.jpg", "Overhead view of the resort and beachfront"),
        (
            ("seven-dreams-aerial-dusk.jpg", "Aerial view of the beachfront and resort at dusk"),
            ("seven-dreams-aerial-pool.jpg", "Overhead view of the main pool and deck"),
        ),
        "Beachfront &nbsp;&middot;&nbsp; Main Pool &nbsp;&middot;&nbsp; 2 Nights",
    )
    # Bedroom: Expedia. Terrace and bathroom: Meiers Weltreisen's Garden Villa gallery.
    villa_page = stay_page(
        "Nusa Penida",
        "Slow Mornings by the Garden",
        "A canopy bed and a shaded terrace",
        ("seven-dreams-garden-bedroom.jpg", "Villa bedroom with a canopy bed and garden view"),
        (
            ("seven-dreams-garden-terrace.jpg", "Covered villa terrace overlooking the garden"),
            ("seven-dreams-garden-bathroom.jpg", "Villa bathroom"),
        ),
        "Bedroom &nbsp;&middot;&nbsp; Garden Terrace &nbsp;&middot;&nbsp; Bathroom",
    )
    original_stay = jan.ext.bali.hotel_stay_nusa_penida()
    assert html.count(original_stay) == 1
    html = html.replace(original_stay, property_page + villa_page, 1)
    replacements = [
        ("Jan 22 &ndash; Jan 30, 2027", "Feb 12 &ndash; Feb 20, 2027"),
        ("Jan 22 &ndash; Feb 20, 2027", "Feb 12 &ndash; Feb 20, 2027"),
        ("Jan 2027", "Feb 2027"),
        ("January", "February"),
        ("Free Day &amp; Grand Farewell", "Free Day &amp; Farewell Dinner"),
        (
            "Grand Farewell Gala Dinner — music, dancing, laughter, and memories for a lifetime.",
            "farewell dinner.",
        ),
        (
            "Grand Gala Dinner with music &amp; dancing &mdash; a joyful celebration of an unforgettable journey.",
            "Share a final meal with the group.",
        ),
        ("Grand Farewell Gala Dinner on Day 7", "farewell dinner on Day 7"),
        ("$550 USD", "$530 USD"),
        ("~$275 refundable", "~$265 refundable"),
        ("at &#8377;97.5 / USD", "at &#8377;94 / USD"),
        ("&#8377;83,625", "&#8377;79,820"),
        ("&#8377;4,181", "&#8377;3,991"),
        ("&#8377;1,756", "&#8377;1,676"),
        ("&#8377;89,562", "&#8377;85,487"),
        ("file:///Users/bickydutta/Brochure Generator", BASE.as_uri()),
    ]
    for old, new in replacements:
        html = html.replace(old, new)
    html = re.sub(r"file://([A-Za-z]:/)", r"file:///\1", html)
    assert not any(old in html for old in ("Jan ", "January", "2026", "97.5 / USD", "/Users/bickydutta"))
    return html


async def main():
    html_path = Path(tempfile.gettempdir()) / "bali_feb2027_a4.html"
    html_path.write_text(build(), encoding="utf-8")
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel="chrome")
        page = await browser.new_page(viewport={"width": 794, "height": 1123})
        await page.emulate_media(media="print")
        await page.goto(html_path.as_uri(), wait_until="networkidle")
        await page.evaluate("document.fonts.ready")
        broken = await page.locator("img").evaluate_all("imgs => imgs.filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src)")
        if broken:
            raise RuntimeError(f"Missing images: {broken}")
        await page.pdf(path=str(OUT), width="210mm", height="297mm", print_background=True,
                       margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        print(f"Created {OUT}")
        await browser.close()
    compress_pdf(OUT)


if __name__ == "__main__":
    asyncio.run(main())
