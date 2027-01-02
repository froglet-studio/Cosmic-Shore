#!/usr/bin/env python3
"""Every drawn plant (FigureFlora) side by side, in seconds: small pictures on contact sheets, to find the crude ones.

    python3 Tools/Build/figure_sheets.py OUT_DIR [Species ...]     # all of them, 48 to a sheet: OUT_DIR/sheet_00.png ...

It reads the tables the game reads (Assets/_SO_Assets/Lifeforms/Figures/*.bytes) and paints boxes back to front, so it
shows shape only: no glow, no team colour, one view. A flat plant seen from its edge looks thin here and is not at fault.
Before you call one crude, draw it properly with its own *_figures.py module.
"""
from __future__ import annotations

import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "cell_kit")]

import numpy as np
from PIL import Image, ImageDraw

from flora_figure import decode

TABLES = HERE.parents[1] / "Assets/_SO_Assets/Lifeforms/Figures"
SIZE, COLUMNS, PER_SHEET = 240, 8, 48
VIEW = (0.9, 0.22, 0.55)          # the "side" view of fungi_figures.main
CORNERS = np.array([[x, y, z] for z in (-0.5, 0.5) for y in (-0.5, 0.5) for x in (-0.5, 0.5)])
FACES = ((1, 3, 7, 5), (0, 4, 6, 2), (2, 6, 7, 3), (0, 1, 5, 4), (4, 5, 7, 6), (0, 2, 3, 1))


def turned(q):
    """Rotation matrices from (x, y, z, w) quaternions."""
    x, y, z, w = q.T
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1),
                     np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1),
                     np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], 1)


def picture(path):
    """(name, a SIZE px picture) of one plant."""
    d = decode(Path(path).read_bytes())
    pos = d["pos"]
    corners = pos[:, None] + np.einsum("nij,nkj->nki", turned(d["quat"]), CORNERS[None] * d["size"][:, None])
    mid, span = (pos.max(0) + pos.min(0)) / 2, np.ptp(pos, axis=0).max()
    ahead = -np.array(VIEW) / np.linalg.norm(VIEW)
    right = np.cross([0, 1, 0], ahead)          # Unity is left-handed: this way round the picture is not a mirror image
    right /= np.linalg.norm(right)
    up = np.cross(ahead, right)
    seen = corners - (mid - ahead * span * 1.45)
    scale = SIZE / np.tan(np.radians(25)) / (seen @ ahead)
    px, py = SIZE + (seen @ right) * scale, SIZE - (seen @ up) * scale
    quads = []
    for face in FACES:
        a, b, c = (seen[:, face[i]] for i in (0, 1, 3))
        middle = seen[:, face].mean(1)
        normal = np.cross(b - a, c - a)
        normal *= np.sign((normal * (middle - seen.mean(1))).sum(1))[:, None]
        light = np.abs(normal @ np.array([0.3, 0.8, 0.5])) / (np.linalg.norm(normal, axis=1) + 1e-9)
        for i in np.where((normal * middle).sum(1) < 0)[0]:
            quads.append((float(np.linalg.norm(middle[i])), i, face, float(light[i])))
    big = Image.new("RGB", (2 * SIZE, 2 * SIZE), (4, 6, 22))
    pen = ImageDraw.Draw(big)
    for _, i, face, light in sorted(quads, key=lambda q: -q[0]):
        pen.polygon([(px[i, j], py[i, j]) for j in face], fill=(0, int(60 + 70 * light), int(110 + 80 * light)), outline=(0, 200, 225))
    return Path(path).stem, big.resize((SIZE, SIZE), Image.LANCZOS)


def main(argv: list[str]) -> int:
    if not argv or argv[0].startswith("-"):
        print(__doc__)
        return 2
    out = Path(argv[0])
    out.mkdir(parents=True, exist_ok=True)
    paths = [TABLES / f"{name}.bytes" for name in argv[1:]] or sorted(TABLES.glob("*.bytes"))
    with Pool() as pool:
        done = pool.map(picture, paths, chunksize=4)
    for start in range(0, len(done), PER_SHEET):
        page = done[start:start + PER_SHEET]
        sheet = Image.new("RGB", (COLUMNS * SIZE, -(-len(page) // COLUMNS) * SIZE))
        pen = ImageDraw.Draw(sheet)
        for i, (name, image) in enumerate(page):
            at = (i % COLUMNS * SIZE, i // COLUMNS * SIZE)
            sheet.paste(image, at)
            pen.text((at[0] + 4, at[1] + 3), name, fill=(255, 255, 120))
        sheet.save(out / f"sheet_{start // PER_SHEET:02d}.png")
    print(f"{len(done)} plants on {-(-len(done) // PER_SHEET)} sheets in {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
