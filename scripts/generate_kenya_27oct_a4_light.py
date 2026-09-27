#!/usr/bin/env python3
"""Kenya Big Five Safari — Light Theme copy.
Identical structure to generate_kenya_27oct_a4_extended.
Ivory background · dark text · golden accents.
No frozen files modified.
"""
import asyncio, os
from pathlib import Path
from playwright.async_api import async_playwright
import generate_kenya_27oct_a4_extended as dark
import generate_kenya_a4 as ka4

OUT = "/Users/bickydutta/Brochure Generator/output/kenya/Kenya_27Oct_4Nov_Light.pdf"
TMP = "/private/tmp/kenya_27oct_a4_light.html"

# Ivory palette
# BG      #FAF6EF  — warm ivory page background
# TEXT    #1A1208  — near-black warm brown
# TEXT2   rgba(42,31,10,0.68) — muted body text
# GOLD    #8B5E00  — readable dark amber for ivory bg
# GOLD2   #B8860B  — slightly brighter dark gold
# RULES   rgba(184,134,11,0.45)

LIGHT_CSS = """
/* ══════════════════════════════════════════════════════
   LIGHT THEME — Ivory · Dark Text · Golden Accents
   ══════════════════════════════════════════════════════ */

/* ── 1. Base ──────────────────────────────────────────── */
html, body { background:#FAF6EF !important; }

/* ── 2. Cover page — flip overlay to ivory-at-top ─────── */
/* cv-grad runs top→bottom dark; flip to ivory-at-top */
.cv-grad {
  background:linear-gradient(to bottom,
    rgba(248,242,224,0.94)  0%,
    rgba(248,242,224,0.84) 18%,
    rgba(248,242,224,0.52) 34%,
    rgba(248,242,224,0.15) 50%,
    rgba(248,242,224,0.00) 65%,
    rgba(248,242,224,0.00) 100%) !important;
}
/* Cover text — all dark on the now-ivory top overlay */
.cv-brand  { color:rgba(90,58,0,0.80) !important; }
.cv-pre    { color:rgba(90,58,0,0.55) !important; }
.cv-title  { color:#1A1208 !important; text-shadow:none !important; }
.cv-sub    { color:#7A4F00 !important; }
.cv-rule   { background:linear-gradient(to right,transparent,rgba(139,90,0,.55),transparent) !important; }
.cv-dest   { color:rgba(42,28,6,0.78) !important; text-shadow:none !important; }
.cv-dates  { color:#1A1208 !important; }
.cv-host   { color:rgba(90,58,0,0.65) !important; }
/* Gold frame lines — darken slightly for ivory bg */
.cv-f1 { border-color:rgba(139,90,0,.45) !important; }
.cv-f2 { border-color:rgba(139,90,0,.22) !important; }
.cv-f1::before, .cv-f1::after { border-color:rgba(139,90,0,.55) !important; }

/* ── 3. Intro page ─────────────────────────────────────── */
.page.intro { background:#FAF6EF !important; }
/* Photo overlay — flip dark fade to ivory fade */
.in-img-ov {
  background:linear-gradient(to bottom,
    rgba(250,246,232,0.08)  0%,
    rgba(250,246,232,0.55) 70%,
    rgba(250,246,232,0.96) 100%) !important;
}
.in-img-lbl { color:rgba(90,58,0,.60) !important; }
/* Ornament lines */
.in-orn-l { background:linear-gradient(to right,transparent,rgba(139,90,0,.65)) !important; }
.in-orn-r { background:linear-gradient(to left,transparent,rgba(139,90,0,.65)) !important; }
.in-orn-d { background:rgba(139,90,0,.70) !important; }
.in-lbl   { color:#7A4F00 !important; }
.in-q     { color:#1A1208 !important; }
.in-p     { color:rgba(42,31,10,.72) !important; }
/* Stats row */
.in-stat  { border-color:rgba(139,90,0,.28) !important; }
.in-stat+.in-stat { border-left:none !important; }
.in-stat-n { color:#8B5E00 !important; }
.in-stat-l { color:rgba(42,31,10,.55) !important; }

/* ── 4. Day pages — keep photo, fix overlay opacity ─────── */
.page.day { background:#EAE2CE !important; }
/* Gradient: transparent at top, ivory only at bottom 35% where text sits */
.d-grad {
  background:linear-gradient(to top,
    rgba(248,242,224,0.88)  0%,
    rgba(248,242,224,0.72) 25%,
    rgba(248,242,224,0.38) 50%,
    rgba(248,242,224,0.10) 72%,
    rgba(248,242,224,0.00) 100%) !important;
}
/* Text card: white with shadow to lift off the gradient */
.d-card {
  background:rgba(255,252,244,0.96) !important;
  border:1px solid rgba(139,90,0,0.26) !important;
  box-shadow:0 2px 12px rgba(0,0,0,0.18) !important;
}
.d-num   { color:rgba(139,90,0,0.16) !important; }
.d-lbl   { color:#7A4F00 !important; font-family:'Cinzel',serif !important; }
.d-title { color:#1A1208 !important; text-shadow:none !important; }
.d-body  { color:#2A1F0A !important; }
.d-acts li { color:#2A1F0A !important; }

/* ── 5. Inclusions / Exclusions ────────────────────────── */
.page.inc { background:#FAF6EF !important; }
.page.inc * { color:#1A1208 !important; }
.inc-h    { color:#7A4F00 !important; }
.inc-sub  { color:#1A1208 !important; }
.inc-rule { background:linear-gradient(to right,transparent,rgba(139,90,0,.55),transparent) !important; }

/* ── 6. Notes page ─────────────────────────────────────── */
.page.notes, .page.last { background:#FAF6EF !important; }
.page.notes *, .page.last * { color:#1A1208 !important; }
.notes-h { color:#7A4F00 !important; }
.nl li {
  background:rgba(184,134,11,.06) !important;
  border-left:2px solid rgba(139,90,0,.42) !important;
}
.nl li strong { color:#7A4F00 !important; }
.nl li p      { color:rgba(42,31,10,.72) !important; }

/* ── 7. Pricing page ───────────────────────────────────── */
.page.pricing { background:#FAF6EF !important; }
.page.pricing * { color:#1A1208 !important; }
.pr-pg-title { color:#1A1208 !important; }
.pr-pg-rule  { background:linear-gradient(to right,transparent,rgba(139,90,0,.55),transparent) !important; }
.pr-sec-lbl  { color:#7A4F00 !important; }
.pr-sec-txt  { color:#1A1208 !important; }
.pr-sec-txt span[style*="rgba(232"] { color:rgba(42,31,10,.45) !important; }
.pr-sec-txt span[style*="color:#D4AF37"] { color:#B8860B !important; }
.pr-sec-note       { color:rgba(42,31,10,.60) !important; }
.pr-sec-note-warn  { color:#7A4F00 !important; }
.pr-sec-txt strong[style*="D4AF37"] { color:#8B5E00 !important; }

/* ── 8. Hotel stay pages ───────────────────────────────── */
.ht-k { background:#FAF6EF !important; }
.ht-k * { color:#1A1208 !important; }
.ht-k-brow  { color:#7A4F00 !important; }
.ht-k-rule  { background:linear-gradient(to right,transparent,rgba(139,90,0,.50),transparent) !important; }
.ht-k-title { color:#1A1208 !important; }
.ht-k-sub   { color:rgba(42,31,10,.62) !important; }
.ht-k-brand-rule { background:linear-gradient(to right,transparent,rgba(139,90,0,.30),transparent) !important; }
.ht-k-brand > div:nth-child(3) { color:#1A1208 !important; }
.ht-k-brand > div:nth-child(4) { color:#7A4F00 !important; }
.ht-k-attrs { color:#7A4F00 !important; }

/* ── 9. Cancellation page ──────────────────────────────── */
.new-canc { background:#FAF6EF !important; }
.new-canc * { color:#1A1208 !important; }
.new-canc .canc-h   { color:#1A1208 !important; }
.new-canc .canc-sub { color:rgba(42,31,10,.62) !important; }
.new-canc .canc-rule {
  background:linear-gradient(to right,rgba(139,90,0,.65),transparent) !important;
}
.new-canc table th { color:#1A1208 !important; background:#B8860B !important; }
.new-canc tr[style*="rgba(212,175,55,.07)"] { background:rgba(139,90,0,.06) !important; }
.new-canc tr[style*="rgba(0,0,0,.22)"]      { background:rgba(139,90,0,.03) !important; }
.new-canc td[style*="C05050"] { color:#8B0000 !important; }
.new-canc td[style*="7AB547"] { color:#2A7200 !important; }
.new-canc td[style*="D4AF37"] { color:#8B6500 !important; }
.new-canc td span { color:rgba(42,31,10,.52) !important; }
.new-canc [style*="letter-spacing:.20em"] { color:#7A4F00 !important; }
.new-canc strong { color:#7A4F00 !important; }
.new-canc [style*="color:#F5EFE6"] { color:#1A1208 !important; }
.new-canc [style*="letter-spacing:.18em"][style*="color:#D4AF37"] { color:#7A4F00 !important; }

/* ── 10. Archive pages ─────────────────────────────────── */
.page.archive-pg { background:#F0E8D4 !important; }
.arc-glow {
  background:radial-gradient(ellipse at 50% 30%,
    rgba(255,255,255,0.82) 0%,
    rgba(238,224,192,0.42) 55%,
    rgba(224,208,170,0.20) 100%) !important;
}
.arc-hdr     { border-bottom:.5px solid rgba(139,90,0,.28) !important; }
.arc-eyebrow { color:#7A4F00 !important; }
.arc-subtitle { color:rgba(42,31,10,.65) !important; }
.postcard { box-shadow:1px 3px 8px rgba(139,90,0,0.20) !important; }
.pc-meta  { color:#3A2810 !important; }

/* ── 11. Footer — keep dark for readability ────────────── */
/* .v2-footer stays unchanged */
"""


def build():
    html = dark.build()
    # Inject light theme CSS as the very last style block — wins over everything
    html = html.replace("</head>", f"<style>{LIGHT_CSS}</style></head>", 1)
    return html


async def main():
    print("Building Kenya Light Theme…")
    html = build()
    Path(TMP).write_text(html, encoding="utf-8")
    print("Rendering light PDF…")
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
