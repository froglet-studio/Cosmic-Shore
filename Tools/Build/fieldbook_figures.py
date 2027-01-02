#!/usr/bin/env python3
"""From a field book: how leaves stand on a stem, and what the sea does to a headland."""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from margin_figures import P, body
from plains_figures import hose
from nursery_figures import lit, shell
from wild_figures import ROOM, UP
import world as W

np = W.np


def at(x, y, z=0.0):
    return RIGHT * float(x) + UP * float(y) + NEAR * float(z)


def shape(f, side, ox, oy, k, part, deep=6.0, step=4.7, holes=(), flip=1.0):
    """An outline at (ox, oy), k times its own size: tiles on both faces, a bright bar along every side."""
    side = [(ox + flip * k * x, oy + k * y) for x, y in side]
    def within(x, y):
        s, j = False, len(side) - 1
        near = 1e9
        for i in range(len(side)):
            (x0, y0), (x1, y1) = side[i], side[j]
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                s = not s
            L2 = (x1 - x0) ** 2 + (y1 - y0) ** 2 + 1e-9
            q = min(1.0, max(0.0, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / L2))
            near = min(near, math.hypot(x - x0 - q * (x1 - x0), y - y0 - q * (y1 - y0)))
            j = i
        return s and near > 4.4, near
    for (x0, y0), (x1, y1) in zip(side, side[1:] + side[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(L / 8.0))
        for i in range(n):
            q = (i + 0.5) / n
            f.plate(at(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q), NEAR, W.unit(RIGHT * (x1 - x0) + UP * (y1 - y0)), (4.2, 6.0, L / n * 0.93), part)
    xs, ys = [p[0] for p in side], [p[1] for p in side]
    for i in range(int(min(xs) / step) - 1, int(max(xs) / step) + 2):
        for j in range(int(min(ys) / step) - 1, int(max(ys) / step) + 2):
            x, y = step * (i + 0.5), step * (j + 0.5)
            ok, near = within(x, y)
            if not ok or any(math.hypot(x - ox - flip * k * a, y - oy - k * b) < r for a, b, r in holes):
                continue
            for g in (-1.0, 1.0):
                f.plate(at(x, y, g * (2.6 + deep * min(1.0, near / 14.0))), NEAR * g, UP, (step * 0.94, 2.6, step * 0.94), part)


def curve(pts, n=8):
    """A smooth line through the points."""
    pts = [np.array(p, float) for p in pts]
    out = []
    for i in range(len(pts) - 1):
        a, b, c, d = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for q in np.linspace(0.0, 1.0, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * q + (2 * a - 5 * b + 4 * c - d) * q * q + (3 * b - a - 3 * c + d) * q ** 3))
    return out + [pts[-1]]


def leaf(f, c, d, L, w, part):
    """A pointed leaf in two halves folded along its rib, from c along d."""
    d = W.unit(d)
    v = W.unit(np.cross(d, NEAR))
    n = max(5, round(L / 4.5))
    for i in range(n):
        q = (i + 0.5) / n
        h = max(1.6, w * math.sin(math.pi * q ** 0.74) ** 1.05)
        p = c + d * L * q + NEAR * 7.0 * math.sin(math.pi * q)
        for s in (-1.0, 1.0):
            f.plate(p + v * s * (0.9 + h / 2.0) - NEAR * h * 0.16, W.unit(NEAR + v * s * 0.34), d, (h, 2.4, L / n * 0.92), part)


