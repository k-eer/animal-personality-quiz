import json
import pathlib
import sys
import urllib.parse
import urllib.request
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent.parent
photos = json.loads((ROOT / 'src/animal-quiz/data/photo_urls.json').read_text())
species = sys.argv[1] if len(sys.argv) > 1 else None
CELL = 150
COLS = 7
LABEL = 18

items = []
for sid in ['dogs', 'horses', 'rabbits', 'parrots']:
    if species and sid != species:
        continue
    for bid, url in photos.get(sid, {}).items():
        items.append((sid, bid, url))

rows = (len(items) + COLS - 1) // COLS
sheet = Image.new('RGB', (COLS * CELL, rows * (CELL + LABEL)), '#FFFDF9')
draw = ImageDraw.Draw(sheet)

for i, (sid, bid, url) in enumerate(items):
    col, row = i % COLS, i // COLS
    x, y = col * CELL, row * (CELL + LABEL)
    try:
        proxy = 'https://images.weserv.nl/?url=' + urllib.parse.quote(url.replace('https://', '').replace('http://', ''), safe='') + '&w=150&h=150&fit=cover'
        with urllib.request.urlopen(proxy, timeout=25) as r:
            data = r.read()
        im = Image.open(__import__('io').BytesIO(data)).convert('RGB').resize((CELL - 6, CELL - 6))
        sheet.paste(im, (x + 3, y + 3))
    except Exception:
        draw.rectangle([x + 3, y + 3, x + CELL - 3, y + CELL - 3], fill='#F0D4B4')
        draw.text((x + 8, y + 64), 'ERR', fill='#C05B36')
    draw.text((x + 5, y + CELL + 1), bid[:20], fill='#3E2F28')

out = ROOT / 'tmp_render' / f'sheet_{species or "all"}.jpg'
out.parent.mkdir(exist_ok=True)
sheet.save(out, quality=82)
print(out, sheet.size, len(items))
