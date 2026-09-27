#!/usr/bin/env python3
"""Kenya Safari Brochure — A4 v2 Extended.
Adds 4 'From Our Archives' postcard collage pages after Day 02, 04, 06, 08,
showing real photos from previous Bidesh & Beyond Kenya trips.
Pre-captioned PNGs (captions burned in by ChatGPT) are used as-is.
A short metadata line is written below each image in the white postcard border.
"""
import asyncio, os, re
from pathlib import Path
from PIL import Image as PILImage
from playwright.async_api import async_playwright
import generate_kenya_a4_v2 as v2
import generate_kenya_a4 as a4

BASE  = "/Users/bickydutta/Brochure Generator"
OUT   = f"{BASE}/output/kenya/Kenya_A4_v2_Extended.pdf"
TMP   = "/private/tmp/kenya_a4_v2_ext.html"
CACHE = "/private/tmp/kenya_archive_cache_v2"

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

# Each archive page: (subtitle, inject_after_day, rows)
# Each row: list of (filename, tilt_deg, photo_height_mm [, "centered"])
ARCHIVE_PAGES = [
    ("Nairobi &amp; Amboseli", "02", [
        [("kenya_giraffe_centre.png",         -1.8, 105),
         ("kenya_safari_fleet.png",             1.5, 105)],
        [("kenya_safari_dinner.png",            2.2, 105),
         ("kenya_sundowners_kilimanjaro.png",  -1.3, 105)],
    ]),
    ("Into the Parks", "04", [
        [("kenya_amboseli_kimana_gate.png",     1.2, 105),
         ("kenya_bonfire_bush.png",            -2.0,  68)],
        [("kenya_convoy_amboseli.png",         -1.5, 105),
         ("kenya_cycling_hells_gate.png",       2.5, 105)],
    ]),
    ("The Mara Plains", "06", [
        [("kenya_lake_nakuru.png",             -2.3, 105),
         ("kenya_golden_hour_mara.png",         1.8, 105)],
        [("kenya_wild_mara_plains.png",         0.9, 105),
         ("kenya_lunch_acacia.png",            -1.6, 105)],
    ]),
    ("The Mara", "08", [
        [("kenya_sundowners_mara.png",         -1.5,  None),
         ("kenya_maasai_warriors.png",          2.1,  None)],
        [("kenya_sekenani_gate.png",           -0.9, 170, "centered", "top")],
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


COVER_CSS = """
/* ── Cover text — enlarged for mobile readability (1.6×) ─────────────── */
.cv-dest  {
  font-size: 14pt !important;
  line-height: 1.85 !important;
  margin-bottom: 6mm !important;
  text-shadow: none !important;
}
.cv-dates { font-size: 18.5pt !important; margin-bottom: 5mm !important; }
.cv-host  { font-size: 17pt !important; color: rgba(245,239,230,0.92) !important; }

/* ── Intro page ──────────────────────────────────────────────────────── */
.in-img-lbl { font-size: 14pt !important; letter-spacing: .38em !important; }
.in-lbl     { font-size: 20pt !important; }

/* ── Day page date label — 1.4× ──────────────────────────────────────── */
.d-lbl { font-size: 17pt !important; }

/* ── Day page footer brand ───────────────────────────────────────────── */
.d-brd {
  font-size: 8.75pt !important;
  color: rgba(212,175,55,0.70) !important;
}

/* ── Info page logo watermark ────────────────────────────────────────── */
.logo-wm {
  position: absolute; top: 50%; left: 50%;
  transform: translate(-50%, -50%);
  width: 140mm; height: 140mm;
  object-fit: contain; opacity: 0.08;
  z-index: 2; pointer-events: none;
}
"""

# Split destinations into 2 rows after Naivasha for legibility at larger size
_DEST_OLD = (
    'Nairobi &nbsp;&middot;&nbsp; Amboseli &nbsp;&middot;&nbsp; Naivasha'
    ' &nbsp;&middot;&nbsp; Nakuru &nbsp;&middot;&nbsp; Masai Mara'
)
_DEST_NEW = (
    'Nairobi &nbsp;&middot;&nbsp; Amboseli &nbsp;&middot;&nbsp; Naivasha'
    '<br>Nakuru &nbsp;&middot;&nbsp; Masai Mara'
)


def build():
    print("Resizing archive photos…")
    photo_paths = prep_photos()

    print("Building base v2 HTML…")
    html = v2.build()

    # Cover text sizing + 2-row destination split
    html = html.replace(_DEST_OLD, _DEST_NEW, 1)
    html = html.replace("</head>", f"<style>{ARCHIVE_CSS}{COVER_CSS}</style></head>", 1)

    # Year fix: 2025 → 2026 everywhere in d-brd and title
    html = html.replace("Kenya Safari 2025", "Kenya Safari 2026")

    # Logo watermark injected into info pages
    _wm = f'<img class="logo-wm" src="file://{LOGO}" alt="">'
    html = html.replace('<div class="page pricing">',        f'<div class="page pricing">{_wm}',        1)
    html = html.replace("What&rsquo;s Included",            f'{_wm}What&rsquo;s Included',              1)
    html = html.replace("What&rsquo;s Excluded",            f'{_wm}What&rsquo;s Excluded',              1)
    html = html.replace('<div class="page canc">',          f'<div class="page canc">{_wm}',            1)
    html = html.replace('<div class="page notes">',         f'<div class="page notes">{_wm}')  # both notes pages

    arc_pages = {
        day: make_archive_page(subtitle, rows, photo_paths)
        for subtitle, day, rows in ARCHIVE_PAGES
    }

    for day in ["08", "06", "04", "02"]:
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
        await page.pdf(path=OUT, width=a4.W, height=a4.H,
                       landscape=False, print_background=True,
                       margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        await browser.close()
        size = os.path.getsize(OUT)
        print(f"Done → {OUT}  ({size // 1024} KB)")


if __name__ == "__main__":
    asyncio.run(main())
