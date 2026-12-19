import os as _os
_WORK = _os.environ.get('LADDER_WORK', '/tmp/ladder')
_LAD = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import json, os
from PIL import Image, ImageDraw
T = (_WORK + '/test/shots/tiles/'); S = (_WORK + '/test/shots/')
m = json.load(open(T + 'manifest.json'))
def tile(f, w, h):
    return Image.open(T + f + '.png').convert('RGB').resize((w, h), Image.LANCZOS)
def grid(items, cols, w, h, out):
    if not items: return
    rows = (len(items) + cols - 1) // cols
    img = Image.new('RGB', (cols * w, rows * h), (6, 11, 20)); d = ImageDraw.Draw(img)
    for i, it in enumerate(items):
        x, y = (i % cols) * w, (i // cols) * h
        img.paste(tile(it['f'], w, h), (x, y)); d.rectangle([x, y, x + w - 1, y + h - 1], outline=(29, 42, 61)); d.text((x + 8, y + h - 18), it['label'], fill=(255, 210, 122))
    img.save(out); print('wrote', out, img.size)
grid(m['rungs'], 5, 400, 300, S + 'rungs.png')
grid(m['alts'], 6, 330, 248, S + 'rungs_alternates.png')
for d_ in ('down', 'up'):
    rows = m[d_]
    if not rows: continue
    w, h = 320, 240
    for part, chunk in enumerate([rows[:10], rows[10:]]):
        if not chunk: continue
        img = Image.new('RGB', (5 * w, len(chunk) * h), (6, 11, 20)); d = ImageDraw.Draw(img)
        for r, row in enumerate(chunk):
            for c, f in enumerate(row['tiles']):
                img.paste(tile(f, w, h), (c * w, r * h)); d.rectangle([c * w, r * h, c * w + w - 1, r * h + h - 1], outline=(29, 42, 61))
            d.text((8, r * h + h - 18), row['label'] + '   t = 0, 0.25, 0.5, 0.75, 1', fill=(255, 210, 122))
        out = S + 'mids_%s%s.png' % (d_, '' if part == 0 else '_2'); img.save(out); print('wrote', out, img.size)
