"""Enchanting Egypt | 2–11 February 2027. Source: content/Bidesh & Beyond - Enchanting Egypt Brochure (2).pdf."""
from pathlib import Path
import tempfile
import fitz
from PIL import Image, ImageOps
import json
from hashlib import sha256
from playwright.sync_api import sync_playwright

BASE=Path(__file__).resolve().parents[1]
IMG=BASE/'images/egypt'
ART=IMG/'enchanting'
OUT=BASE/'output/egypt/Enchanting Egypt - Bidesh and Beyond - February 2027 - Final.pdf'
LOGO=(BASE/'images/kenya/logov3_nobg.png').as_uri()
CACHE=Path(tempfile.gettempdir())/'egypt_feb_27_photos'
CACHE.mkdir(exist_ok=True)
# The published PDF carries the print-ready JPEGs. A clean checkout can
# regenerate it without the large working photo library.
INDEX=BASE/'content/egypt_feb2027_images.json'
used={}
def restore_photo(name,target):
    index=json.loads(INDEX.read_text(encoding='utf8'))
    with fitz.open(OUT) as pdf:
        raw=pdf.extract_image(index[name]['xref'])['image']
    if sha256(raw).hexdigest()!=index[name]['sha256']:
        raise ValueError(f'PDF and photo index differ for {name}')
    target.write_bytes(raw)

def photo(name):
    if name.isdigit() or name=="intro_grp": name="album"+name
    if name.startswith('d') and name[1:].isdigit(): f=IMG/f'pages/{name}.jpg'
    else: f=next(ART.glob(name+'.*'),ART/'originals'/(name+'.jpg'))
    target=CACHE/(name+'.jpg')
    used[name]=target
    if not f.exists():
        restore_photo(name,target)
    elif not target.exists() or f.stat().st_mtime>target.stat().st_mtime:
        with Image.open(f) as orig:
            im=ImageOps.exif_transpose(orig).convert('RGB')
            im.thumbnail((1550,1850) if name=='cover' else (1250,1400))
            im.save(target,quality=87 if name=='cover' else 80,optimize=True)
    return target.as_uri()

