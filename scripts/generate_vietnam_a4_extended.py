#!/usr/bin/env python3
"""Vietnam A4 Brochure — Extended.
Thin wrapper around generate_vietnam_a4.py, ready to accept 'From Our Archives'
postcard collage pages once group photos are available.

To add archive pages:
  1. Place JPEG/HEIC group photos in images/vietnam/archive/
  2. Add entries to ARCHIVE_PAGES (same format as Egypt extended)
  3. Populate METADATA with captions
  4. The inject_after_day / make_archive_page helpers are already here and ready.
"""
import asyncio, os, re
from pathlib import Path
from playwright.async_api import async_playwright
import generate_vietnam_a4 as va4
import generate_kenya_a4 as ka4

BASE  = "/Users/bickydutta/Brochure Generator"
OUT   = f"{BASE}/output/vietnam/Vietnam_A4_Extended.pdf"
TMP   = "/private/tmp/vietnam_a4_ext.html"
CACHE = "/private/tmp/vietnam_archive_cache_v1"

PHOTOS_DIR = f"{BASE}/images/vietnam/archive"
LOGO       = f"{BASE}/images/kenya/logov3_nobg_600.png"

# ── Group photo captions ──────────────────────────────────────────────────────
METADATA = {
    "IMG_0299.JPG":  "Da Nang · Dragon Bridge",
    "IMG_1338.JPG":  "Hoi An · Hoai River by night",
    "IMG_1244.JPG":  "Cam Thanh · Basket boat adventure",
    "IMG_1501.HEIC": "Hoi An · The full group",
    "IMG_1327.JPG":  "Hoi An · Ancient Town by night",
    "IMG_1188.JPG":  "Ba Na Hills · French Village",
    "IMG_0675.JPG":  "Ba Na Hills · Fantasy Park",
    "IMG_1422.JPG":  "Ba Na Hills · Sun World",
    "IMG_1433.JPG":  "Ba Na Hills · Cable car views",
    "IMG_1464.JPG":  "Golden Bridge · Stone hands",
    "IMG_1571.JPG":  "Golden Bridge · The group",
    "IMG_1454.JPG":  "Golden Bridge · Ba Na Hills",
    "IMG_1240.JPG":  "Cam Thanh · Basket boats",
    "IMG_1580.JPG":  "Halong Bay · Luxury cruise",
    "IMG_1633.JPG":  "Halong Bay · Kayaking the karsts",
    "IMG_1572.JPG":  "Halong Bay · Cruise dining",
}

# ── Each archive page: (subtitle, inject_after_day, rows) ──────────────────────
# Row item: (filename, tilt_deg, height_mm [, "fullwidth"|"centered" [, obj_pos]])
# Landscape → "fullwidth" single per row  |  Portrait → two per row, h=None (no crop)
ARCHIVE_PAGES = [
    ("Da Nang &amp; Hoi An", "01", [
        [("IMG_0299.JPG",  0.0, 120, "fullwidth")],
        [("IMG_1338.JPG", -1.5, None), ("IMG_1244.JPG",  1.8, None)],
    ]),
    ("Hoi An — Ancient Town", "02", [
        [("IMG_1501.HEIC", 0.0, 115, "fullwidth")],
        [("IMG_1327.JPG",  0.0, 115, "fullwidth")],
    ]),
    ("Ba Na Hills", "03", [
        [("IMG_1188.JPG",  0.0, 120, "fullwidth")],
        [("IMG_0675.JPG", -1.8, None), ("IMG_1422.JPG",  1.5, None)],
    ]),
    ("Cable Car &amp; Golden Bridge", "04", [
        [("IMG_1433.JPG",  0.0, 115, "fullwidth")],
        [("IMG_1464.JPG",  0.0, 115, "fullwidth")],
    ]),
    ("Golden Bridge — The Group", "05", [
        [("IMG_1571.JPG",  0.0, 120, "fullwidth")],
        [("IMG_1454.JPG", -1.5, None), ("IMG_1240.JPG",  1.8, None)],
    ]),
    ("Halong Bay", "07", [
        [("IMG_1580.JPG",  0.0, 120, "fullwidth")],
        [("IMG_1633.JPG", -1.5, None), ("IMG_1572.JPG",  1.8, None)],
    ]),
]

ARCHIVE_CSS = """
/* ── From Our Archives collage pages ─────────────────────────────── */
.archive-pg {
  background: #1A6B4A;
  display: flex; flex-direction: column;
  padding: 6mm 12mm 12mm;
  position: relative; overflow: hidden;
}
.arc-glow {
  position: absolute; inset: 0;
  background: radial-gradient(ellipse at 50% 35%, #287A52 0%, #0A4030 70%);
}
.arc-wm {
  position: absolute; top: 8mm; right: 8mm;
  width: 18mm; height: 18mm; object-fit: contain;
  opacity: 0.22; z-index: 5;
}
.arc-hdr {
  position: relative; z-index: 10; text-align: center;
  margin-bottom: 3mm; padding-bottom: 2mm;
  border-bottom: .5px solid rgba(244,211,94,.28);
  flex-shrink: 0;
}
.arc-eyebrow {
  font-family: 'Cinzel', serif; font-size: 7pt;
  letter-spacing: .50em; color: #F4D35E;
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
  flex: 1; background: #FAFAF7;
  padding: 3mm 3mm 2mm;
  box-shadow: 1px 3px 7px rgba(0,0,0,.28);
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
    """Convert HEIC → JPEG via sips, then resize with PIL into CACHE."""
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
                        from PIL import Image as PILImage
                        img = PILImage.open(src).convert("RGB")
                        img.thumbnail((900, 900), PILImage.LANCZOS)
                        img.save(dst, "JPEG", quality=78, optimize=True)
                paths[fname] = dst
    return paths


def make_card(item, photo_paths):
    fname, tilt, h_mm = item[0], item[1], item[2]
    variant  = item[3] if len(item) > 3 else None
    obj_pos  = item[4] if len(item) > 4 else "center"
    path  = photo_paths[fname]
    cls   = f'postcard {variant}' if variant in ("centered", "fullwidth") else 'postcard'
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
    html = va4.build()
    html = html.replace("</head>", f"<style>{ARCHIVE_CSS}</style></head>", 1)

    if not ARCHIVE_PAGES:
        return html

    print("Preparing archive photos…")
    photo_paths = prep_photos()

    arc_pages = {
        day: make_archive_page(subtitle, rows, photo_paths)
        for subtitle, day, rows in ARCHIVE_PAGES
    }

    # Inject in reverse day order so earlier injections don't shift later positions
    for day in sorted(arc_pages.keys(), reverse=True):
        html = inject_after_day(html, day, arc_pages[day])

    return html


async def main():
    print("Building Vietnam A4 Extended HTML…")
    html = build()
    Path(TMP).write_text(html, encoding="utf-8")
    print("Rendering PDF…")
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page   = await browser.new_page(viewport={"width": 794, "height": 1123})
        await page.emulate_media(media="print")
        await page.goto(f"file://{TMP}", wait_until="domcontentloaded")
        await page.wait_for_timeout(2000)
        await page.pdf(path=OUT, width=va4.W, height=va4.H,
                       landscape=False, print_background=True,
                       margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        await browser.close()
        size = os.path.getsize(OUT)
        print(f"Done → {OUT}  ({size // 1024} KB)")


if __name__ == "__main__":
    asyncio.run(main())
