# Brochure Generator — Claude Code Project

Playwright-based PDF brochure generator for **Bidesh & Beyond** travel packages.
Each brochure is a fully self-contained A4 PDF rendered via Chromium's print engine.
Currently has three live tours: **Egypt 2026**, **Kenya Safari**, and **Vietnam 2026** (Durga Puja Special).

---

## Folder Structure

```
Brochure Generator/
├── CLAUDE.md                          ← this file
│
├── scripts/                           ← Python brochure generators
│   ├── generate_kenya_a4.py           ← FROZEN — base CSS provider (DO NOT EDIT)
│   ├── generate_kenya_pdf.py          ← FROZEN dependency of generate_kenya_a4.py
│   ├── generate_kenya_a4_v2.py        ← FROZEN — Kenya v2 overrides (DO NOT EDIT)
│   ├── generate_kenya_a4_v2_extended.py   ← Active: Kenya main output (with archive pages)
│   ├── generate_kenya_a4_light.py     ← Active: Kenya lightweight variant
│   ├── generate_egypt_a4.py           ← Active: Egypt base (imported by extended)
│   ├── generate_egypt_a4_extended.py  ← Active: Egypt MAIN output (with archive pages)
│   ├── generate_vietnam_a4.py         ← Active: Vietnam base (imported by extended)
│   ├── generate_vietnam_a4_extended.py ← Active: Vietnam MAIN output (archive-ready)
│   ├── bali_new_images/               ← Archived Bali better-quality image experiment
│   └── legacy/                        ← Deprecated generators, do not run
│       ├── generate_egypt_pdf.py      (old mobile layout)
│       ├── generate_egypt_lite.py
│       ├── generate_kenya_pdf.py
│       └── day01_test.py
│
├── fonts/                             ← Shared woff2 fonts + fonts.css
│
├── images/
│   ├── egypt/
│   │   ├── pages/                     ← Day page backgrounds (cover, d00–d10, intro_grp)
│   │   ├── archive/                   ← Raw HEIC group photos (for archive pages)
│   │   └── sources/                   ← Original/candidate images (not used in generation)
│   ├── vietnam/
│   │   ├── pages/                     ← Day page backgrounds (cover, intro, d00–d08)
│   │   └── archive/                   ← Group photos for archive pages (add when available)
│   ├── kenya/
│   │   ├── [day images + logo]        ← FROZEN dependency — do not reorganise
│   │   └── archive/
│   │       └── Kenya Pictures with captions added/   ← Archive PNGs for Kenya extended
│   └── kenya_our_pictures/            ← Raw Kenya group photos (originals)
│
├── content/
│   ├── egypt.md                       ← Egypt itinerary content reference
│   ├── kenya.md                       ← Kenya itinerary content reference
│   └── vietnam.md                     ← Vietnam itinerary content reference
│
└── output/
    ├── egypt/
    │   └── Egypt_A4_Extended.pdf      ← PRIMARY Egypt output
    ├── kenya/
    │   └── Kenya_A4_v2_Extended.pdf   ← PRIMARY Kenya output
    ├── vietnam/
    │   └── Vietnam_A4_Extended.pdf    ← PRIMARY Vietnam output
    └── legacy/                        ← Old generated PDFs for reference
```

---

## How to Generate PDFs

```bash
# Egypt (primary — with archive postcard pages)
python3 scripts/generate_egypt_a4_extended.py
# → output/egypt/Egypt_A4_Extended.pdf

# Kenya (primary — with archive postcard pages)
python3 scripts/generate_kenya_a4_v2_extended.py
# → output/kenya/Kenya_A4_v2_Extended.pdf

# Vietnam (primary — Durga Puja Special, Oct 2026)
python3 scripts/generate_vietnam_a4_extended.py
# → output/vietnam/Vietnam_A4_Extended.pdf
```

---

## Architecture

### CSS Layering

All brochures share a **single base CSS** provided by `scripts/generate_kenya_a4.py` as `ka4.CSS`.
Egypt and Kenya v2 both extend it with overrides — they never duplicate base styles.

```
ka4.CSS  (base — frozen)
  └── scripts/generate_kenya_a4_v2.py  adds override <style> block
        └── scripts/generate_kenya_a4_v2_extended.py  injects archive pages
  └── scripts/generate_egypt_a4.py  strips dark bg, adds EXTRA_CSS (dark gold theme)
        └── scripts/generate_egypt_a4_extended.py  injects archive pages
  └── scripts/generate_vietnam_a4.py  strips dark bg, adds EXTRA_CSS (emerald/amber theme)
        └── scripts/generate_vietnam_a4_extended.py  injects archive pages (when available)
```