days=[
('Mumbai to Cairo','Meet in Mumbai','d00','Join the group in Mumbai for the overnight flight to Cairo.',
'Getting there|Arrange your own journey to Mumbai from your home city. Allow time for baggage collection and international check-in.',
'At the airport|Meet your Bidesh &amp; Beyond trip manager, check in your luggage and complete departure formalities.',
'Flights|Book your international flights independently. Confirm the group flight details with the team before booking.',
'Overnight on board the flight'),
('Cairo &amp; Giza','The Royal Mummies','d03','Your Egyptologist meets you in Cairo after immigration and baggage collection.',
'Morning|At the National Museum of Egyptian Civilization, step into the Royal Mummies Hall to see the preserved remains of Egyptian rulers, including Ramses II.',
'Afternoon|Share a welcome lunch, then check in and rest at your Giza hotel.',
'Evening|Watch the Sound and Light Show at the pyramids and Sphinx if it is operating. Dinner follows at a local restaurant.',
'Giza · Lunch and dinner'),
('Cairo to Alexandria &amp; Aswan','By the Mediterranean','d01','After an early breakfast, check out with your bags and drive to Alexandria.',
'Alexandria|Visit the modern Library of Alexandria and descend into the Catacombs of Kom El Shoqafa. If time allows, stop outside the Citadel of Qaitbay.',
'Lunch|Enjoy a seafood lunch before the return drive to Cairo.',
'Evening|Browse the craft stalls of Khan el-Khalili, then board the overnight sleeper to Aswan. Dinner is served on board.',
'Sleeper train · Breakfast, lunch and dinner'),
('Aswan &amp; Philae','An Island Temple','d04','Watch the Nile Valley pass your cabin window over breakfast as the train approaches Aswan.',
'Embarkation|Transfer from the station to your five-star Nile cruise. Settle into your cabin and have lunch on board.',
'Philae|Take a motorboat across the water to the island temple dedicated to Isis. Follow your guide through its courtyards and columned halls.',
'Evening|Watch the sunset from the sundeck, then join the evening entertainment and dinner.',
'Nile cruise · Breakfast, lunch and dinner'),
('Abu Simbel &amp; Kom Ombo','The Colossi of<br>Ramses II','cleand05','Leave the ship around 5 am with a packed breakfast for the drive south to Abu Simbel.',
'Abu Simbel|Stand before the rock-cut statues of Ramses II and learn how engineers moved the temples out of reach of the rising waters of Lake Nasser.',
'Kom Ombo|Return for lunch and sail to Kom Ombo. Visit the double temple and the Crocodile Museum in the late afternoon.',
'Evening|Back on board, enjoy a traditional belly dance performance before dinner.',
'Nile cruise · Breakfast, lunch and dinner'),
('Kom Ombo to Luxor','Through the Esna Lock','cleand06','Start slowly with breakfast on board and a morning on the river.',
'On deck|Take a swim or find a seat on the sundeck to watch villages and fields slip past on both banks.',
'Esna|Watch the lock gates close and the water level change to carry the ship through on its way to Luxor.',
'Luxor Temple|Explore the temple in the evening, then return for a farewell dinner. Settle personal cruise charges before checkout tomorrow.',
'Nile cruise · Breakfast, lunch and dinner'),
('Luxor to Hurghada','The Valley of the Kings','d07','An optional sunrise balloon flight offers views of the West Bank. The ride costs USD 95 extra and depends on weather and local aviation approval.',
'West Bank|Check out of the cruise and collect your breakfast box. Enter three royal tombs in the Valley of the Kings.',
'Theban monuments|See the Colossi of Memnon and the terraces of the mortuary temple of Hatshepsut.',
'Red Sea|Drive to Hurghada, check in and have lunch. Spend the evening by the sea before dinner at the resort.',
'Hurghada · Breakfast, lunch and dinner'),
('Hurghada &amp; the Red Sea','Dolphin House','d08','Enjoy breakfast at the resort before heading out for an included half-day boat trip.',
'At sea|Look for wild dolphins in their natural habitat. Sightings depend on the animals and conditions on the day.',
'Below the surface|Snorkel in the clear waters of the Red Sea and look for reef fish. Lunch is served on board.',
'Evening|Return to the resort around 5 pm for sunset and a final dinner in Hurghada.',
'Hurghada · Breakfast, lunch and dinner'),
('Hurghada to Greater Cairo','Treasures of Tutankhamun','d09','Check out around 8.30 am after breakfast and travel about 400 km towards Cairo along the Red Sea coastal highway.',
'Arrival|Stop for lunch before visiting the Grand Egyptian Museum.',
'The collection|Explore objects recovered from the tomb of Tutankhamun, including the young pharaoh’s golden funerary mask.',
'Evening|Check in for your last night in the Cairo and Giza area. Dinner is at a local restaurant.',
'Giza / Cairo · Breakfast, lunch and dinner'),
('Giza to Cairo Airport','The Great Pyramids','d10','After breakfast, check out and head to the Giza plateau for the final morning of the tour.',
'At Giza|Explore the Great Pyramids, the smaller pyramids and the Great Sphinx with your Egyptologist.',
'Camel ride|Take in the pyramid skyline from the desert on an included camel ride.',
'Departure|Gather for a farewell lunch, then transfer directly to Cairo International Airport for your independently booked return flight.',
'Breakfast and lunch · Overnight return flight')]

