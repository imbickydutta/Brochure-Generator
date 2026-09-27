#!/usr/bin/env python3
"""Bali Brochure — A4 Extended.
Adds 3 'From Our Archives' postcard collage pages using real group photos
from previous Bali trips. Injected after Days 01, 05, 06.
Light tropical theme: archive pages use soft aqua canvas + teal accents.
"""
import asyncio, os, re
from pathlib import Path
from PIL import Image as PILImage
from playwright.async_api import async_playwright
import generate_bali_a4 as bali
import generate_kenya_a4 as a4

BASE    = "/Users/bickydutta/Brochure Generator"
OUT     = f"{BASE}/output/bali/Bali_A4_Extended.pdf"
TMP     = "/private/tmp/bali_a4_ext.html"
CACHE   = "/private/tmp/bali_archive_cache_v1"
ARC_DIR = f"{BASE}/images/bali/archive"
LOGO    = f"{BASE}/images/kenya/logov3_nobg_600.png"

# Short metadata shown below each photo in the white postcard border
METADATA = {
    "IMG_8514.JPG": "Kolkata &middot; Departure Day",
    "IMG_8534.JPG": "Bali &middot; Arrival with Garlands",
    "IMG_8579.JPG": "Bali &middot; First Moments on the Island",
    "IMG_8735.JPG": "Kintamani &middot; Mount Batur Panorama",
    "IMG_8765.JPG": "Kintamani &middot; Mount Batur Views",
    "IMG_8769.JPG": "Kintamani &middot; Volcanic Backdrop",
    "IMG_9870.JPG": "Nusa Penida &middot; Pool Day Afternoon",
    "IMG_9907.JPG": "Bali &middot; Farewell Dinner Celebrations",
}

# Each archive page: (subtitle, inject_after_day, rows)
# Each row: list of (fname, tilt_deg, h_mm, obj_pos [, centered=True])
# obj_pos: CSS object-position value — carefully chosen to keep faces visible
ARCHIVE_PAGES = [
    ("Beginnings &mdash; Kolkata to Bali", "01", [
        [("IMG_8514.JPG", -1.2,  90, "center 65%")],          # Landscape, people in lower half
        [("IMG_8534.JPG",  2.0, 115, "center 40%"),            # Portrait, temple arch + people
         ("IMG_8579.JPG", -1.8, 115, "center 40%")],           # Portrait, smaller group
    ]),
    ("Nusa Penida Memories", "05", [
        [("IMG_9870.JPG", -1.5, 110, "center 35%")],           # Landscape pool, faces in upper half
        [("IMG_9907.JPG",  1.2, 110, "center top")],           # Landscape dinner, raised arm at top
    ]),
    ("Together in Bali", "06", [
        [("IMG_8735.JPG",  0.8, 115, "center 55%", True)],     # Portrait, full group Kintamani, centered
        [("IMG_8765.JPG", -2.0, 105, "center 60%"),            # Portrait, ladies Kintamani
         ("IMG_8769.JPG",  1.5, 105, "center 60%")],           # Portrait, ladies alt angle
    ]),
]

ARCHIVE_CSS = """
/* ── From Our Archives — Bali edition (light aqua canvas) ────────────── */
.archive-pg {
  background: #EBF6FA;
  display: flex; flex-direction: column;
  padding: 10mm 12mm 18mm;
  position: relative; overflow: hidden;
}
.arc-glow {
  position: absolute; inset: 0;
  background: radial-gradient(ellipse at 50% 30%,
    rgba(255,255,255,0.85) 0%,
    rgba(209,239,247,0.40) 55%,
    rgba(190,228,240,0.20) 100%);
}
.arc-wm {
  position: absolute; top: 8mm; right: 8mm;
  width: 18mm; height: 18mm; object-fit: contain;
  opacity: 0.18; z-index: 5;
}
.arc-hdr {
  position: relative; z-index: 10; text-align: center;
  margin-bottom: 5mm; padding-bottom: 3mm;
  border-bottom: .5px solid rgba(10,110,138,.30);
  flex-shrink: 0;
}
.arc-eyebrow {
  font-family: 'Cinzel', serif; font-size: 7pt;
  letter-spacing: .50em; color: #0A6E8A;
  text-transform: uppercase; margin-bottom: 1.5mm;
}
.arc-subtitle {
  font-family: 'EB Garamond', serif; font-size: 14pt;
  color: rgba(5,40,55,0.70); font-style: italic;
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
/* Postcard frame — white border with teal-tinted shadow */
.postcard {
  flex: 1;
  background: #FFFFFF;
  padding: 3mm 3mm 2mm;
  box-shadow: 1px 3px 8px rgba(10,110,138,0.18);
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
/* Short metadata line below image in white postcard border */
.pc-meta {
  font-family: 'EB Garamond', serif;
  font-size: 7pt; font-style: italic;
  color: #2A4A5A;
  text-align: center;
  padding: 1.5mm 2mm 0.5mm;
  line-height: 1.2;
  letter-spacing: 0.03em;
}
"""


def prep_photos():
    """Resize and cache all archive photos from ARC_DIR as compressed JPEGs."""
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
                jpg_name = os.path.splitext(fname)[0] + ".jpg"
                dst = f"{CACHE}/{jpg_name}"
                if not os.path.exists(dst):
                    img = PILImage.open(f"{ARC_DIR}/{fname}").convert("RGB")
                    img.thumbnail((1000, 1000), PILImage.LANCZOS)
                    img.save(dst, "JPEG", quality=85, optimize=True)
                    print(f"  Cached {fname} → {os.path.getsize(dst) // 1024} KB")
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
        print(f"  Warning: day {day_num} not found — skipping archive page")
        return html
    page_start = html.rfind('<div class="page', 0, m.start())
    end = find_page_end(html, page_start)
    return html[:end] + new_html + html[end:]


def make_card(item, photo_paths):
    fname   = item[0]
    tilt    = item[1]
    h_mm    = item[2]
    obj_pos = item[3] if len(item) > 3 else "center center"
    centered = len(item) > 4 and item[4] is True
    path = photo_paths[fname]
    cls = 'postcard centered' if centered else 'postcard'
    meta = METADATA.get(fname, "")
    meta_html = f'<div class="pc-meta">{meta}</div>' if meta else ""
    if h_mm is None:
        img_style = "width:100%;height:auto;display:block"
    else:
        img_style = f"height:{h_mm}mm;object-fit:cover;object-position:{obj_pos}"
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


def build():
    print("Resizing archive photos…")
    photo_paths = prep_photos()

    print("Building base Bali HTML…")
    html = bali.build()

    # Inject archive CSS
    html = html.replace("</head>", f"<style>{ARCHIVE_CSS}</style></head>", 1)

    # Build archive pages keyed by day
    arc_pages = {
        day: make_archive_page(subtitle, rows, photo_paths)
        for subtitle, day, rows in ARCHIVE_PAGES
    }

    # Inject in reverse order so earlier injections don't shift positions
    for day in ["06", "05", "01"]:
        print(f"  Injecting archive page after Day {day}…")
        html = inject_after_day(html, day, arc_pages[day])

    return html


async def main():
    html = build()
    Path(TMP).write_text(html, encoding="utf-8")
    print("Rendering Bali A4 Extended PDF…")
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
