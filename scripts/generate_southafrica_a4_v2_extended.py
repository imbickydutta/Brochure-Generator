#!/usr/bin/env python3
"""South Africa A4 v2 Extended — light theme + archive-ready.
Wraps generate_southafrica_a4_v2 (light theme). Archive pages are identical
to v1 extended structure; add photos to ARCHIVE_PAGES when available.
"""
import asyncio, os, re
from pathlib import Path
from playwright.async_api import async_playwright
import generate_southafrica_a4_v2 as sa4
import generate_kenya_a4 as ka4

BASE  = "/Users/bickydutta/Brochure Generator"
OUT   = f"{BASE}/output/southafrica/South_Africa_A4_v2_Extended.pdf"
TMP   = "/private/tmp/southafrica_a4_v2_ext.html"
CACHE = "/private/tmp/southafrica_archive_cache_v1"

PHOTOS_DIR = f"{BASE}/images/southafrica/archive"
LOGO       = f"{BASE}/images/kenya/logov3_nobg_600.png"

METADATA = {}

ARCHIVE_PAGES = []

HOTEL_DIR   = f"{BASE}/images/southafrica/hotels"
HOTEL_CACHE = "/private/tmp/southafrica_hotel_cache_v1"

HOTEL_CSS = """
/* ── Stellenbosch accommodation page ─────────────────────── */
.hotel-pg {
  background: #F5EDDF;
  display: flex; flex-direction: column;
  padding: 8mm 12mm 14mm;
  position: relative; overflow: hidden;
}
.ht-logo {
  position: absolute; top: 8mm; right: 12mm;
  width: 14mm; height: 14mm; object-fit: contain; opacity: 0.18;
}
.ht-eyebrow {
  font-family: 'Cinzel', serif; font-size: 7pt;
  letter-spacing: .50em; color: #B45309;
  text-transform: uppercase; text-align: center; margin-bottom: 2.5mm;
}
.ht-rule {
  width: 35mm; height: .5px; margin: 0 auto 4mm;
  background: linear-gradient(to right, transparent, rgba(180,83,9,0.55), transparent);
}
.ht-title {
  font-family: 'Cinzel Decorative', serif; font-size: 19pt; font-weight: 700;
  color: #1B4332; text-align: center; letter-spacing: .04em;
  line-height: 1.15; margin-bottom: 2.5mm;
}
.ht-sub {
  font-family: 'EB Garamond', serif; font-size: 13pt; font-style: italic;
  color: rgba(30,20,5,0.62); text-align: center;
  line-height: 1.45; margin-bottom: 5mm;
}
.ht-hero {
  width: 100%; height: 85mm; object-fit: cover;
  display: block; margin-bottom: 3.5mm;
}
.ht-row { display: flex; gap: 3mm; margin-bottom: 3.5mm; overflow: hidden; }
.ht-img  { flex: 1; min-width: 0; width: 0; height: 60mm; object-fit: cover; display: block; }
.ht-wide { width: 100%; height: 72mm; object-fit: cover; display: block; margin-bottom: 3.5mm; }
.ht-attrs {
  font-family: 'Cinzel', serif; font-size: 7.5pt;
  letter-spacing: .22em; color: #B45309;
  text-transform: uppercase; text-align: center;
  margin-top: 1mm;
}
"""

ARCHIVE_CSS = """
.archive-pg {
  background: #F5EDDF;
  display: flex; flex-direction: column;
  padding: 6mm 12mm 12mm;
  position: relative; overflow: hidden;
}
.arc-glow {
  position: absolute; inset: 0;
  background: radial-gradient(ellipse at 50% 35%, #EDE0C8 0%, #D8C8A8 70%);
}
.arc-wm {
  position: absolute; top: 8mm; right: 8mm;
  width: 18mm; height: 18mm; object-fit: contain;
  opacity: 0.18; z-index: 5;
}
.arc-hdr {
  position: relative; z-index: 10; text-align: center;
  margin-bottom: 3mm; padding-bottom: 2mm;
  border-bottom: .5px solid rgba(27,67,50,.30);
  flex-shrink: 0;
}
.arc-eyebrow {
  font-family: 'Cinzel', serif; font-size: 7pt;
  letter-spacing: .50em; color: #1B4332;
  text-transform: uppercase; margin-bottom: 1.5mm;
}
.arc-subtitle {
  font-family: 'EB Garamond', serif; font-size: 14pt;
  color: rgba(30,20,5,.70); font-style: italic;
}
.arc-grid {
  position: relative; z-index: 10;
  flex: 1; display: flex; flex-direction: column; gap: 5mm;
  overflow: visible;
}
.arc-row { display: flex; gap: 5mm; justify-content: center; align-items: flex-start; }
.postcard {
  flex: 1; background: #FAFAF7;
  padding: 3mm 3mm 2mm;
  box-shadow: 1px 3px 7px rgba(0,0,0,.18);
  position: relative; min-width: 0;
}
.postcard.centered  { flex: 0 0 78%; max-width: 78%; }
.postcard.fullwidth { flex: 0 0 100%; max-width: 100%; }
.pc-inner { position: relative; overflow: hidden; line-height: 0; }
.pc-photo { width: 100%; display: block; object-fit: cover; }
.pc-meta {
  font-family: 'EB Garamond', serif;
  font-size: 7pt; font-style: italic; color: #5A4A30;
  text-align: center; padding: 1.5mm 2mm 0.5mm;
  line-height: 1.2; letter-spacing: 0.03em;
}
"""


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