stays={
1:('Giza','3–4 February and 10–11 February · Two separate nights','terrace g37','guest g20 g17','Rooftop terrace and pool','Guest room and bathroom'),
2:('Cairo to Aswan','4–5 February · One night on board','platform t31','berth t25','First-class air-conditioned sleeper','Private two-berth cabin · Dinner and breakfast on board'),
3:('The Nile','5–8 February · Three nights from Aswan to Luxor','pooldeck w0','cabin dining','Open-air deck and seating overlooking the Nile','Guest cabin and dining room'),
6:('Hurghada','8–10 February · Two nights on the Red Sea','resort r98 r113','kingexample poolview bathroom','Resort grounds, pool and water slides','Guest room and pool view')}
archives={
2:('Alexandria', [('8840','Outside the Bibliotheca Alexandrina'),('8843','Inside the library')]),
6:('Upper Egypt',[('8708','Aswan · At the perfume gallery'),('8809','Luxor · Morning on the West Bank')]),
9:('On the Giza Plateau',[('8718','Beneath the Great Pyramid'),('8728','The group sets off by camel')])}
CSS="""
@page{size:A4;margin:0}*{box-sizing:border-box}body,h1,h2,h3,p,figure{margin:0}
body{background:#120f0c;color:#fbf3e5;font:16pt/1.32 'EB Garamond';-webkit-print-color-adjust:exact}
section{width:210mm;height:297mm;overflow:hidden;position:relative;break-after:page;background:#120f0c;text-align:center;padding:15mm 13mm 17mm}
section:last-child{break-after:auto}
footer{position:absolute;bottom:0;left:0;width:100%;height:10mm;border-top:1px solid #aa853b;background:#100d08;color:#dfbd70;display:flex;align-items:center;justify-content:space-between;padding:0 12mm;font:700 9pt Arial;letter-spacing:.13em}
a{color:inherit;text-decoration:none}footer a{color:#fff3dd;font-weight:400;letter-spacing:.03em}
.logo{width:14mm;position:absolute;top:8mm;right:10mm;opacity:.54;z-index:2}
.bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
h1,h2,h3,.cap,.brand{font-family:Cinzel,serif}h2{font-size:26pt;line-height:1.15;margin:4mm 0}
.cap{font-size:11pt;letter-spacing:.23em;text-transform:uppercase;color:#e4bf71;font-weight:600}
.cover{padding:15mm 0;color:#132e3d}
.cover:after{content:'';position:absolute;inset:6mm 6mm 14mm;border:1px solid #caa755}
.cover article{position:relative}.brand{font-size:17pt;letter-spacing:.21em;font-weight:700}
.cover .cap{font-size:10pt;color:inherit;margin:2mm 0 5mm}
.cover h2{font-size:20pt;letter-spacing:.12em;margin:1mm 0 3mm}
.route{font:600 11pt Cinzel;letter-spacing:.06em}
.date{font:700 14pt Arial;letter-spacing:.05em;margin:5mm auto 2mm}
.cover i{font-size:15pt}
.intro{padding:0 15mm}.intro>img:first-child{width:210mm;margin:0 -15mm 8mm;height:125mm;object-fit:cover;display:block}
.intro p{font-size:17pt;margin:5mm 0}.intro h2{margin-top:6mm}
.stats{display:flex;border-block:1px solid #796039;margin-top:7mm;padding:4mm 0}
.stats div{flex:1;font:10pt/1.5 Cinzel}.stats b{display:block;color:#edc368;font-size:22pt}
.day{display:flex;flex-direction:column;justify-content:center;text-align:left;padding:9mm 16mm 16mm}
.day header,.day article{position:relative;flex:none}
.day .num{display:flex;align-items:center;gap:4mm;font:700 72pt/1 Cinzel;color:#dfb94a;text-shadow:1px 2px 2px #281902;margin-bottom:4mm}
.day .num:after{content:"";height:1px;background:#e0b956aa;flex:1}
.day .cap{display:table;background:linear-gradient(90deg,#160f08ac,#160f086b);padding:1.8mm 3mm;color:#fff8eb;font:600 13pt/1.5 Manrope,Arial;letter-spacing:.055em;text-shadow:1px 1px #251a0e}
.day h2{font:700 34pt/1.16 'Cinzel Decorative';text-transform:uppercase;margin:4mm 0 5mm;color:white;text-shadow:1px 2px 2px #1e1107,0 0 9px #130e0888}
.day article{background:rgba(19,18,17,.76);padding:6mm 7mm;border:1px solid #cfac5259;width:96%;margin:0 auto}
.day p{font:16.5pt/1.48 'EB Garamond';margin:0 0 4mm}
.day p:last-child{margin-bottom:0}
.day .act{position:relative;padding-left:6mm}
.day .act:before{content:'•';color:#e3bd54;position:absolute;left:0}
.day b{color:#fff5de;font:700 13.5pt Cinzel;letter-spacing:.035em}
.meal{border-top:1px solid #c1964e99;padding-top:3mm;font:600 11pt/1.4 Cinzel;color:#f5d893}
.stay,.archive{padding:10mm 12mm 16mm}.stay h2,.archive h2{margin:3mm 0 1mm;font-size:23pt}
.sub{font-size:15pt;color:#e5d4b6;font-style:italic;margin:2mm 0 5mm}
.gallery{display:grid;grid-template-columns:1fr 1fr;gap:3mm;grid-template-rows:106mm 90mm}
.gallery img{height:100%;width:100%;min-width:0;min-height:0;object-fit:cover}
.gallery img:first-child,.two img{grid-column:span 2}
.three{grid-template-rows:116mm 80mm}
.deck{grid-template-rows:93mm 93mm}.deck img{object-position:center bottom}.rail{grid-template-rows:124mm 72mm}
.caption{margin:5mm 0 3mm;color:#f0d9aa;font-size:16pt;font-style:italic}
.sig{font:600 10pt Cinzel;letter-spacing:.21em;color:#d4ad61;border-top:1px solid #74572e;padding:3mm 0;margin:auto;width:80%}
.archive h2{margin-bottom:6mm}.archive figure{padding:3mm 3mm 1mm;background:#fffaf1;color:#281f18;width:164mm;margin:0 auto 6mm;transform:rotate(-1.3deg)}
.archive figure+figure{transform:rotate(1.3deg)}figure img{width:100%;height:98mm;object-fit:cover;display:block}
figcaption{font:italic 13pt 'EB Garamond';padding:1mm}
.info{padding:19mm 17mm;background:#171512}.info h2{margin:5mm 0 7mm;border-bottom:1px solid #caa557;padding-bottom:5mm}
.info h3{color:#e6c075;font-size:13pt;letter-spacing:.08em;margin-bottom:2mm}
.block{padding:4mm 0;border-bottom:1px solid #544526}.block p{font-size:16pt;line-height:1.35}
.price .block{padding:4mm 0}.row{display:flex;justify-content:space-between;padding:1.6mm 0;font-size:16pt}
.total{font-size:21pt;color:#f4d286;border-top:1px solid #826b43;margin-top:2mm;padding-top:3mm}
.info small{font-size:13pt;color:#dfcea7}.contact{margin-top:7mm;color:#f1d593;font:600 13pt Cinzel}
.rupee{font-family:Arial;font-size:.83em}
"""
def page(cl,body):
    return f'<section class="{cl}">{body}<img class="logo" src="{LOGO}"><footer>BIDESH &amp; BEYOND<a href="https://wa.me/917001347896">WhatsApp &amp; calls &nbsp; +91 70013 47896</a></footer></section>'

