"""Make the website's HyperSea backdrop plates (app/assets/sea/0-4.webp), its welcome scene (app/assets/scene.webp) and
the rail's game scenes (app/assets/scenes/0-10.webp)
from the froglet.games art, with the map's labels, markers and info boxes painted out (WEBSITE.md, "The HyperSea").

    python3 Docs/LoopAtlas/web/tools/sea_art.py <path to a Cosmic-Shore-landing-page checkout>

Needs Pillow and numpy. Plate 0 is the clean galaxy (the site's hypersea/galaxy.webp with its markers removed); 1-4 are
hypersea/map/{arm,sector,neighbourhood,cell}.webp. Run once when the site's art changes; the outputs are committed.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

OUT = Path(__file__).resolve().parent.parent / 'app' / 'assets'
W, H = 1600, 1173


def box(a, r):  # mean over a (2r+1)^2 square, edges clamped
    a = np.pad(a, ((r + 1, r), (r + 1, r)), mode='edge').astype(np.float64)
    c = a.cumsum(0); a = c[2 * r + 1:] - c[:-2 * r - 1]
    c = a.cumsum(1); a = c[:, 2 * r + 1:] - c[:, :-2 * r - 1]
    return a / (2 * r + 1) ** 2


def runs(mask, axis, minlen):  # keep the pixels that lie in a run of at least minlen along an axis
    m = mask if axis == 1 else mask.T
    out = np.zeros_like(m)
    for i, row in enumerate(m):
        d = np.diff(np.concatenate([[0], row.astype(np.int8), [0]]))
        for a, b in zip(np.where(d == 1)[0], np.where(d == -1)[0]):
            if b - a >= minlen:
                out[i, a:b] = True
    return out if axis == 1 else out.T


def fill(A, m):  # paint the masked pixels from the unmasked ones around them, from the outside in
    w = 1 - m; out = A.copy()
    for r in (8, 16, 32, 64, 128):
        bw = box(w, r)
        f = np.stack([box(out[..., k] * w, r) for k in range(3)], 2) / (bw[..., None] + 1e-9)
        take = (m > 0.5) & (bw > 0.05) & (w < 0.5)
        out[take] = f[take]; w = np.where(take, 1.0, w)
    return out


def clean(im, grey=(0.2, 0.55), dark=0.72, hmin=22, vmin=9, grow=5, rects=(), circles=(), lines=()):
    """The labels' text goes with a median filter; their plates (grey or darker than around them, at least hmin x vmin)
    and the given marks are found and painted over."""
    med = im.filter(ImageFilter.MedianFilter(7)).filter(ImageFilter.MedianFilter(5))
    A = np.asarray(med).astype(float) / 255
    mx, mn = A.max(2), A.min(2); s = (mx - mn) / (mx + 1e-6); v = mx
    cand = (s < grey[0]) & (v < grey[1])
    if dark: cand |= v < dark * box(v, 30)
    plate = runs(cand, 1, hmin) & runs(cand, 0, vmin)
    mk = Image.fromarray((plate * 255).astype(np.uint8)); d = ImageDraw.Draw(mk)
    for (x0, y0, x1, y1) in rects: d.rectangle([x0 - 7, y0 - 7, x1 + 7, y1 + 7], fill=255)
    for (x, y, r) in circles: d.ellipse([x - r - 8, y - r - 8, x + r + 8, y + r + 8], fill=255)
    for (x0, y0, x1, y1, w) in lines: d.line([x0, y0, x1, y1], fill=255, width=w)
    m = (box(np.asarray(mk).astype(float) / 255, grow) > (0.004 if grow > 8 else 0.01)).astype(float)
    return Image.fromarray((fill(A, m).clip(0, 1) * 255).astype(np.uint8))


def save(im, i, blur, sat=1.1):
    im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(blur))
    ImageEnhance.Color(im).enhance(sat).save(OUT / 'sea' / f'{i}.webp', 'WEBP', quality=74)


def main(site):
    hs = Path(site) / 'assets' / 'hypersea'; mp = hs / 'map'
    (OUT / 'sea').mkdir(parents=True, exist_ok=True)
    # 0: the galaxy, its markers (the Heart, Tumult, the route and its crosses) softened away, on a square of its own dark
    g = Image.open(hs / 'galaxy.webp').convert('RGB')
    heavy = g.filter(ImageFilter.GaussianBlur(28)); mask = Image.new('L', g.size, 0); d = ImageDraw.Draw(mask)
    for (x, y, r) in [(600, 586, 26), (612, 618, 30), (598, 918, 34)]: d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    d.rectangle([588, 600, 612, 930], fill=255)
    for (x, y) in [(291, 334), (326, 386), (381, 393), (430, 407), (289, 425), (297, 432), (345, 444), (270, 453), (235, 485), (314, 488), (302, 499)]:
        d.ellipse([2 * x - 14, 2 * y - 14, 2 * x + 14, 2 * y + 14], fill=255)
    g = Image.composite(heavy, g, mask.filter(ImageFilter.GaussianBlur(8))).filter(ImageFilter.GaussianBlur(1.5))
    c = Image.new('RGB', (W, H), g.getpixel((5, 5))); c.paste(g.resize((H, H), Image.LANCZOS), ((W - H) // 2, 0))
    c.save(OUT / 'sea' / '0.webp', 'WEBP', quality=74)
    arm = clean(Image.open(mp / 'arm.webp').convert('RGB'),
                rects=[(918, 191, 988, 212), (791, 215, 1012, 237), (918, 286, 1012, 314), (1105, 297, 1187, 323), (700, 360, 729, 384), (877, 373, 952, 398), (1001, 475, 1074, 503), (1139, 660, 1181, 685)],
                circles=[(899, 299, 24), (977, 488, 25)], lines=[(977, 505, 977, 1320, 7)])
    save(arm, 1, 3)
    save(clean(Image.open(mp / 'sector.webp').convert('RGB'), grey=(0.25, 0.6), dark=0.8, hmin=14, vmin=6, grow=7).crop((0, 60, 1718, 1320)), 2, 1.6)
    save(clean(Image.open(mp / 'neighbourhood.webp').convert('RGB')), 3, 1.2)
    save(clean(Image.open(mp / 'cell.webp').convert('RGB').crop((700, 0, 1800, 806)), grey=(0.26, 0.58), dark=0, hmin=12, vmin=6, grow=12), 4, 1.4)
    Image.open(hs / 'scenes' / '025_0000.webp').convert('RGB').resize((1600, 900), Image.LANCZOS).save(OUT / 'scene.webp', 'WEBP', quality=76)
    # the rail's shelf banners and the player's track covers: eleven scenes of the game, in this order
    (OUT / 'scenes').mkdir(exist_ok=True)
    for i, n in enumerate(['020_0002', '027_0000', '016_0005', '029_0001', '021_0012', '025_0000', '018_0003', '019_0002', '019_0004', '023_0000', '030_0008']):
        Image.open(hs / 'scenes' / f'{n}.webp').convert('RGB').resize((480, 270), Image.LANCZOS).save(OUT / 'scenes' / f'{i}.webp', 'WEBP', quality=72)


if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])
