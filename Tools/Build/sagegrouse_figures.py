#!/usr/bin/env python3
"""A sage grouse blown up like a pillow with his spiked tail spread, and a hen walking past."""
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


def all_front(seed=0):
    """A sage grouse showing off, from in front: a wheel of narrow feathers, every one ending in a point, spread behind
    it; in front a great puffed white collar of a breast with two round bare air sacs in it like a pair of eyes; a
    tiny head sunk into the top; thick feathered legs; a hen half the size walking past."""
    f = Figure()
    cx, cy = -6.0, 26.0
    for i in range(17):                                                   # the wheel of pointed feathers
        a = math.pi * (-0.06 + 1.12 * i / 16)
        d = at(math.cos(a), math.sin(a))
        for r, w, l in ((44.0, 6.4, 11.0), (56.0, 7.0, 11.0), (66.0, 4.6, 9.0), (74.0, 2.4, 8.0)):
            f.plate(at(cx, cy, -10.0) + d * r, NEAR, d, (w, 2.4, l), "tail")
    breast = ((-9, 44), (-20, 36), (-32, 24), (-38, 8), (-37, -10), (-28, -26), (-14, -35), (0, -37), (14, -35), (28, -26), (37, -10), (38, 8), (32, 24), (20, 36), (9, 44))
    shape(f, breast, cx, cy, 1.0, "breast", 12.0, 3.8, holes=((-14, 2, 10.0), (14, 2, 10.0)))
    for g in (-1.0, 1.0):
        for i in range(12):
            a = TAU * (i + 0.5) / 12
            f.plate(at(cx + 14.0 * g + 8.4 * math.cos(a), cy + 2.0 + 8.4 * math.sin(a), 11.0), W.unit(at(math.cos(a), math.sin(a), 1.2)), at(-math.sin(a), math.cos(a)), (4.0, 4.0, 4.0), "air sac")
    head = ((-7, 40), (-9, 50), (-6, 58), (0, 61), (6, 58), (9, 50), (7, 40))
    shape(f, head, cx, cy, 1.0, "head", 6.0, 3.0, holes=())
    for g in (-1.0, 1.0):
        f.plate(at(cx + 5.6 * g, cy + 53.0, 8.0), NEAR, UP, (3.0, 3.6, 3.0), "eye")
        for h in (0.0, 0.35, 0.7):                                        # the thin plumes behind the head
            bar(f, at(cx + 7.0 * g, cy + 57.0, -3.0), at(cx + (15.0 + 12.0 * h) * g, cy + 78.0 - 14.0 * h, -3.0), 1.8, 1.8, "plume", 7.0)
        chain(f, ((cx + 12 * g, cy - 36, 0), (cx + 13 * g, cy - 56, 0)), 8.0, 5.0, "leg", 7.0, step=4.2)
        for k in (-0.6, 0.0, 0.6):
            f.plate(at(cx + (13.0 + 6.0 * k) * g, cy - 60.0, 7.0), UP, W.unit(at(k * g, 0.0, 1.0)), (3.4, 3.0, 13.0), "foot")
    f.plate(at(cx, cy + 50.0, 10.0), NEAR, UP, (4.4, 6.0, 6.0), "bill")
    hen = ((-26, 10), (-18, 13), (-14, 19), (-6, 20), (-1, 14), (0, 4), (10, 0), (26, 0), (44, -6), (28, -13), (12, -18), (-2, -15), (-10, -5), (-14, 7), (-19, 9))
    shape(f, hen, 62.0, -12.0, 0.9, "hen", 8.0, 3.4, holes=((-10, 14, 3.4),))
    for x in (61.0, 70.0):
        chain(f, ((x, -28, 0), (x + 1, -37, 0)), 3.4, 3.4, "leg", 3.4, step=4.4)
    for m in range(22):
        f.plate(at(-80.0 + 8.0 * m, -40.0 + 1.4 * math.sin(1.7 * m)), UP, RIGHT, (54.0, 5.0, 7.4), "ground")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AllFrontNoShout": (all_front, "A sage grouse blown up like a pillow with his spiked tail spread, and a hen walking past.", "He has been at it since four. She is looking at the grass. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