locations=json.loads((BASE/'content/egypt_feb2027_photos.json').read_text(encoding='utf8'))
def attribution():
    lines=['Enchanting Egypt | Photography and licences', '',
           'Sightseeing photographs from Wikimedia Commons. Adaptations include',
           'cropping, colour correction and retouching. Each adaptation is',
           'available under its respective source licence below.', '']
    for item in locations.values():
        lines.extend([item['title']+' — '+item['artist'], item['url'], item['license'], ''])
    return '\n'.join(lines).encode('utf8')

taglines={
1:('Above the rooftops','A quiet night in Giza'),
2:('South by night','A cabin for two'),
3:('Life on the sundeck','A room on the river'),
6:('By the Red Sea','Back from the reef')}
features={
  2:('Alexandria','Day 02',[
      ('finelibrary','Bibliotheca Alexandrina'),
      ('catacomb','Catacombs of Kom El Shoqafa'),
      ('tower','Qaitbay Citadel · Exterior, time permitting')]),
  3:('Temples along the Nile','Days 03 &amp; 05',[
      ('fineisland','Philae · The island approach by motorboat'),
      ('finetemple','Luxor Temple · An evening on the East Bank')]),
  4:('Abu Simbel &amp; Kom Ombo','Day 04',[
      ('fineabu','Abu Simbel · The two rock-cut temples'),
      ('cleand05','The colossi of Ramses II'),
      ('finecolumns','Kom Ombo · The double temple')]),
  6:('Luxor’s West Bank','Day 06',[
      ('memnon','Colossi of Memnon · Theban necropolis'),
      ('valley','Valley of the Kings'),
      ('finewest','Temple of Hatshepsut')])}

def feature(i):
    title,day,items=features[i]
    cards=''.join(f'<figure><img src="{photo(key)}"><figcaption>{label}</figcaption></figure>'
                  for key,label in items)
    layout='landscapes' if len(items)==2 else 'collage'
    return page('sights',f'<div class="cap">Sightseeing &nbsp; · &nbsp; {day}</div><h2>{title}</h2><div class="shots {layout}">{cards}</div>')

def balloon():
    return page('balloon',f"""<img class="sky" src="{photo('fineballoon')}">
    <article><div class="cap">Optional extra &nbsp; · &nbsp; Luxor &nbsp; · &nbsp; 08 February</div>
    <h2>Sunrise by Balloon</h2>
    <div class="cost">USD 95 extra per person</div>
    <strong>Not included in the package price</strong>
    <p>Leave before dawn for a flight over the West Bank. From the basket, look for the line where green fields give way to the desert and the hills of the Valley of the Kings.</p>
    <p>Flights depend on the weather and local aviation approval. The scheduled West Bank sightseeing is included whether or not you fly.</p>
</article>""")

