"""Curated November photo selection for the February Bali brochure only."""
import tempfile
from html import escape
from pathlib import Path
from PIL import Image, ImageOps

# Indices refer to sorted original filenames, followed by sorted New Set files.
PAGES = [
    ('Island welcomes & temple trails', '01', [6, 18, 19, 24]),
    ('Bali Swing memories', '02', [1, 2, 3, 17]),
    ('Bali Swing & garden memories', '02', [4, 5, 37, 26]),
    ('Mountain views & waterfall memories', '03', [31, 33, 30]),
    ('By the sea', '04', [8, 16, 48, 52]),
    ('A splash of adventure', '04', [7, 11, 12, 14]),
    ('Jet ski adventures', '04', [38, 40, 43, 46]),
    ('Beachside memories', '04', [49, 51, 53, 27]),
    ('Nusa Penida moments', '05', [0, 29, 28]),
    ('Bali after dark', '06', [22, 23, 25]),
    ('Around the table', '06', [15, 10, 36]),
    ('Good company, happy memories', '07', [21, 34, 35]),
]

CAPTIONS = {
    48: 'A beach selfie to remember',
    50: 'A moment beside the coastal cliffs',
    52: 'Smiles beside the sea',
    2: 'Bali Swing above the tropical greenery',
    10: 'An evening around the table',
    28: 'A monkey selfie on Nusa Penida',
    37: 'Colourful reflections in the garden',
    38: 'Ready for a jet ski adventure',
    40: 'Smiles before riding the waves',
    43: 'Sharing a jet ski moment',
    46: 'A wave from the water',
    49: 'A moment beside the coastal cliffs',
    51: 'Together by the surf',
    53: 'Ocean breeze and island memories',
    55: 'Bali performance by torchlight',
    57: 'Fire and movement after dark',

    0: 'A quiet moment above the ocean',
    1: 'Swinging over the green canopy',
    3: 'A little adventure, shared together',
    4: 'A splash of purple in the palms',
    5: 'Reflections in a tropical garden',
    6: 'Together by the lakeside temple',
    7: 'All set for a day on the water',
    8: 'Just us and the ocean',
    11: 'Ready for a ride across the waves',
    12: 'Together on the banana boat',
    14: 'Sea breeze and happy faces',
    15: 'Lunch with the whole group',
    16: 'Friends, family and a beach day',
    17: 'A colourful stop by the river',
    18: 'Framed by Bali\'s iconic split gates',
    19: 'A group memory on the temple trail',
    21: 'A moment along the shore',
    22: 'Colour and movement on stage',
    23: 'An open-air performance after dark',
    24: 'Together on the temple steps',
    25: 'Stories shared over dinner',
    26: 'Under a canopy of woven lanterns',
    27: 'Poolside with an ocean view',
    29: 'Exploring the dramatic island cliffs',
    30: 'Coffee & tea tasting amid the greenery',
    31: 'Smiles beneath the mountain skyline',
    33: 'Making memories by the waterfall',
    34: 'Cooling off and catching up',
    35: 'Relaxing together by the pool',
    36: 'Good food, even better company',
}


def refresh_archives(html, ext, base):
    source = sorted((base / 'images/bali/Bali 2026').glob('*.jpeg'))
    source += sorted(p for p in (base / 'images/bali/Bali 2026/New Set').rglob('*') if p.suffix.lower() in ('.jpg', '.jpeg', '.png') and not p.name.startswith('._'))
    cache = Path(tempfile.gettempdir()) / 'bali_feb27_curated_v1'
    cache.mkdir(exist_ok=True)
    photos = {}
    for index in [i for _, _, ids in PAGES for i in ids]:
        original = source[index]
        target = cache / f'photo_{index:02d}.jpg'
        with Image.open(original) as raw:
            photo = ImageOps.exif_transpose(raw).convert('RGB')
            photo.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
            photo.save(target, quality=90, optimize=True)
            photos[index] = (target.as_uri(), photo.width / photo.height)

    # Remove the previous three archive pages without touching other pages.
    marker = '<div class="page archive-pg">'
    while marker in html:
        start = html.index(marker)
        html = html[:start] + html[ext.find_page_end(html, start):]

    def card(index, height, max_width):
        uri, ratio = photos[index]
        width = min(max_width, height * ratio)
        # Match the frame to the actual photo, with a slim 2mm border.
        # Natural image height preserves the entire composition without bars.
        style = f'flex:0 0 auto;width:{width + 4:.2f}mm;'
        return (f'<div class="postcard" style="{style}">'
                f'<div class="pc-inner"><img class="pc-photo" src="{uri}" '
                f'style="height:auto" alt="{escape(CAPTIONS[index], quote=True)}"></div>'
                f'<div class="pc-meta">{escape(CAPTIONS[index])}</div>'
                '</div>')

    grouped = {}
    for title, day, ids in PAGES:
        if len(ids) == 5:
            rows = ''.join(
                '<div class="arc-row">' + ''.join(card(i, 68, 80) for i in ids[start:start + 2]) + '</div>'
                for start in (0, 2, 4)
            )
        elif len(ids) == 4:
            rows = ''.join(
                '<div class="arc-row">' + ''.join(card(i, 108, 86) for i in ids[start:start + 2]) + '</div>'
                for start in (0, 2)
            )
        elif len(ids) == 2:
            rows = ''.join('<div class="arc-row">' + card(i, 108, 176) + '</div>' for i in ids)
        else:
            # Keep tall photos together; a landscape photo gets a wide row.
            ordered = ids if title in ('Bali after dark', 'Around the table', 'Nusa Penida moments') else sorted(ids, key=lambda i: photos[i][1])
            rows = '<div class="arc-row">' + ''.join(card(i, 112, 86) for i in ordered[:2]) + '</div>'
            rows += '<div class="arc-row">' + card(ordered[2], 104, 176) + '</div>'
        page = (f'<div class="page archive-pg"><div class="arc-glow"></div>'
                f'<div class="arc-hdr"><div class="arc-eyebrow">From Our Archives</div>'
                f'<div class="arc-subtitle">{title}</div></div>'
                f'<div class="arc-grid">{rows}</div></div>')
        grouped[day] = grouped.get(day, '') + page
    for day, pages in grouped.items():
        html = ext.inject_after_day(html, day, pages)
    css = '''
    .archive-pg .arc-grid {justify-content:center;gap:6mm;}
    .archive-pg .arc-row {align-items:center;gap:6mm;flex-shrink:0;}
    .archive-pg .postcard {
      box-sizing:border-box;padding:2mm 2mm 1.5mm;
      box-shadow:1px 2px 0 rgba(10,110,138,.18);
    }
    .archive-pg .pc-photo {height:auto;object-fit:initial;}
    .archive-pg .pc-meta {
      font-size:8.5pt;line-height:1.2;letter-spacing:0;
      color:#294A57;padding:2mm 0 .5mm;
    }
    '''
    return html.replace('</head>', f'<style>{css}</style></head>', 1)
