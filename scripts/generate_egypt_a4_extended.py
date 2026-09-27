#!/usr/bin/env python3
"""Egypt A4 Brochure — Extended with 'From Our Archives' postcard pages.
Injects 4 collage pages built from real group photos (HEIC converted on-the-fly
via sips) into the base Egypt A4 document.
"""
import asyncio, os, re, subprocess
from pathlib import Path
from PIL import Image as PILImage
from playwright.async_api import async_playwright
import generate_egypt_a4 as ea4

BASE  = "/Users/bickydutta/Brochure Generator"
OUT   = f"{BASE}/output/egypt/Egypt_A4_Extended.pdf"
TMP   = "/private/tmp/egypt_a4_ext.html"
CACHE = "/private/tmp/egypt_archive_cache_v1"

PHOTOS_DIR = f"{BASE}/images/egypt/archive"
LOGO       = f"{BASE}/images/kenya/logov3_nobg.png"

# Short label shown below each postcard image
METADATA = {
    "IMG_8708.HEIC":  "Aswan · Essence & Oil Gallery",
    "IMG_8718.HEIC":  "Giza · The Great Pyramid",
    "IMG_8721.HEIC":  "Giza · At the Pyramids",
    "IMG_8728.HEIC":  "Giza · Camel Caravan",
    "IMG_8730.HEIC":  "Giza · Full Group Camel Ride",
    "IMG_8734.HEIC":  "Giza · Desert Ride",
    "IMG_8745.HEIC":  "Giza · All Pyramids in Frame",
    "IMG_8751.HEIC":  "Giza · Four on Camels",
    "IMG_8809.HEIC":  "Luxor · Sunrise with Balloons",
    "IMG_8819.HEIC":  "Luxor · Balloon Morning, Three Amigos",
    "IMG_8840.HEIC":  "Alexandria · Bibliotheca Alexandrina",
    "IMG_8843.HEIC":  "Alexandria · Bibliotheca Alexandrina Interior",
}

# Each archive page: (subtitle, inject_after_day, rows)
# row item: (filename, tilt_deg, h_mm [, "centered"])
# Skipped duplicates: 8721 (≈8718), 8730 (≈8728), 8734 (≈8728/8745)
ARCHIVE_PAGES = [
    ("Giza &amp; The Pyramids", "03", [
        [("IMG_8718.HEIC", -1.5, 105),
         ("IMG_8745.HEIC",  1.8, 105)],
        [("IMG_8728.HEIC", -1.2, 105),
         ("IMG_8751.HEIC",  1.5, 105)],
    ]),
    ("Aswan &amp; Luxor Sunrise", "07", [
        [("IMG_8708.HEIC",  1.4, 105),
         ("IMG_8819.HEIC", -1.7, 105)],
        [("IMG_8809.HEIC",  0.6, 100)],
    ]),
    ("Bibliotheca Alexandrina", "02", [
        [("IMG_8840.HEIC", -1.5, None, "centered")],
        [("IMG_8843.HEIC",  2.0, None, "centered")],
    ]),
]

ARCHIVE_CSS = """
/* ── From Our Archives collage pages ─────────────────────────────── */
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
.pc-inner {
  position: relative; overflow: hidden; line-height: 0;
}
.pc-photo {
  width: 100%; display: block; object-fit: cover;
}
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
    """Convert HEIC → JPEG via sips, then resize with PIL into CACHE."""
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
                src_heic = f"{PHOTOS_DIR}/{fname}"
                jpg_name = fname.replace(".HEIC", ".jpg")
                dst = f"{CACHE}/{jpg_name}"
                if not os.path.exists(dst):
                    # First convert HEIC → tmp JPEG via sips
                    tmp_jpg = f"{CACHE}/_tmp_{jpg_name}"
                    subprocess.run(
                        ["sips", "-s", "format", "jpeg", "-s", "formatOptions", "90",
                         src_heic, "--out", tmp_jpg],
                        check=True, capture_output=True
                    )
                    # Then resize with PIL
                    img = PILImage.open(tmp_jpg).convert("RGB")
                    img.thumbnail((1200, 1200), PILImage.LANCZOS)
                    img.save(dst, "JPEG", quality=85, optimize=True)
                    os.remove(tmp_jpg)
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
    fname  = item[0]
    tilt   = item[1]
    h_mm   = item[2]
    centered = len(item) > 3 and item[3] == "centered"
    obj_pos  = item[4] if len(item) > 4 else "center"
    path  = photo_paths[fname]
    cls   = 'postcard centered' if centered else 'postcard'
    meta  = METADATA.get(fname, "")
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


def build():
    print("Converting & resizing archive photos…")
    photo_paths = prep_photos()

    print("Building base Egypt A4 HTML…")
    html = ea4.build()

    html = html.replace("</head>", f"<style>{ARCHIVE_CSS}</style></head>", 1)

    arc_pages = {
        day: make_archive_page(subtitle, rows, photo_paths)
        for subtitle, day, rows in ARCHIVE_PAGES
    }

    # Inject in reverse order so earlier injections don't shift later positions
    for day in ["07", "03", "02"]:
        html = inject_after_day(html, day, arc_pages[day])

    return html


async def main():
    html = build()
    Path(TMP).write_text(html, encoding="utf-8")
    print("Rendering PDF…")
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page   = await browser.new_page(viewport={"width": 794, "height": 1123})
        await page.emulate_media(media="print")
        await page.goto(f"file://{TMP}", wait_until="domcontentloaded")
        await page.wait_for_timeout(2000)
        await page.pdf(path=OUT, width=ea4.W, height=ea4.H,
                       landscape=False, print_background=True,
                       margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        await browser.close()
        size = os.path.getsize(OUT)
        print(f"Done → {OUT}  ({size // 1024} KB)")


if __name__ == "__main__":
    asyncio.run(main())