CSS+="""
.archive figure,.archive figure+figure{background:none;transform:none;color:#eddaaf;margin:0 auto 4mm;width:100%;padding:0}
.archive figure img{width:100%;height:105mm;object-fit:cover;object-position:50% 50%}
.archive img[src*="8718"],.archive img[src*="8809"]{object-position:50% 6%}
.archive figcaption{padding:2mm 0;font-size:14pt}
.archive h2{margin-bottom:5mm}
.archive .cap{letter-spacing:.28em}

.stay .caption{margin-top:4mm}.stay .sig{font:italic 12pt 'EB Garamond';letter-spacing:0;color:#e4d8bd}
.stay h2{font-size:23pt}.stay .cap{letter-spacing:.13em}
.three{grid-template-rows:105mm 89mm}.two{grid-template-rows:104mm 92mm}
.rail{grid-template-rows:124mm 72mm}.deck{grid-template-rows:104mm 91mm}
.deck img{object-position:center bottom}.deck img:last-child{object-position:center bottom}
.rail{overflow:hidden}.rail img:first-child{transform-origin:right center;transform:scale(1.29)}
.rail img:last-child{position:relative;object-position:100% center;border-top:3mm solid #120f0c}
.sights{padding:12mm 12mm 16mm;text-align:left}
.sights .cap{font:600 11pt Manrope,Arial;letter-spacing:.16em}
.sights h2{font:600 30pt/1.1 'EB Garamond';margin:3mm 0 5mm}
.shots{display:grid;gap:3mm;grid-template-columns:1fr 1fr;height:243mm}
.shots figure{display:flex;flex-direction:column;min-height:0;min-width:0;background:#241f18}
.shots img{width:100%;height:0;flex:1;min-height:0;object-fit:cover}
.shots figcaption{font:500 11pt/1.25 Manrope,Arial;color:#fff6df;padding:2.3mm 2.5mm}
.shots figure:first-child,.landscapes figure{grid-column:span 2}
.landscapes{grid-template-rows:120mm 120mm}
.collage{grid-template-rows:132mm 108mm}
.shots img[src*="cleand05"]{object-position:center 15%}
.stay .gallery{height:194mm}
.stay .two{grid-template-rows:96mm 95mm}
.stay .rail{grid-template-rows:120mm 71mm}
.stay .three{grid-template-rows:113mm 78mm}
.stay h2{font:700 23pt 'Cinzel Decorative';margin:2mm auto 1mm}
.stay .sub{margin:0 0 4mm}
.stay .caption{font-size:14pt;margin:3mm auto 2mm}
.stay .sig{display:flex;align-items:center;justify-content:center;gap:4mm;padding:2mm 0;border-block:1px solid #69502c;font:600 10pt Cinzel;letter-spacing:.09em;width:86%;color:#d8b765}
.stay .sig{flex-direction:column;gap:1.5mm;width:100%;padding:2.5mm 0;letter-spacing:.17em;font-size:9pt}
.stay .sig strong{font:700 14pt 'Cinzel Decorative';color:#fff4df;letter-spacing:.05em}
.stay .sig img{width:11mm;opacity:.7}
.shots img[src*="finewest"]{object-position:42% center}
.stay .sig em{font:italic 12pt 'EB Garamond';letter-spacing:0}
.terms h2{font:600 27pt 'EB Garamond';border-bottom:1px solid #b59449}
.terms p,.terms td{text-align:left;font:16pt/1.32 'EB Garamond'}
.terms table{width:100%;border-collapse:collapse;margin:7mm 0}
.terms th{background:#d7b553;color:#16120e;text-align:left;font:700 12pt Cinzel;padding:4mm}
.terms td{padding:5mm 4mm;border-bottom:1px solid #574c39}
.terms td:first-child{width:32%;color:#efcb74}
.terms tr:nth-child(even){background:#c3a36012}
.terms h3{text-align:left}
.terms .contact{font:15pt/1.5 'EB Garamond';border-top:1px solid #69502c;padding-top:4mm;margin-top:5mm}
.terms .contact a{text-decoration:underline}
.terms th,.terms td{padding:4mm 3mm}
.terms th{font-size:11pt}
.terms td{font-size:15pt}
.terms td:nth-child(2){width:29%}
.terms b{color:#efcb74}
.provisions{display:grid;grid-template-columns:1fr 1fr;gap:4mm 8mm}
.provisions p{font-size:14.5pt;line-height:1.24}
.provisions b{display:block;margin-bottom:1mm}
.notes ul{gap:5mm}.notes li{font-size:17pt}
.bookinglinks{display:flex;align-items:center;justify-content:center;gap:10mm;border-block:1px solid #90703c;margin-top:9mm;padding:5mm 0}
.bookinglinks img{width:34mm;height:34mm;background:white;display:block}
.bookinglinks div{font:15pt/1.6 'EB Garamond'}
.bookinglinks a{color:#eed080;text-decoration:underline}
.bookinglinks .cap{display:block;letter-spacing:.12em}
.balloon{padding:0}.sky{width:100%;height:150mm;object-fit:cover;object-position:50% 45%;display:block}
.balloon article{padding:8mm 15mm}.balloon h2{margin:3mm auto}
.balloon .cost{font:600 20pt Cinzel;color:#efca7c;margin:2mm auto}
.balloon strong{font:700 12pt Arial;text-transform:uppercase;letter-spacing:.04em}
.balloon p{font-size:15pt;line-height:1.24;margin:4mm auto}
.balloon .cap{letter-spacing:.12em}
"""