def prep_photos():
    import subprocess
    from PIL import Image as PILImage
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
                src = f"{PHOTOS_DIR}/{fname}"
                if fname.upper().endswith(".HEIC"):
                    jpg_name = fname.rsplit(".", 1)[0] + ".jpg"
                    dst = f"{CACHE}/{jpg_name}"
                    if not os.path.exists(dst):
                        tmp_jpg = f"{CACHE}/_tmp_{jpg_name}"
                        subprocess.run(
                            ["sips", "-s", "format", "jpeg", "-s", "formatOptions", "90",
                             src, "--out", tmp_jpg],
                            check=True, capture_output=True
                        )
                        img = PILImage.open(tmp_jpg).convert("RGB")
                        img.thumbnail((900, 900), PILImage.LANCZOS)
                        img.save(dst, "JPEG", quality=78, optimize=True)
                        os.remove(tmp_jpg)
                else:
                    jpg_name = fname.rsplit(".", 1)[0] + ".jpg"
                    dst = f"{CACHE}/{jpg_name}"
                    if not os.path.exists(dst):
                        img = PILImage.open(src).convert("RGB")
                        img.thumbnail((900, 900), PILImage.LANCZOS)
                        img.save(dst, "JPEG", quality=78, optimize=True)
                paths[fname] = dst
    return paths


def make_card(item, photo_paths):
    fname, tilt, h_mm = item[0], item[1], item[2]
    variant = item[3] if len(item) > 3 else None
    obj_pos = item[4] if len(item) > 4 else "center"
    path    = photo_paths[fname]
    cls     = f'postcard {variant}' if variant in ("centered", "fullwidth") else 'postcard'
    meta    = METADATA.get(fname, "")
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
    logo_img  = f'<img class="arc-wm" src="file://{LOGO}" alt="">'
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


def prep_hotel_photos():
    from PIL import Image as PILImage
    os.makedirs(HOTEL_CACHE, exist_ok=True)
    files = [
        # Stellenbosch — Asara Wine Estate
        ("Asara Wine Estate & Hotel.webp",     "hotel_1.jpg"),
        ("Asara Wine Estate & Hotel - 2.webp", "hotel_2.jpg"),
        ("Asara Wine Estate & Hotel - 3.webp", "hotel_3.jpg"),
        ("Asara Wine Estate & Hotel - 4.webp", "hotel_4.jpg"),
        # Kruger / Hazyview
        ("Kruger park lodge hazyview.webp",    "kruger_1.jpg"),
        ("Kruger park lodge hazyview 4.webp",  "kruger_2.jpg"),
        ("Kruger park lodge hazyview 3.webp",  "kruger_3.jpg"),
        ("Kruger park lodge hazyview 2.webp",  "kruger_4.jpg"),
        # Sandton, Johannesburg
        ("Radisson Blu Hotel, Sandton Johannesburg.webp",   "sandton_1.jpg"),
        ("Radisson Blu Hotel, Sandton Johannesburg 3.webp", "sandton_2.jpg"),
        ("Radisson Blu Hotel, Sandton Johannesburg 4.webp", "sandton_3.jpg"),
        ("Radisson Blu Hotel, Sandton Johannesburg 2.webp", "sandton_4.jpg"),
        # George — Garden Route
        ("Protea Hotel George King - George 4.png",  "george_4.jpg"),
        ("Protea Hotel George King - George 2.webp", "george_1.jpg"),
        ("Protea Hotel George King - George 3.webp", "george_2.jpg"),
        ("Protea Hotel George King - George.webp",   "george_3.jpg"),
        # Cape Town Foreshore
        ("Radisson Hotel Cape Town Foreshore 2.webp",               "capetown_1.jpg"),
        ("Radisson Hotel Cape Town Foreshore .webp",                "capetown_2.jpg"),
        ("Radisson Hotel Cape Town Foreshore View from Hotel.webp", "capetown_3.jpg"),
        ("Radisson Hotel Cape Town Foreshore 3.webp",               "capetown_4.jpg"),
    ]
    paths = {}
    for src_name, dst_name in files:
        dst = f"{HOTEL_CACHE}/{dst_name}"
        if not os.path.exists(dst):
            img = PILImage.open(f"{HOTEL_DIR}/{src_name}").convert("RGB")
            img.thumbnail((1200, 1200), PILImage.LANCZOS)
            img.save(dst, "JPEG", quality=80, optimize=True)
        paths[dst_name] = dst
    return paths