### build() Pattern

Each generator's `build()` returns a complete HTML string. Extended generators call the
base `build()` then inject archive pages at specific day-number positions via regex.

### Archive Page Injection

`inject_after_day(html, "07", new_html)` finds the day page by scanning for
`class="d-num"` containing the day number, walks brackets to find the page end,
then inserts the archive HTML immediately after.

---

## Critical Constraints

### Frozen Files — NEVER MODIFY
- `scripts/generate_kenya_a4.py` — base CSS provider; Kenya_A4.pdf must remain byte-identical
- `scripts/generate_kenya_pdf.py` — imported by `scripts/generate_kenya_a4.py`
- `scripts/generate_kenya_a4_v2.py` — Kenya v2; Kenya_A4_v2.pdf is frozen

### PDF Rendering Rules (hard-won fixes)

**Zero-blur shadows only.** Any `text-shadow` with a non-zero blur radius (e.g.
`0 2px 12px`) causes Chromium's PDF engine to create a separate compositing layer.
Some PDF viewers (especially mobile) fill that layer's bounding box with black,
producing a visible black rectangle behind text. Always use hard outline-style shadows:

```css
/* CORRECT — zero blur, no compositing layer */
text-shadow: 2px 2px 0 rgba(0,0,0,0.38), -1px -1px 0 rgba(0,0,0,0.25);

/* WRONG — blur creates compositing layer → black box on phone readers */
text-shadow: 0 2px 12px rgba(0,0,0,0.85), 0 0 30px rgba(0,0,0,0.55);
```

**No isolation on sparse pages.** `isolation: isolate` on `.d-cnt` creates a PDF
Group XObject. On pages with little content (e.g. no activities list), the large
transparent area within the group renders black in some viewers.

**Explicit page background.** Day pages use `background:#0E0905` (not `transparent`)
on the `.page.day` div, plus separate `background-color`/`background-image` properties
on `.d-bg`. This prevents viewer-default canvas color (may be black in dark mode) from
showing through.

**Strip base dark body bg.** `ka4.CSS` has `html, body { background:#1A1A1A }`.
The `build()` in `generate_egypt_a4.py` strips this via regex so the PDF canvas
isn't baked dark. The regex target is `(html\s*,\s*body\s*\{[^}]*)background\s*:#1A1A1A`.

**bg-position !important fix.** `ka4.CSS` has `background-position:center 40% !important`
on `.d-bg`, which overrides per-day inline positions. The `build()` regex replaces this
with `background-position:inherit` so each day's `bg_pos` argument takes effect.

---

## Adding a New Tour

1. Create `generate_<tour>_a4.py` — import `ka4`, define `DAYS`, `EXTRA_CSS`, page
   builders, and `build()` following `generate_egypt_a4.py` as the template.
2. Add day images to `images/<tour>/pages/` named `cover.jpg`, `d00.jpg`…`dNN.jpg`.
3. Optionally create `generate_<tour>_a4_extended.py` for archive pages.
4. Add output path under `output/<tour>/`.

---

## Image Guidelines

| Image type      | Location                    | Max size | Quality |
|----------------|-----------------------------|----------|---------|
| Day backgrounds | `images/egypt/pages/`       | 1300px   | 72      |
| Archive photos  | Cached in `/tmp/egypt_archive_cache_v1/` | 1000px | 68 |
| Cover           | `images/egypt/pages/cover.jpg` | 1300px | 72   |

HEIC originals live in `images/egypt/archive/` — they are converted to JPEG
on-the-fly by `sips` + PIL when building the extended PDF.

---

## Key CSS Classes (from ka4.CSS)

| Class       | Role                                          |
|-------------|-----------------------------------------------|
| `.page`     | 210×297mm page container, `position:relative` |
| `.day`      | Day page marker, `position:relative`          |
| `.d-bg`     | Full-bleed photo layer, `position:absolute`   |
| `.d-cnt`    | Content overlay, `position:absolute; inset:0` |
| `.d-num`    | Large day number (72pt Cinzel)                |
| `.d-lbl`    | Date + location label                         |
| `.d-title`  | Page title (h2)                               |
| `.d-card`   | Text card, `background:rgba(26,26,26,0.72)`   |
| `.d-acts`   | Activities bullet list                        |
| `.v2-footer`| Fixed footer, repeats on every PDF page       |