CSS+="""
.info{background:#191919;padding:16mm 15mm 18mm;isolation:isolate}
.info .mark{position:absolute;width:113mm;top:87mm;left:48.5mm;opacity:.065;z-index:-1}
.info .logo{opacity:.91}
.info .cap{font-size:11pt;letter-spacing:.24em}
.info h2{font:600 27pt Cinzel;margin:3mm 0 0;border:none}
.checklist h3{text-align:left;font:600 11pt Cinzel;letter-spacing:.13em;padding:7mm 0 4mm;border-bottom:1px solid #7b6435}
.checklist ul{margin:6mm 0 0;padding:0;text-align:left;list-style:none;display:flex;flex-direction:column;gap:7mm}
.checklist li{font:18.5pt/1.31 'EB Garamond';padding-left:9mm;position:relative}
.checklist li:before{position:absolute;left:0;top:2px;content:'✦';color:#dfb953;font:15pt Arial}
.checklist b{color:#ebcc82;font-weight:600}
.price h2{font:600 30pt 'EB Garamond';border-bottom:1px solid #cba64d;padding-bottom:4mm}
.price .block{padding:5mm 0}
.price .block p{font-size:17pt}
.price .row{font-size:17pt;padding:2mm 0}
.price .total{font-size:21pt}
.price .contact{margin-top:6mm;font:15pt/1.6 'EB Garamond';color:#faf0de}
.price .contact a{display:inline-block;margin-top:2mm;color:#efca6f;text-decoration:underline}
.price .contact h3{font-size:13pt}
"""