def hotel_stellenbosch(p):
    return (
        '<div class="page hotel-pg">'
        f'<img class="ht-logo" src="file://{LOGO}" alt="">'
        '<div class="ht-eyebrow">Your Stay &nbsp;&middot;&nbsp; Stellenbosch</div>'
        '<div class="ht-rule"></div>'
        '<div class="ht-title">A Vineyard Estate Retreat</div>'
        '<div class="ht-sub">Nestled among rolling vineyards with panoramic views of the Stellenbosch Mountains'
        ' — a boutique wine estate where luxury meets the timeless rhythm of the Winelands</div>'
        f'<img class="ht-hero" src="file://{p["hotel_1.jpg"]}" alt="" style="object-position:center 58%">'
        '<div class="ht-row">'
        f'<img class="ht-img" src="file://{p["hotel_2.jpg"]}" alt="" style="object-position:center 38%">'
        f'<img class="ht-img" src="file://{p["hotel_3.jpg"]}" alt="" style="object-position:center 45%">'
        '</div>'
        f'<img class="ht-wide" src="file://{p["hotel_4.jpg"]}" alt="" style="object-position:center 40%">'
        '<div class="ht-attrs">Boutique Wine Estate &nbsp;&middot;&nbsp; Pool &amp; Terrace &nbsp;&middot;&nbsp; Vineyard Views &nbsp;&middot;&nbsp; Mountain Backdrop</div>'
        '</div>'
    )


def hotel_kruger(p):
    return (
        '<div class="page hotel-pg">'
        f'<img class="ht-logo" src="file://{LOGO}" alt="">'
        '<div class="ht-eyebrow">Your Stay &nbsp;&middot;&nbsp; Hazyview · Mpumalanga</div>'
        '<div class="ht-rule"></div>'
        '<div class="ht-title">A Riverside Safari Lodge</div>'
        '<div class="ht-sub">Set on the banks of a river deep in the Mpumalanga bushveld — where impala'
        ' and nyala roam the grounds freely and the African night comes alive around the fire</div>'
        f'<img class="ht-hero" src="file://{p["kruger_1.jpg"]}" alt="" style="object-position:center 55%">'
        '<div class="ht-row">'
        f'<img class="ht-img" src="file://{p["kruger_2.jpg"]}" alt="" style="object-position:center 48%">'
        f'<img class="ht-img" src="file://{p["kruger_3.jpg"]}" alt="" style="object-position:center 42%">'
        '</div>'
        f'<img class="ht-wide" src="file://{p["kruger_4.jpg"]}" alt="" style="object-position:center 50%">'
        '<div class="ht-attrs">Riverside Setting &nbsp;&middot;&nbsp; Wildlife on Grounds &nbsp;&middot;&nbsp; Thatched Chalets &nbsp;&middot;&nbsp; Safari Base</div>'
        '</div>'
    )


def hotel_sandton(p):
    return (
        '<div class="page hotel-pg">'
        f'<img class="ht-logo" src="file://{LOGO}" alt="">'
        '<div class="ht-eyebrow">Your Stay &nbsp;&middot;&nbsp; Sandton · Johannesburg</div>'
        '<div class="ht-rule"></div>'
        '<div class="ht-title">An Urban Skyline Retreat</div>'
        '<div class="ht-sub">Perched above Johannesburg\'s premier business and leisure district — a rooftop'
        ' infinity pool overlooking the glittering city skyline, with floor-to-ceiling dining and the energy'
        ' of Sandton at your feet</div>'
        f'<img class="ht-hero" src="file://{p["sandton_1.jpg"]}" alt="" style="object-position:center 50%">'
        '<div class="ht-row">'
        f'<img class="ht-img" src="file://{p["sandton_4.jpg"]}" alt="" style="object-position:center 45%">'
        f'<img class="ht-img" src="file://{p["sandton_3.jpg"]}" alt="" style="object-position:center 40%">'
        '</div>'
        f'<img class="ht-wide" src="file://{p["sandton_2.jpg"]}" alt="" style="object-position:center 45%">'
        '<div class="ht-attrs">Rooftop Infinity Pool &nbsp;&middot;&nbsp; City Skyline Views &nbsp;&middot;&nbsp; Contemporary Design &nbsp;&middot;&nbsp; Sandton District</div>'
        '</div>'
    )


