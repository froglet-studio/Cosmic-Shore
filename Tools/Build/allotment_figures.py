#!/usr/bin/env python3
"""From an allotment by the sea: a beetroot cut open, a gladiolus and red hot pokers (FigureFlora).

    python3 Tools/Build/allotment_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string, turned
from openwork_figures import bar
from wild_figures import ROOM, UP
import world as W

np = W.np


def petal(f, base, d, face, long, wide, rows, part, curl=0.0, cols=2):
    """One petal from `base` along d, its face to `face`: `cols` columns of tiles, broad past the middle, round at the end; `curl` bends its tip to the face."""
    s = W.unit(np.cross(face, d))
    at = lambda q: base + d * long * q + face * curl * long * q * q
    for i in range(rows):
        q0, q1 = i / rows, (i + 1) / rows
        q = (q0 + q1) / 2
        w = wide * math.sin(math.pi * (0.10 + 0.80 * q)) ** 0.75
        p0, p1 = at(q0), at(q1)
        g = W.unit(p1 - p0)
        n = W.unit(np.cross(g, s))
        n = n if float(np.dot(n, face)) > 0 else -n
        for j in range(cols):
            e = (j + 0.5) / cols - 0.5
            f.plate((p0 + p1) / 2 + s * e * w + n * abs(e) * w * 0.14, W.unit(n - s * e * 0.5), g, (w / cols * 0.93, 1.8, float(np.linalg.norm(p1 - p0)) * 0.94), part)


def beetroot():
    """Half a beetroot, cut from the top to the tail: ring inside ring, the crystal in the smallest, a whip of a root and five leaves on thick stems."""
    f = Figure()

    def edge(a, k):
        c, s = math.cos(a), math.sin(a)
        y = 52.0 * s if s > 0 else 58.0 * s - 15.0 * max(0.0, -s - 0.72) / 0.28
        return RIGHT * 64.0 * c * k + UP * y * k
    for k, wide, part in ((0.98, 7.0, "skin"), (0.77, 11.0, "flesh"), (0.53, 9.0, "flesh"), (0.32, 6.0, "flesh")):
        n = max(12, round(TAU * 60.0 * k / 9.4))
        for i in range(n):
            p, q = edge(TAU * i / n, k), edge(TAU * (i + 1) / n, k)
            bar(f, p, q, NEAR, wide, 3.0, part)
    for row in range(2):          # the skin round the edge of the slice
        for i in range(36):
            a = TAU * (i + 0.5 * row) / 36
            p, q = (edge(b, 1.03 - 0.05 * row) - NEAR * (8.0 + 13.0 * row) for b in (a, a + TAU / 36))
            bar(f, p, q, W.unit(np.cross(q - p, NEAR)), 11.5, 2.2, "skin")
    for i in range(5):          # struts behind the cut face carry the rings
        a = TAU * i / 5 + math.pi / 2
        string(f, [edge(a, 0.98) - NEAR * 5.0, edge(a, 0.62) - NEAR * 6.0, edge(a, 0.30) - NEAR * 5.0], [3.0, 2.8, 2.6], 0.9, "flesh")
    string(f, [UP * -76.0 - NEAR * 2.0, UP * -94.0 - NEAR * 4.0 + RIGHT * 3.0, UP * -116.0 - NEAR * 4.0 - RIGHT * 4.0, UP * -140.0 + RIGHT * 9.0], [13.0, 7.0, 4.0, 1.8], 0.9, "root", root=True)
    for i, (x, tilt) in enumerate(((0.0, 0.0), (-9.0, -0.34), (9.0, 0.36), (-16.0, -0.80), (16.0, 0.78))):
        b = UP * (52.0 - abs(x) * 0.35) + RIGHT * x - NEAR * (4.0 + 3.0 * (i % 2))
        d = W.unit(UP * math.cos(tilt) + RIGHT * math.sin(tilt))
        long = 62.0 - 14.0 * abs(tilt)
        m = b + d * long * 0.55
        c = b + d * long + RIGHT * 6.0 * tilt
        string(f, [b, m, c], [7.6, 6.4, 5.4], 0.85, "rib")
        g = W.unit(d + RIGHT * tilt * 0.35)
        s = np.cross(NEAR, g)
        blade = 76.0 - 14.0 * abs(tilt)
        string(f, [c, c + g * blade * 0.5, c + g * blade * 0.94], [5.0, 3.6, 2.0], 0.9, "rib")
        for r in range(7):
            q = (r + 0.5) / 7
            w = 21.0 * math.sin(math.pi * (0.16 + 0.76 * q)) ** 0.8 
            for e in (-1.0, 1.0):
                f.plate(c + g * blade * q + s * e * (w / 2 + 3.4) + NEAR * 2.0, W.unit(NEAR - s * e * 0.40), W.unit(g + s * e * 0.12), (w, 1.8, blade / 7 * 0.92), "leaf")
    return f.finish(19.0, heart=ROOM)


def gladiolus():
    """A gladiolus: one tall spike leaning a little, flowers up one side of it from open at the foot to buds at the tip, and a fan of sword leaves."""
    f = Figure()
    low, high = -178.0, 184.0
    stem = lambda y: UP * y - NEAR * 16.0 + RIGHT * (9.0 * math.sin((y - low) / 150.0))
    ys = np.linspace(low, high, 12)
    string(f, [stem(y) for y in ys], [6.6 - 3.8 * i / 11 for i in range(12)], 0.9, "stem", root=True)

    def bloom(c, d, size, open_):
        x = W.unit(np.cross(UP, d))
        y = np.cross(d, x)
        for i in range(6):
            a = TAU * i / 6 + math.pi / 6
            o = x * math.cos(a) + y * math.sin(a)
            g = W.unit(o * open_ + d * (1.12 - open_))
            face = W.unit(d - g * float(np.dot(d, g)))
            petal(f, c + o * 13.0 * size - d * 4.0 * (i % 2), g, face, 44.0 * size, 42.0 * size * (1.0 if open_ > 0.6 else 0.62), 4, "petal", 0.10 if open_ > 0.6 else 0.0)
    blooms = ((0.0, 0.0, 1.0, 0.90), (54.0, 1.0, 0.92, 0.86), (-58.0, 0.6, 1.05, 0.92), (96.0, -0.8, 0.78, 0.80), (128.0, 0.7, 0.60, 0.45), (152.0, -0.6, 0.46, 0.30), (170.0, 0.4, 0.34, 0.20))
    for y, side, size, open_ in blooms:
        d = W.unit(NEAR + RIGHT * side * 0.62 + UP * 0.10)
        c = stem(y) + (NEAR * 16.0 - RIGHT * float(np.dot(stem(y), RIGHT)) if y == 0.0 else NEAR * 9.0 + RIGHT * side * 13.0 * size)
        bloom(c, d, size, open_)
        b = stem(y - 12.0 * size)
        string(f, [b, (b + c) / 2 - UP * 3.0 - d * 8.0 * size, c - d * 6.0 * size - UP * 13.0 * size], [4.0, 5.0, 4.0], 0.8, "bract")
    for i in range(9):          # the throat of the flower that holds the crystal
        a, b = TAU * i / 9, TAU * (i + 1) / 9
        bar(f, (RIGHT * math.cos(a) + UP * math.sin(a)) * 16.0 - NEAR * 5.0, (RIGHT * math.cos(b) + UP * math.sin(b)) * 16.0 - NEAR * 5.0, NEAR, 6.0, 5.0, "petal")
    for i, (t, long) in enumerate(((-0.27, 188.0), (0.24, 204.0), (-0.46, 140.0), (0.44, 152.0))):
        d = W.unit(UP * math.cos(t) + RIGHT * math.sin(t) - NEAR * 0.10)
        s = W.unit(np.cross(NEAR, d))
        b = stem(low) + RIGHT * 9.0 * t - NEAR * (6.0 + 5.0 * i)
        n = round(long / 12.0)
        for j in range(n):
            q = (j + 0.5) / n
            w = 15.0 * min(1.0, (0.35 + 3.0 * q)) * min(1.0, 3.2 * (1.03 - q))
            for e in (-1.0, 1.0):
                f.plate(b + d * long * q + s * e * w * 0.27 + RIGHT * t * 26.0 * q * q, W.unit(NEAR + s * e * 0.35), d, (w * 0.50, 1.8, long / n * 0.94), "leaf")
    return f.finish(17.0, heart=ROOM)


def red_hot_poker():
    """Red hot pokers: three straight bare stems, each with a torch of narrow bells packed close, hanging at the foot and still pointing up at the tip, over a mop of grass."""
    f = Figure()
    foot = UP * -142.0
    for k, (o, top, size) in enumerate(((RIGHT * 26.0 - NEAR * 14.0, 150.0, 1.0), (RIGHT * -36.0 + NEAR * 6.0, 96.0, 0.92), (RIGHT * 64.0 + NEAR * 20.0, 58.0, 0.82))):
        tip = o * 1.25 + UP * top
        long = 98.0 * size
        base = tip - UP * long
        string(f, [foot + o * 0.22, (foot + o * 0.22) * 0.45 + base * 0.55 + o * 0.10, base, tip - UP * 5.0], [6.4, 5.6, 5.0, 3.0], 0.9, "stem", root=(k == 0))
        rows = 13
        for r in range(rows):
            q = 1.0 - (1.0 - (r + 0.5) / rows) ** 1.25
            y = base + UP * long * q
            fat = (8.5 + 9.0 * math.sin(math.pi * min(1.0, 0.24 + 0.70 * q))) * size
            m = 9
            droop = -1.25 + 2.5 * max(0.0, q - 0.12) ** 1.1
            for i in range(m):
                d = turned(0, 1, TAU * (i + 0.5 * (r % 2)) / m)
                g = W.unit(d * (1.0 - 0.72 * q) + UP * droop)
                n = W.unit(d - g * float(np.dot(d, g)))
                L = (19.0 - 7.0 * q) * size
                c = y + d * fat * (0.62 if q < 0.85 else 0.42) + g * L * 0.35
                f.plate(c, n, g, (TAU * fat / m * 0.52 + 1.4, 3.4, L), "bell")
    for i in range(17):          # the grass, folded over at the end
        d = turned(i, 0, 0.5)
        far = 58.0 + 26.0 * ((i * 7) % 5) / 4.0
        up = 74.0 + 34.0 * ((i * 3) % 4) / 3.0
        b = foot + d * 5.0
        string(f, [b, b + d * far * 0.32 + UP * up * 0.72, b + d * far * 0.74 + UP * up, b + d * far * 1.15 + UP * up * 0.66], [5.4, 5.6, 4.4, 2.0], 0.32, "leaf", step=12.5)
    return f.finish(18.0, heart=ROOM)


SPECIES = {
    "Beetroot": (beetroot, "half a beetroot cut from the top to the tail, ring inside ring with the crystal in the smallest, a whip of a root and leaves on thick stems",
        "Cut it and it keeps count of its own weeks. Everything it touches remembers. Each element is its own plant."),
    "Gladiolus": (gladiolus, "a tall spike with flowers up one side, open at the foot and in bud at the tip, in a fan of sword leaves",
        "It opens from the bottom up and never hurries the top. Bring your own sword. Each element is its own plant."),
    "RedHotPoker": (red_hot_poker, "three bare stems, each with a torch of narrow bells, hanging at the foot and pointing up at the tip, over a mop of grass",
        "Do not pick it up by the wrong end. There is no right end. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