def build():
    pages=[page('cover',f"""<img class="bg" src="{photo('cover')}"><article>
    <div class="brand">Bidesh &amp; Beyond</div><div class="cap">Presents</div>
    <svg width="100%" height="31mm" viewBox="0 0 800 116" style="display:block"><defs><linearGradient id="flag" x2="0" y2="1"><stop offset="33%" stop-color="#a32621"/><stop offset="33%" stop-color="#fff4d9"/><stop offset="66%" stop-color="#fff4d9"/><stop offset="66%" stop-color="#16242d"/></linearGradient></defs><text text-anchor="middle" x="400" y="92" fill="url(#flag)" stroke="#956b27" stroke-width="1.3" style="font:900 102px 'Cinzel Decorative';letter-spacing:5px">EGYPT</text></svg><h2>Enchanting Egypt</h2>
    <div class="route">Cairo &nbsp;·&nbsp; Alexandria &nbsp;·&nbsp; Aswan &nbsp;·&nbsp; Luxor &nbsp;·&nbsp; Hurghada &nbsp;·&nbsp; Giza</div>
    <div class="date">02–11 FEBRUARY 2027 &nbsp; · &nbsp; 9 NIGHTS &nbsp; / &nbsp; 10 DAYS</div>
    <i>A group journey from Mumbai</i></article>"""),
    page('intro',f"""<img src="{photo('intro_grp')}"><div class="cap">Along the Nile</div>
    <h2>From the pyramids<br>to the Red Sea</h2>
    <p>On your first evening in Giza, the pyramids become the backdrop for a sound and light show when it?s running. On your last morning, you’ll return to the plateau to see the pyramids by daylight, this time from the back of a camel.</p>
    <p>In between, head north for seafood in Alexandria, sleep aboard the train to Aswan and spend three nights on the Nile. Beyond Luxor, trade the desert for the reefs of Hurghada.</p>
    <div class="stats"><div><b>10</b>Days</div><div><b>4</b>Hotel nights</div><div><b>3</b>Cruise nights</div><div><b>1</b>Sleeper train</div></div>""")]
    for i,(route,title,bg,lead,*details) in enumerate(days):
        body=f'<img class="bg" src="{photo(bg)}"><header><div class="num">{i:02}</div><div class="cap">{i+2:02} Feb 2027 &nbsp; | &nbsp; {route}</div><h2>{title}</h2></header><article><p>{lead}</p>'
        for line in details[:-1]:
            label,copy=line.split('|')
            body+=f'<p class="act"><b>{label}.</b> &nbsp;{copy}</p>'
        pages.append(page('day',body+f'<div class="meal">{details[-1]}</div></article>'))
        if i in features:
            pages.append(feature(i))
        if i==5:
            pages.append(balloon())
        if i in stays:
            city,dates,ext,room,cap1,cap2=stays[i]
            for label,ids,caption in [('Exterior',ext,cap1),('Interior',room,cap2)]:
                cls='two' if len(ids.split())==2 else 'three'
                if i==3: cls+=' deck'
                if ids==ext and i==2: cls+=' rail'
                pics=''.join(f'<img src="{photo(f)}">' for f in ids.split())
                note="<em>King bed and pool view shown for illustration. Both depend on availability.</em>" if ids.startswith("kingexample") else "Curated journeys &nbsp; · &nbsp; Egypt 2027"
                tagline=taglines[i][int(label=="Interior")]
                pages.append(page('stay',f'<div class="cap">{city} &nbsp; · &nbsp; {label}</div><h2>{tagline}</h2><div class="sub">{dates}</div><div class="gallery {cls}">{pics}</div><div class="caption">{caption}</div><div class="sig"><img src="{LOGO}" alt=""><strong>Bidesh &amp; Beyond</strong>{note}</div>'))
        if i in archives:
            title,items=archives[i]
            pages.append(page('archive',f'<div class="cap">From our archives</div><h2>{title}</h2>'+''.join(f'<figure><img src="{photo(f)}"><figcaption>{c}</figcaption></figure>' for f,c in items)))
    def block(head,copy):
        return f'<div class="block"><h3>{head}</h3><p>{copy}</p></div>'
    def closing(title,body,style):
        tag='02–11 February 2027' if style=='price' else 'Terms &amp; conditions' if style=='terms' else 'Enchanting Egypt'
        pages.append(page('info '+style,f'<img class="mark" src="{LOGO}"><div class="cap">{tag}</div><h2>{title}</h2>'+body))
    money=[('Base package','1,61,220'),('GST · 5%','8,061'),('TCS · 2%','3,224.40'),('Total per person','1,72,505.40')]
    rows=''.join(f'<div class="row {"total" if j==3 else ""}"><span>{key}</span><b>₹{val}</b></div>' for j,(key,val) in enumerate(money))
    closing('Booking &amp; Pricing',
        block('Step 1 &nbsp; · &nbsp; Booking confirmation','₹55,000 per person at booking<br><small>The full booking advance is non-refundable.</small>')+
        block('Step 2 &nbsp; · &nbsp; Remaining balance','USD 1,130 per person<br><small>Equivalent to ₹1,06,220 at ₹94 per USD. Taxes are additional.</small>')+
        '<div class="block"><h3>Price breakdown &nbsp; · &nbsp; Twin sharing</h3>'+rows+'<small>The total includes ₹11,285.40 in GST and TCS.</small></div>'+
        block('Pay separately','Mandatory tips &nbsp; · &nbsp; USD 80 per person for the trip<br>Optional Luxor balloon flight &nbsp; · &nbsp; USD 95 per person')+
        '<div class="contact"><h3>To book</h3>Confirm availability and flight details with Bidesh &amp; Beyond.<br><a href="tel:+917001347896">Call +91 70013 47896</a> &nbsp; · &nbsp; <a href="https://wa.me/917001347896">Message on WhatsApp</a></div>','price')
    def checklist(title,lead,items):
        closing(title,'<h3>'+lead+'</h3><ul>'+''.join(f'<li>{item}</li>' for item in items)+'</ul>','checklist')
    closing('Cancellation &amp; Refund Policy',"""
        <p>Your cancellation window depends on when Bidesh &amp; Beyond receives your written request. The ₹55,000 booking advance is non-refundable.</p>
        <table><tr><th>Before departure</th><th>₹55,000 advance</th><th>USD 1,130 balance</th></tr>
        <tr><td>45 days or more</td><td>Non-refundable</td><td>No payment due</td></tr>
        <tr><td>30–44 days</td><td>Non-refundable</td><td><b>50% refund</b><br><small>USD 565 equivalent if paid in full, before applicable fees.</small></td></tr>
        <tr><td>Less than 30 days<br><small>Including no-shows</small></td><td>Non-refundable</td><td>No refund</td></tr></table>
        <h3>Other provisions</h3>
        <div class="provisions">
        <p><b>Force majeure</b>No refund applies if natural disasters, extreme weather, government orders, civil unrest, airline disruptions, pandemics or other events beyond our control disrupt the tour.</p>
        <p><b>Itinerary changes</b>Bidesh &amp; Beyond may change, replace or omit parts of the itinerary for safety or operational reasons without liability.</p>
        <p><b>Processing and conversion fees</b>We deduct transaction, currency conversion and payment gateway fees from applicable refunds.</p>
        <p><b>Refund timeline</b>We process approved refunds within 14–21 working days, subject to banking and payment processing times.</p>
        </div>
        <div class="contact">Written cancellations &nbsp; · &nbsp; <a href="mailto:bideshandbeyond@gmail.com">bideshandbeyond@gmail.com</a><br>
        <a href="tel:+917001347896">Enquiries &nbsp; +91 70013 47896</a></div>""",'terms')
    checklist('What’s Included','Your Egypt package covers',[
        'Four nights in hotels rated four stars or higher, split between the Cairo and Giza area and Hurghada.',
        'Three nights on a five-star Nile cruise from Aswan to Luxor.',
        'One night on the Cairo–Aswan sleeper in a private, air-conditioned two-berth cabin with dinner and breakfast.',
        'Airport transfers in Egypt and all intercity road travel by Toyota Coaster.',
        'Admission to the listed monuments, the Abu Simbel excursion, three royal tombs in Luxor and a camel ride at Giza. The Sound and Light Show is included when operating.',
        'A half-day Dolphin House boat trip with dolphin watching, snorkelling and lunch on board.',
        'Meals as listed in the daily itinerary and two small bottles of water per person each excursion day.',
        'An English-speaking Egyptologist throughout the tour, an escort from India, Egyptian visa assistance and visa fees.'])
    checklist('What’s Excluded','Costs to plan for separately',[
        '<b>Mandatory tips of USD 80 per person</b> for guides, drivers and cruise staff for the entire trip.',
        'Travel from your home city to Mumbai and round-trip international flights. Book these independently. Meet in Mumbai on 2 February 2027.',
        'Travel and medical insurance. We strongly recommend arranging cover before departure.',
        'The optional sunrise balloon flight in Luxor costs <b>USD 95 per person</b> and depends on weather and local aviation approval.',
        'Extra Red Sea activities such as island trips, diving, jet skiing, banana boat rides and additional snorkelling. The Dolphin House trip already includes snorkelling.',
        'Alcoholic and non-alcoholic drinks, including tea, coffee, soft drinks and extra bottled water, plus cruise Wi-Fi.',
        'Laundry, calls, camera fees, washroom charges en route and anything outside the listed inclusions.'])
    qr=(BASE/'content/BideshAndBeyond_Links_QR_With_Logo.png').as_uri()
    links='https://bideshandbeyond.com/links'
    closing('Important Information',f"""
        <h3>Before you leave</h3>
        <ul>
        <li><b>Meeting in Mumbai.</b> Confirm the group flight and meeting time before booking your tickets. Allow time to collect bags and check in for the international departure on 2 February.</li>
        <li><b>Travel documents.</b> Ask the team which documents to share for visa processing. Keep your passport and booking confirmations with you during transfers.</li>
        <li><b>Overnight travel.</b> Pack a small bag for the flight and the sleeper train. Keep essentials handy for the early departure to Abu Simbel at around 5 am.</li>
        <li><b>Separate costs.</b> Budget USD 80 per person for mandatory tips. The optional sunrise balloon flight costs another USD 95 per person.</li>
        <li><b>Activities.</b> The Giza evening show depends on operation. Balloon flights require suitable weather and local approval. Wild dolphin sightings cannot be guaranteed.</li>
        </ul>
        <div class="bookinglinks"><a href="{links}"><img src="{qr}" alt="Scan to open Bidesh and Beyond links"></a><div>
        <span class="cap">Bookings &amp; enquiries</span><a href="https://wa.me/917001347896">WhatsApp +91 70013 47896</a><br>
        <a href="{links}">bideshandbeyond.com/links</a></div></div>""",'checklist notes')
    fonts=(BASE/'fonts/fonts.css').read_text(encoding='utf8').replace('file:///Users/bickydutta/Brochure Generator',BASE.as_uri())
    return '<!doctype html><meta charset="utf-8"><title>Enchanting Egypt | Bidesh &amp; Beyond</title><style>'+fonts+CSS+'</style>'+''.join(pages).replace('₹','<span class="rupee">₹</span>')