def hotel_george(p):
    return (
        '<div class="page hotel-pg">'
        f'<img class="ht-logo" src="file://{LOGO}" alt="">'
        '<div class="ht-eyebrow">Your Stay &nbsp;&middot;&nbsp; George · Garden Route</div>'
        '<div class="ht-rule"></div>'
        '<div class="ht-title">A Garden Route Heritage Stay</div>'
        '<div class="ht-sub">Cape Dutch gabled cottages set in manicured gardens beneath the Outeniqua'
        ' Mountains — a classic Garden Route retreat where heritage architecture meets the warmth'
        ' of the southern Cape</div>'
        f'<img class="ht-hero" src="file://{p["george_4.jpg"]}" alt="" style="object-position:center 50%">'
        '<div class="ht-row">'
        f'<img class="ht-img" src="file://{p["george_1.jpg"]}" alt="" style="object-position:center 48%">'
        f'<img class="ht-img" src="file://{p["george_2.jpg"]}" alt="" style="object-position:center 40%">'
        '</div>'
        f'<img class="ht-wide" src="file://{p["george_3.jpg"]}" alt="" style="object-position:center 45%">'
        '<div class="ht-attrs">Cape Dutch Heritage &nbsp;&middot;&nbsp; Outeniqua Mountain Views &nbsp;&middot;&nbsp; Garden Setting &nbsp;&middot;&nbsp; Pool &amp; Deck</div>'
        '</div>'
    )


def hotel_capetown(p):
    return (
        '<div class="page hotel-pg">'
        f'<img class="ht-logo" src="file://{LOGO}" alt="">'
        '<div class="ht-eyebrow">Your Stay &nbsp;&middot;&nbsp; Cape Town Foreshore</div>'
        '<div class="ht-rule"></div>'
        '<div class="ht-title">Table Mountain at Your Doorstep</div>'
        '<div class="ht-sub">A contemporary city hotel in the heart of the Foreshore — rooftop bar with'
        ' unobstructed views of Table Mountain and the glittering city bowl, steps from the V&amp;A'
        ' Waterfront and Cape Town\'s finest attractions</div>'
        f'<img class="ht-hero" src="file://{p["capetown_1.jpg"]}" alt="" style="object-position:center 48%">'
        '<div class="ht-row">'
        f'<img class="ht-img" src="file://{p["capetown_2.jpg"]}" alt="" style="object-position:center 45%">'
        f'<img class="ht-img" src="file://{p["capetown_3.jpg"]}" alt="" style="object-position:center 42%">'
        '</div>'
        f'<img class="ht-wide" src="file://{p["capetown_4.jpg"]}" alt="" style="object-position:center 8%">'
        '<div class="ht-attrs">Table Mountain Views &nbsp;&middot;&nbsp; Rooftop Bar &nbsp;&middot;&nbsp; City Centre Location &nbsp;&middot;&nbsp; Contemporary Design</div>'
        '</div>'
    )


def build():
    html = sa4.build()
    html = html.replace("</head>", f"<style>{HOTEL_CSS}{ARCHIVE_CSS}</style></head>", 1)

    print("Preparing hotel photos…")
    p = prep_hotel_photos()

    # Inject in reverse day order to avoid position shifts
    html = inject_after_day(html, "08", hotel_capetown(p))
    html = inject_after_day(html, "07", hotel_stellenbosch(p))
    html = inject_after_day(html, "04", hotel_george(p))
    html = inject_after_day(html, "03", hotel_sandton(p))
    html = inject_after_day(html, "01", hotel_kruger(p))

    if not ARCHIVE_PAGES:
        return html

    print("Preparing archive photos…")
    photo_paths = prep_photos()
    arc_pages = {
        day: make_archive_page(subtitle, rows, photo_paths)
        for subtitle, day, rows in ARCHIVE_PAGES
    }
    for day in sorted(arc_pages.keys(), reverse=True):
        html = inject_after_day(html, day, arc_pages[day])

    return html


async def main():
    print("Building South Africa A4 v2 Extended HTML…")
    html = build()
    Path(TMP).write_text(html, encoding="utf-8")
    print("Rendering PDF…")
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page   = await browser.new_page(viewport={"width": 794, "height": 1123})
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
