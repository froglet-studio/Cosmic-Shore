#!/usr/bin/env python3
"""A gull chick pecking the spot on its parent's bill to be fed."""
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
        return s and near > 3.5, near
    for (x0, y0), (x1, y1) in zip(side, side[1:] + side[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(L / 8.0))
        for i in range(n):
            q = (i + 0.5) / n
            f.plate(at(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q), NEAR, W.unit(RIGHT * (x1 - x0) + UP * (y1 - y0)), (3.2, 6.0, L / n * 0.93), part)
    xs, ys = [p[0] for p in side], [p[1] for p in side]
    for i in range(int((min(xs) - ox) / step) - 1, int((max(xs) - ox) / step) + 2):
        for j in range(int((min(ys) - oy) / step) - 1, int((max(ys) - oy) / step) + 2):
            x, y = ox + step * i, oy + step * (j + 0.5)
            ok, near = within(x, y)
            if not ok or any(math.hypot(x - ox - flip * k * a, y - oy - k * b) < r for a, b, r in holes):
                continue
            for g in (-1.0, 1.0):
                f.plate(at(x, y, g * (2.6 + deep * min(1.0, near / 14.0))), NEAR * g, UP, (step * 0.94, 2.6, step * 0.94), part)


def bar(f, a, b, w, thick, part, step=6.0):
    """A straight line of tiles, flat to you."""
    L = float(np.linalg.norm(b - a))
    n = max(1, round(L / step))
    d = (b - a) / n
    for i in range(n):
        f.plate(a + d * (i + 0.5), NEAR, W.unit(d), (w, thick, L / n * 0.93), part)


def orb(f, x, y, z, r, part, thick=2.6):
    shell(f, at(x, y, z), UP, RIGHT, NEAR, r, r, r * 0.9, max(3, round(math.pi * r / 6.2)), max(6, round(TAU * r / 6.6)), part, thick=thick)


def chain(f, pts, w0, w1, part, thick=4.0, step=5.6, z=0.0):
    """A limb along a line of points, thinning from w0 to w1."""
    P = [at(p[0], p[1], p[2] if len(p) > 2 else z) for p in pts]
    L = [float(np.linalg.norm(b - a)) for a, b in zip(P, P[1:])]
    T, n = sum(L), max(1, round(sum(L) / step))
    for i in range(n):
        s, k = T * (i + 0.5) / n, 0
        while k < len(L) - 1 and s > L[k]:
            s -= L[k]
            k += 1
        d = W.unit(P[k + 1] - P[k])
        q = (i + 0.5) / n
        f.plate(P[k] + d * s, W.unit(NEAR - d * float(NEAR @ d)), d, (w0 + (w1 - w0) * q, thick, T / n * 0.92), part)


def arrow(f, a, b, w=5.0, part="arrow"):
    """A plain solid arrow from a to b."""
    a, b = at(*a), at(*b)
    d = W.unit(b - a)
    e = W.unit(np.cross(d, NEAR))
    bar(f, a, b - d * 5.0, w, 3.6, part, 6.0)
    for s in (-1.0, 1.0):
        f.plate(b - d * 5.0 + e * 4.6 * s, NEAR, W.unit(d - e * 0.9 * s), (w * 0.86, 3.6, 14.0), part)


def puffs(f, cx, cy, cz, r, part, size=7.4):
    k = int(6 + 0.103 * r * r)
    for i in range(k):
        z = 1.0 - (2.0 * i + 1.0) / k
        q = 2.39996 * i
        o = at(math.sqrt(1 - z * z) * math.cos(q), z, math.sqrt(1 - z * z) * math.sin(q))
        f.plate(at(cx, cy, cz) + o * r, o, W.unit(np.cross(o, NEAR + UP * 0.3)), (size, 3.4, size), part)


def knocks_for_supper(seed=0):
    """A gull chick asking to be fed: the parent side on, bent down, long strong bill with one round spot near the tip
    of the lower half; below it a fluffy chick with a short neck stretched up, its little bill just touching the spot;
    a second chick sits behind, and one egg is left in the nest of grass."""
    f = Figure()
    gull = ((-24, 38), (-17, 50), (-4, 56), (9, 53), (18, 44), (30, 40), (52, 32), (76, 24), (104, 20), (104, 14), (82, 11), (66, -2), (46, -12), (24, -14), (6, -6), (-2, 8), (-6, 22), (-14, 30))
    shape(f, gull, 6.0, 26.0, 0.96, "gull", 9.0, 4.0, holes=((-7, 45, 5.0),))
    f.plate(at(-0.8, 69.2, 5.0), NEAR, UP, (3.4, 3.4, 3.4), "eye")
    top = ((-24, 38), (-19, 47), (-36, 41), (-54, 27), (-64, 12), (-63, 5), (-56, 11), (-44, 22), (-30, 31))
    low = ((-24, 34), (-38, 24), (-52, 11), (-59, 2), (-55, -3), (-42, 5), (-29, 16), (-17, 28))
    shape(f, top, 6.0, 26.0, 0.96, "bill", 3.0, 3.4)
    shape(f, low, 6.0, 26.0, 0.96, "bill", 3.0, 3.2, holes=((-46, 9, 5.0),))
    f.plate(at(6.0 - 44.2, 26.0 + 8.6, 6.0), NEAR, UP, (4.6, 5.0, 4.6), "spot")
    for j in range(3):
        chain(f, ((34 + 4 * j, 58 - 7 * j, 13), (62 + 4 * j, 50 - 7 * j, 14), (112 - 8 * j, 48 - 9 * j, 7)), 5.4, 3.6, "wing", 3.4, step=6.4)
    for x in (30.0, 46.0):
        chain(f, ((x, 14, 6), (x + 3, -12, 7), (x, -40, 7)), 5.4, 5.0, "leg", 5.0, step=5.0)
        for g in (-0.5, 0.0, 0.5):
            f.plate(at(x - 7.0, -43.0, 7.0 + 8.0 * g), UP, W.unit(at(-1.0, 0.0, g)), (6.0, 3.0, 15.0), "web foot")
    chick = ((-16, 48), (-13, 40), (-20, 31), (-30, 22), (-42, 8), (-46, -8), (-38, -20), (-20, -25), (0, -22), (12, -10), (13, 4), (6, 18), (4, 30), (6, 38), (1, 46), (-6, 46), (-9, 54))
    shape(f, chick, -44.0, -20.0, 0.92, "chick", 8.0, 3.8, holes=((-4, 38, 3.8),))
    small = ((22, 16), (13, 22), (3, 22), (-5, 16), (-14, 12), (-24, 2), (-26, -10), (-18, -18), (0, -20), (12, -14), (14, -2), (11, 8))
    shape(f, small, -82.0, -26.0, 0.8, "chick", 7.0, 3.6, holes=((5, 13, 3.4),))
    for m in range(26):
        x = -100.0 + 7.6 * m
        f.plate(at(x, -48.0 + 1.4 * math.sin(1.7 * m)), UP, RIGHT, (52.0, 5.0, 7.0), "ground")
        if x < -4.0:
            f.plate(at(x, -41.0, 15.0), NEAR, W.unit(at(0.9 * (-1) ** m, 1.0)), (2.6, 2.8, 15.0), "nest")
            f.plate(at(x, -41.0, -15.0), NEAR, W.unit(at(-0.9 * (-1) ** m, 1.0)), (2.6, 2.8, 15.0), "nest")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "KnocksForSupper": (knocks_for_supper, "A gull chick pecking the spot on its parent's bill to be fed.", "Press here. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
