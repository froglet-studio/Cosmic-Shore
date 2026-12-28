#!/usr/bin/env python3
"""Four faces and four moustaches: a walrus, a catfish, an emperor tamarin and an otter."""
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




def distinguished(seed=0):
    """Four faces from in front, two over two, each with a moustache: a walrus with a thick brush over two long tusks, a
    catfish with a wide flat mouth and long feelers, an emperor tamarin with a white moustache that curls down past its
    chest, and an otter with a round face and stiff spread whiskers."""
    f = Figure()

    def eye(x, y):
        f.plate(at(x, y, 2), NEAR, UP, (2.6, 2.6, 2.6), "eye")
    # walrus
    cx, cy = -46.0, 62.0
    shape(f, ((-12, 34), (12, 34), (24, 22), (30, 2), (26, -12), (-26, -12), (-30, 2), (-24, 22)), cx, cy, 1.0, "walrus", 5.0, 3.5, holes=((14, 20, 4.0), (-14, 20, 4.0)))
    for s in (-1.0, 1.0):
        eye(cx + 14 * s, cy + 20)
        orb(f, cx + 10 * s, cy + 2, 12, 10.5, "whisker pad")
        for i in range(6):
            bar(f, at(cx + (3 + 4.4 * i) * s, cy - 7 + 0.5 * i, 18), at(cx + (3 + 6.0 * i) * s, cy - 22 + 1.6 * i, 20), 2.0, 2.2, "bristle", 5.0)
        chain(f, ((cx + 9 * s, cy - 10, 11), (cx + 11 * s, cy - 30, 11), (cx + 8 * s, cy - 50, 11)), 7.0, 3.6, "tusk", 6.0, step=5.0)
    f.plate(at(cx, cy + 10, 16), NEAR, UP, (8.0, 4.0, 5.0), "nose")
    # catfish
    cx, cy = 46.0, 66.0
    shape(f, ((-16, 26), (16, 26), (32, 12), (36, -4), (26, -10), (-26, -10), (-36, -4), (-32, 12)), cx, cy, 1.0, "catfish", 4.0, 3.4, holes=((27, 7, 3.6), (-27, 7, 3.6)))
    chain(f, ((cx - 27, cy - 16, 6), (cx, cy - 13, 8), (cx + 27, cy - 16, 6)), 4.0, 4.0, "lip", 5.0, step=5.0)
    chain(f, ((cx - 25, cy - 22, 4), (cx, cy - 21, 6), (cx + 25, cy - 22, 4)), 4.0, 4.0, "lip", 5.0, step=5.0)
    chain(f, ((cx, cy + 26, -4), (cx, cy + 44, -10)), 5.0, 3.0, "back fin", 5.0, step=5.0)
    for s in (-1.0, 1.0):
        eye(cx + 27 * s, cy + 7)
        chain(f, ((cx + 29 * s, cy - 14, 6), (cx + 42 * s, cy - 18, 9), (cx + 44 * s, cy - 34, 10), (cx + 36 * s, cy - 46, 10)), 3.6, 1.8, "feeler", 3.0, step=4.8)
        chain(f, ((cx + 16 * s, cy - 26, 7), (cx + 19 * s, cy - 36, 9), (cx + 14 * s, cy - 46, 10)), 3.0, 1.8, "feeler", 3.0, step=4.8)
        chain(f, ((cx + 6 * s, cy - 26, 7), (cx + 6 * s, cy - 40, 9)), 3.0, 1.8, "feeler", 3.0, step=4.8)
        f.plate(at(cx + 6 * s, cy + 6, 10), NEAR, UP, (3.4, 3.4, 3.4), "nostril")
    # emperor tamarin
    cx, cy = -46.0, -44.0
    shape(f, ((-9, 22), (9, 22), (17, 12), (15, -4), (7, -12), (-7, -12), (-15, -4), (-17, 12)), cx, cy, 1.0, "tamarin", 3.0, 3.1, holes=((7, 8, 3.8), (-7, 8, 3.8)))
    for s in (-1.0, 1.0):
        eye(cx + 7 * s, cy + 8)
        shape(f, ((0, 0), (8, 5), (11, -3), (4, -9)), cx + 17 * s, cy + 11, 1.0, "ear", 0.0, 3.0, flip=s)
        for k in range(4):
            r = 1.0 - 0.17 * k
            chain(f, ((cx + 3 * s, cy - 5 - 1.6 * k, 12), (cx + 20 * r * s, cy - 6 - 2 * k, 15), (cx + 32 * r * s, cy - 20 - k, 16), (cx + 34 * r * s, cy - 38 + 2 * k, 16), (cx + 27 * r * s, cy - 48 + 5 * k, 16)), 3.8, 2.0, "moustache", 2.6, step=5.0)
    f.plate(at(cx, cy + 1, 9), NEAR, UP, (5.4, 4.0, 5.0), "nose")
    # otter
    cx, cy = 46.0, -62.0
    shape(f, ((-16, 26), (16, 26), (29, 12), (31, -6), (20, -22), (-20, -22), (-31, -6), (-29, 12)), cx, cy, 1.0, "otter", 5.0, 3.5, holes=((13, 11, 4.0), (-13, 11, 4.0)))
    for s in (-1.0, 1.0):
        eye(cx + 13 * s, cy + 11)
        orb(f, cx + 27 * s, cy + 22, 0, 5.6, "ear")
        orb(f, cx + 8 * s, cy - 7, 10, 8.4, "whisker pad")
        for k in range(5):
            a = math.radians(14 - 15 * k)
            bar(f, at(cx + 17 * s, cy - 5 - 2 * k, 15), at(cx + (17 + 30 * math.cos(a)) * s, cy - 5 - 2 * k + 30 * math.sin(a), 17), 1.7, 1.8, "whisker", 5.6)
    shape(f, ((-7, 4), (7, 4), (4, -4), (-4, -4)), cx, cy + 2, 1.0, "nose", 12.0, 3.0)
    f.plate(at(cx, cy + 2, 17), NEAR, UP, (11.0, 4.0, 6.0), "nose")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "Distinguished": (distinguished, "Four faces and four moustaches: a walrus, a catfish, an emperor tamarin and an otter.", "Three feel for their dinner with it. One just likes how it looks. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
