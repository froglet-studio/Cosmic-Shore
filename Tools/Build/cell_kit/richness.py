#!/usr/bin/env python3
"""
How rich a cell is to FLY, measured, so that "it needs more detail" is a number to work on and not a feeling.

    python3 Tools/Build/cell_kit/richness.py [key ...]        # a row for each cell, the poorest first
    python3 Tools/Build/cell_kit/richness.py --shipped        # the same for the worlds the game shipped before the kit

A picture from outside flatters a cell: twelve big things round a ball fill it. A pilot is inside, looking along the way. So
this flies: 240 places on level circles round the core at three heights, each looking along its way through a 90 degree view
that is 32 by 18 windows, at the world and its grown plants (creatures are left out: they move).

    view    windows with something in them within 600 units, middle view (per cent)
    bare    views with fewer than one window in twenty filled (per cent). A pilot there sees the void
    three   views with something near (under 120), something in the middle (to 350) and something far (per cent). This is depth
    close   prisms within 90 units, middle view: what passes the wing
    grain   how many times longer the long prisms are than the short ones (90th against 10th of a hundred): one size of brick reads as plain
    parts   kinds of thing the world is built of (its w.part names)
"""
from __future__ import annotations

import glob
import os
import sys

import numpy as np

import cell
import look
import world as W

HEIGHTS = (470.0, 640.0, 850.0)
PLACES = 80
WIDE, TALL = 32, 18
FAR = 600.0


def views(P, seed=11):
    """[(filled windows, near, middle, far, close)] of every place flown."""
    rng = np.random.default_rng(seed)
    out = []
    for r in HEIGHTS:
        for _ in range(PLACES):
            up = W.unit(rng.normal(size=3))
            ahead = W.unit(np.cross(up, rng.normal(size=3)))
            d = P - up * r
            n = np.linalg.norm(d, axis=1)
            z = d @ ahead
            x, y = (d @ np.cross(up, ahead)) / np.maximum(z, 1e-6), (d @ up) / np.maximum(z, 1e-6)
            seen = (z > 4) & (np.abs(x) < 1) & (np.abs(y) < TALL / WIDE)
            m = n[seen]
            inside = seen & (n < FAR)
            win = ((x[inside] + 1) / 2 * WIDE).astype(int) * TALL + ((y[inside] * WIDE / TALL + 1) / 2 * TALL).astype(int)
            out.append((len(np.unique(win)) / (WIDE * TALL), (m < 120).any(), ((m >= 120) & (m < 350)).any(), (m >= 350).any(), (n < 90).sum()))
    return np.array(out, float)


def measure(pos, size, parts):
    v = views(pos)
    s = size.max(1)
    return {"view": 100 * np.median(v[:, 0]), "bare": 100 * (v[:, 0] < 0.05).mean(), "three": 100 * v[:, 1:4].all(1).mean(),
            "close": np.median(v[:, 4]), "grain": np.percentile(s, 90) / np.percentile(s, 10), "parts": parts, "prisms": len(pos)}


def of_cell(m):
    w, _fit = cell.build(m)
    if w.outside:
        print(f"{m.NAME}: {w.outside} prisms were refused, inside the core's 416 or outside the membrane's 1176")
    plants, _grown = look.planted(w, m.FLORA)
    P, S = np.array(w.c), np.array(w.s)
    if plants:
        grown = np.array(plants)
        P, S = np.vstack([P, grown[:, :3]]), np.vstack([S, grown[:, 7:10]])
    return measure(P, S, len(set(w.tag)))


def show(rows):
    print(f"{'':<22}{'view':>6}{'bare':>6}{'three':>6}{'close':>6}{'grain':>6}{'parts':>6}{'prisms':>8}")
    for name, r in sorted(rows, key=lambda x: x[1]["view"] - x[1]["bare"]):
        print(f"{name[:21]:<22}{r['view']:>6.0f}{r['bare']:>6.0f}{r['three']:>6.0f}{r['close']:>6.0f}{r['grain']:>6.1f}{r['parts']:>6}{r['prisms']:>8,}")


def main(argv):
    if "--shipped" in argv:
        rows = []
        for path in sorted(glob.glob(os.path.join(cell.REPO, "Assets/Resources/PrismLayouts/*.bytes"))):
            with open(path, "rb") as fh:
                b = W.decode(fh.read())
            rows.append((os.path.basename(path).split("_")[0].replace("Spawnable", ""), measure(b["pos"], b["size"], 0)))
        show(rows)
    else:
        show([(m.NAME, of_cell(m)) for m in cell.cells(argv)])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
