#!/usr/bin/env python3
"""Egypt Brochure — Lite version (<500KB).
Strategy:
  1. Images:  images/lite/ (400px max, q35 → 217KB total)
  2. Fonts:   Cinzel woff2 for ALL body text (single compact latin font)
              Cinzel Decorative woff2 for display titles only
              → eliminates heavy Georgia system font subsets (~464KB → ~130KB)
  3. Post-compress with PyMuPDF (garbage=4, deflate=True)
"""
import asyncio, os
from pathlib import Path
from playwright.async_api import async_playwright
import generate_egypt_pdf as g

OUT      = "/Users/bickydutta/Brochure Generator/Egypt_lite.pdf"
OUT_TMP  = "/Users/bickydutta/Brochure Generator/Egypt_lite_raw.pdf"
TMP_HTML = "/private/tmp/egypt_lite.html"
W, H     = g.W, g.H


def build_lite():
    html = g.build()

    # 1. Swap image paths: /images/opt/ → /images/lite/
    html = html.replace("/images/opt/", "/images/lite/")

    # 2. Swap font import: fonts.css → fonts_lite.css
    html = html.replace("fonts/fonts.css", "fonts/fonts_lite.css")

    # 3. Replace exotic Unicode that triggers CJK / Symbol font fallbacks
    replacements = {
        "&#10022;": "&#9671;",  # ✦ → ◇ (hollow diamond)
        "&#9679;":  "&#8226;",  # ● → •  (standard bullet)
        "&#9888;":  "!",        # ⚠ → !
        "&#10007;": "&#215;",   # ✗ → ×
        "₹":        "Rs.",
        "&#8377;":  "Rs.",
    }
    for old, new in replacements.items():
        html = html.replace(old, new)

    # 4. Force ALL text to Cinzel / Cinzel Decorative only.
    #    This eliminates Georgia (large system font → many big subsets).
    FNTS = g.FNTS
    font_override = f"""
<style id="lite-font-override">
/* Inline @font-face so fonts_lite.css @import is just a fallback */
@font-face {{
  font-family: 'Cinzel';
  font-style: normal; font-weight: 400;
  src: url('file://{FNTS}/8vIJ7ww63mVu7gt79mT7PkRXMw.woff2') format('woff2');
  unicode-range: U+0000-00FF, U+2000-206F;
}}
@font-face {{
  font-family: 'Cinzel';
  font-style: normal; font-weight: 600;
  src: url('file://{FNTS}/8vIJ7ww63mVu7gt79mT7PkRXMw.woff2') format('woff2');
  unicode-range: U+0000-00FF, U+2000-206F;
}}
@font-face {{
  font-family: 'Cinzel';
  font-style: normal; font-weight: 700;
  src: url('file://{FNTS}/8vIJ7ww63mVu7gt79mT7PkRXMw.woff2') format('woff2');
  unicode-range: U+0000-00FF, U+2000-206F;
}}
@font-face {{
  font-family: 'Cinzel Decorative';
  font-style: normal; font-weight: 700;
  src: url('file://{FNTS}/daaHSScvJGqLYhG8nNt8KPPswUAPniZoadlESTGplhXF.woff2') format('woff2');
  unicode-range: U+0000-00FF;
}}
@font-face {{
  font-family: 'Cinzel Decorative';
  font-style: normal; font-weight: 900;
  src: url('file://{FNTS}/daaHSScvJGqLYhG8nNt8KPPswUAPniZoadlESTGplhXF.woff2') format('woff2');
  unicode-range: U+0000-00FF;
}}

/* Single font family everywhere → fewer/smaller PDF subsets */
* {{
  font-family: 'Cinzel', serif !important;
  font-style: normal !important;
  letter-spacing: 0.02em;
}}

/* Preserve display titles */
.cv-title, .inc-sub, .canc-sub, .d-title.akhenaton {{
  font-family: 'Cinzel Decorative', serif !important;
  font-style: normal !important;
}}

/* Greek-era day titles: Cinzel italic-ish via font-style or weight */
.d-title.greek {{
  font-family: 'Cinzel', serif !important;
  font-weight: 700 !important;
  letter-spacing: 0.08em;
}}
</style>
"""
    html = html.replace("</head>", font_override + "</head>")
    return html


async def generate():
    Path(TMP_HTML).write_text(build_lite(), encoding="utf-8")
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 794, "height": 1414})
        await page.emulate_media(media="print")
        await page.goto(f"file://{TMP_HTML}", wait_until="domcontentloaded")
        await page.wait_for_timeout(500)
        await page.pdf(path=OUT_TMP, width=W, height=H,
                       landscape=False, print_background=True,
                       margin={"top":"0","right":"0","bottom":"0","left":"0"})
        await browser.close()
    raw_size = os.path.getsize(OUT_TMP)
    print(f"Raw PDF:  {raw_size//1024} KB")


def compress():
    import fitz
    doc = fitz.open(OUT_TMP)
    doc.save(OUT, garbage=4, deflate=True, deflate_images=True,
             deflate_fonts=True, clean=True)
    doc.close()
    final = os.path.getsize(OUT)
    raw   = os.path.getsize(OUT_TMP)
    print(f"Compressed: {final//1024} KB  (saved {(raw-final)//1024} KB)")
    if final < 500 * 1024:
        print(f"SUCCESS ✓  Egypt_lite.pdf is {final//1024} KB (<500KB)")
    else:
        print(f"Still {(final-500*1024)//1024} KB over budget")
    # Clean up raw
    os.remove(OUT_TMP)


async def main():
    await generate()
    compress()


if __name__ == "__main__":
    asyncio.run(main())