def turns_pairs_or_rings():
    """The three ways leaves stand on a stem, side by side: left, one at a time, first this side and then that, in the middle, two by two, facing each other, right, in rings of five all round the stem."""
    f = Figure()

    def stem(x):
        string(f, [at(x, -94.0), at(x + 1.0, -30.0), at(x - 1.0, 30.0), at(x, 84.0)], [4.6, 4.4, 4.0, 3.2], 4.0, "stem", step=6.4)
    x = -66.0
    stem(x)
    for k in range(7):
        s = 1.0 if k % 2 else -1.0
        leaf(f, at(x + 3.0 * s, -74.0 + 22.0 * k), at(s, 0.55), 36.0 - 1.6 * k, 13.0 - 0.5 * k, "leaf")
    leaf(f, at(x, 87.0), UP, 17.0, 7.0, "leaf")
    x = 14.0
    stem(x)
    for k, y in enumerate((-80.0, -44.0, 17.0, 50.0)):
        for s in (-1.0, 1.0):
            leaf(f, at(x + 3.0 * s, y), at(s, 0.55), 35.0 - 2.4 * k, 13.0 - 0.7 * k, "leaf")
    leaf(f, at(x, 87.0), UP, 17.0, 7.0, "leaf")
    x = 78.0
    stem(x)
    for k in range(4):
        for j in range(6):
            a = TAU * (j + 0.5 * (k % 2)) / 6 + 0.26
            u = at(math.cos(a), 0.0, math.sin(a))
            L, w = 31.0 - 2.4 * k, 9.4 - 0.7 * k
            c = at(x, -66.0 + 42.0 * k)
            v = W.unit(np.cross(UP, u))
            for i in range(5):
                q = (i + 0.5) / 5
                h = w * math.sin(math.pi * q ** 0.8) ** 0.8
                t = W.unit(u * L + UP * 26.0 * math.cos(1.9 * q))
                f.plate(c + u * (4.0 + L * q) + UP * 14.0 * math.sin(1.9 * q), W.unit(np.cross(v, t)), t, (h * 1.5, 2.4, L / 5 * 1.02), "leaf")
    leaf(f, at(x, 87.0), UP, 17.0, 7.0, "leaf")
    lit(f, clear=12.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def sea_wins():
    """What the sea does to a headland, from left to right: a high cliff with a cave in its foot, an arch cut right through its end, a tall stack left standing by itself when the arch fell, and a low stump, all in a line in the waves."""
    f = Figure()
    B = -40.0
    cliff = [(-98.0, B), (-98.0, 52.0), (-78.0, 55.0), (-56.0, 50.0), (-34.0, 47.0), (-17.0, 40.0), (-13.0, 10.0), (-15.0, B), (-28.0, B), (-28.0, -12.0), (-32.0, 6.0), (-40.0, 14.0), (-48.0, 6.0), (-52.0, -12.0), (-52.0, B),
             (-66.0, B), (-67.0, -22.0), (-73.0, -14.0), (-80.0, -22.0), (-81.0, B)]
    stack = [(16.0, B), (18.0, -8.0), (15.0, 18.0), (19.0, 40.0), (28.0, 45.0), (36.0, 37.0), (35.0, 6.0), (40.0, -18.0), (42.0, B)]
    stump = [(60.0, B), (63.0, -22.0), (72.0, -15.0), (82.0, -20.0), (87.0, B)]
    for side, part, deep in ((cliff, "cliff", 13.0), (stack, "stack", 11.0), (stump, "stump", 9.0)):
        shape(f, side, 0.0, 0.0, 1.0, part, deep=deep, step=6.4)
    for x, y in ((-92.0, 57.0), (-84.0, 59.0), (-70.0, 57.5), (-62.0, 55.0), (-46.0, 53.0), (26.0, 50.0)):
        for a in (-0.4, 0.0, 0.4):                               # turf
            f.plate(at(x + 6.0 * a, y + 3.0, 0.0), NEAR, at(math.sin(a), math.cos(a)), (1.8, 1.8, 6.0), "grass")
    for k in range(6):                                           # the sea
        z = -30.0 + 12.0 * k
        for i in range(24):
            x = -98.0 + 8.4 * (i + 0.5)
            y = B - 6.0 + 2.6 * math.sin(0.55 * i + 1.9 * k)
            f.plate(at(x, y, z), W.unit(at(-0.17 * math.cos(0.55 * i + 1.9 * k), 1.0)), RIGHT, (8.0, 3.0, 7.8), "sea")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TurnsPairsOrRings": (turns_pairs_or_rings, "The three ways leaves stand on a stem: one at a time by turns, in facing pairs, and in rings", "Every plant counts, and none gets past its own number. Each element is its own plant."),
    "SeaWins": (sea_wins, "What the sea does to a headland, left to right: a cave, an arch, a stack and a stump", "The land goes out to meet it and never comes back. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