def main():
    html=CACHE/'egypt.html'
    html.write_text(build(),encoding='utf8')
    OUT.parent.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='msedge')
        p=b.new_page()
        p.emulate_media(media='print')
        p.goto(html.as_uri())
        p.evaluate('document.fonts.ready')
        assert p.evaluate('Array.from(document.images).every(img=>img.naturalWidth>0)')
        print('Layout issues',p.evaluate("""Array.from(document.querySelectorAll('section')).map((s,i)=>[i+1,...Array.from(s.children).filter(c=>!c.matches('.bg,.logo,footer')&&(c.getBoundingClientRect().bottom>s.querySelector('footer').getBoundingClientRect().top||c.getBoundingClientRect().top<s.getBoundingClientRect().top-1)).map(c=>c.tagName)]).filter(a=>a.length>1)"""))
        data=p.pdf(format='A4',print_background=True)
        b.close()
    with fitz.open(stream=data,filetype='pdf') as d:
        assert len(d)==33,len(d)
        d.embfile_add('Photograph sources.txt',attribution(),desc='Image attribution and licensing')
        d.save(OUT,garbage=4,deflate=True,deflate_fonts=True)
    with fitz.open(OUT) as pdf:
        refs={im[0] for page in pdf for im in page.get_images() if im[8]=='DCTDecode'}
        ids={sha256(pdf.extract_image(x)['image']).hexdigest():x for x in refs}
        index={}
        for name,path in used.items():
            digest=sha256(path.read_bytes()).hexdigest()
            index[name]=dict(xref=ids[digest],sha256=digest)
        INDEX.write_text(json.dumps(index,indent=2),encoding='utf8')
    print(OUT,OUT.stat().st_size)
if __name__=='__main__':
    main()
