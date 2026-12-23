"""Publish the approved Pride edition with paired accommodation galleries."""
import re
import tempfile
from pathlib import Path
import fitz
from playwright.sync_api import sync_playwright
from generate_kenya_june2027 import w, june_build, june_photos

root = w.BASE / "images/kenya/june"
pairs = {
    1: (("stays/a4.jpg", "stays/a6-natural.png"), ("a5.jpg", "a4.jpg")),
    3: (("stays/v0.jpg", "stays/v1.jpg", "stays/v19.jpg"), ("stays/v3.jpg", "stays/v7.jpg", "stays/v4.jpg")),
    4: (("stays/n3.jpg", "stays/n10.jpg", "stays/n4.jpg"), ("n1.jpg", "n3.jpg")),
    5: (("g5.jpg", "stays/m92.jpg"), ("t0.jpg", "stays/m6.jpg")),
    7: (("stays/h2.webp", "stays/h10.webp"), ("stays/h8.webp", "stays/h13.webp", "stays/h15.webp")),
}

def galleries(day, logo, photos):
    title, subtitle = w.HOTEL_STAYS[day][:2]
    pages = []
    for label, files in zip(("Exterior", "Interior"), pairs[day]):
        paths = [root / f for f in files]
        assert all(p.is_file() for p in paths)
        # Preserve the widest views across the page and use paired details below.
        hero = 95
        if len(paths) == 3:
            hero = 117 if day != 4 else 111
        elif day == 5 and label == "Interior":
            hero = 88
        elif day == 7 and label == "Exterior":
            hero = 87
        page = w._hotel_page("Your Stay &nbsp; &middot; &nbsp;" + label, title, subtitle,
                             *paths, *([None] if len(paths)==2 else []), "", logo_uri=logo, image_uri=Path.as_uri, year=2027)
        page = page.replace('class="page ht-k"', f'class="page ht-k" style="--hero:{hero}mm;--detail:{190-hero}mm"')
        if day == 7 and label == "Exterior":
            # Keep the rooftop sign outside the visible frame.
            page = re.sub(r'<img class="ht-k-hero"[^>]+>', lambda m:
                '<div style="height:var(--hero);overflow:hidden;margin-bottom:3mm;flex:none">' +
                m.group().replace('object-position:', 'transform:scale(1.22);transform-origin:center bottom;object-position:') + '</div>', page)
        pages.append(re.sub(r'<div class="ht-k-img ht-k-placeholder"[^>]*></div>', '', page))
    return ''.join(pages)

def main():
    w.hotel_page = galleries
    w.prep_hotel_photos = june_photos
    html = june_build().replace('</head>', '<style>.ht-k-hero{height:var(--hero)!important}.ht-k-img{height:var(--detail)!important}.ht-k img{image-orientation:from-image}</style></head>')
    with tempfile.TemporaryDirectory() as folder, sync_playwright() as pw:
        temp = Path(folder)/'stays.html'
        temp.write_text(html, encoding='utf8')
        browser = pw.chromium.launch(channel='msedge')
        page = browser.new_page()
        page.goto(temp.as_uri())
        page.evaluate("document.querySelectorAll('.page:not(.ht-k)').forEach(el=>el.remove())")
        page.evaluate('document.fonts.ready')
        assert page.locator('.ht-k').count() == 10
        assert page.evaluate("Array.from(document.querySelectorAll('.ht-k-hero,.ht-k-img')).every(el=>el.naturalWidth>0)")
        assert page.locator('.ht-k-hero,.ht-k-img').count() == sum(len(group) for pair in pairs.values() for group in pair)
        pdf = Path(folder)/'stays.pdf'
        page.pdf(path=str(pdf),format='A4',print_background=True)
        browser.close()
        w.compress_pdf(pdf,profiles=((1150,78),))
        stays=fitz.open(stream=pdf.read_bytes(),filetype='pdf')
        assert len(stays)==10
        src=fitz.open(w.OUT.with_name('Kenya - 4-12 June 2027 - Kilimanjaro Pride.pdf'))
        dest=w.OUT.with_name('Kenya - 4-12 June 2027 - Pride and Stays.pdf')
        out=fitz.open()
        start=0
        for j,i in enumerate([4,8,11,13,17]):
            assert "Y O U R  S T A Y" in src[i].get_text()
            out.insert_pdf(src,from_page=start,to_page=i-1,final=0)
            out.insert_pdf(stays,from_page=j*2,to_page=j*2+1,final=0)
            start=i+1
        out.insert_pdf(src,from_page=start)
        out.save(dest,garbage=4,deflate=True)
        d=fitz.open(dest)
        assert len(d)==30
        assert [p.get_text() for p in d if 'Y O U R  S T A Y' not in p.get_text()] == [p.get_text() for p in src if 'Y O U R  S T A Y' not in p.get_text()]
        assert not re.search('sopa|sarova|hyatt|prideinn|lion hill', ''.join(p.get_text() for p in d),re.I)
        print(dest,dest.stat().st_size)

if __name__=="__main__":
    main()
