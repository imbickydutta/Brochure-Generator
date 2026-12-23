from generate_kenya_june2027 import w, june_build, june_photos
from playwright.sync_api import sync_playwright
import fitz,tempfile
from pathlib import Path
w.prep_hotel_photos=june_photos
html=june_build().replace("d02_v1.jpg","june/pride.png")
css="""
.cv-grad {display:none!important}
body .cv-cnt * {color:#102b39!important;text-shadow:none!important}
body .cv-cnt {transform:scale(.94);transform-origin:top center}
body .cv-cnt .cv-sub,body .cv-cnt .cv-dest {margin-bottom:3mm!important}
body .cv-cnt .cv-dates {font-weight:800!important}
body .cv-cnt .cv-host {font-weight:600!important}
"""
tmp=Path(tempfile.gettempdir())/'kenya_pride_cover.html'
tmp.write_text(html.replace('</head>','<style>'+css+'</style></head>'),encoding='utf8')
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge')
 p=b.new_page();p.goto(tmp.as_uri());p.evaluate('document.fonts.ready')
 cover=fitz.open(stream=p.pdf(format='A4',page_ranges='1',print_background=True),filetype='pdf')
 b.close()
src=fitz.open(w.OUT)
out=w.OUT.with_name('Kenya - 4-12 June 2027 - Kilimanjaro Pride.pdf')
cover.insert_pdf(src,from_page=1)
cover.save(out,garbage=3,deflate=True)
d=fitz.open(out)
assert len(d)==25 and all(d[i].get_text()==src[i].get_text() for i in range(1,25))
print(out.stat().st_size)
d[0].get_pixmap(matrix=fitz.Matrix(.86,.86)).save(str(out.parent/'checkj.jpg'))
d[0].get_pixmap(matrix=fitz.Matrix(2,2)).save(str(out.with_suffix('.jpg')),jpg_quality=94)
