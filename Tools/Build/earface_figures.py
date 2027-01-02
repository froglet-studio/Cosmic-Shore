#!/usr/bin/env python3
"""Four faces known by their ears: elephant, hare, long-eared bat and fennec fox."""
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




def all_the_better(seed=0):
    """Four faces from in front, two over two, each known by its ears: an elephant with two great fans and a trunk, a hare with
    two tall spoons, a long-eared bat whose ribbed ears are bigger than its head, and a fennec fox, a small pointed face
    under two enormous triangles."""
    f = Figure()

    def two(pts, cx, cy, k, part, deep, step, **kw):
        for s in (-1.0, 1.0):
            shape(f, pts, cx, cy, k, part, deep, step, flip=s, **kw)

    def eyes(cx, cy, z, dx):
        for s in (-1.0, 1.0):
            f.plate(at(cx + s * dx, cy, z), NEAR, UP, (2.6, 2.6, 2.6), "eye")
    # elephant
    cx, cy = -46.0, 52.0
    shape(f, ((-13, 24), (0, 27), (13, 24), (17, 8), (11, -10), (-11, -10), (-17, 8)), cx, cy, 1.0, "head", 2.0, 3.2, holes=((10, 5, 4.2), (-10, 5, 4.2)))
    two(((19, 22), (32, 30), (44, 22), (46, 2), (38, -18), (28, -26), (20, -8)), cx, cy, 0.95, "ear", 1.0, 3.6)
    chain(f, ((cx, cy - 12, 8), (cx, cy - 34, 9), (cx + 3, cy - 46, 11), (cx + 11, cy - 50, 13)), 13.0, 6.0, "trunk", 8.0, step=4.8)
    for s in (-1.0, 1.0):
        chain(f, ((cx + 10 * s, cy - 13, 6), (cx + 14 * s, cy - 25, 11), (cx + 13 * s, cy - 32, 16)), 5.0, 2.6, "tusk", 4.6, step=4.8)
    eyes(cx, cy + 5, 2, 10)
    # hare
    cx, cy = 46.0, 28.0
    shape(f, ((-10, 18), (10, 18), (19, 6), (17, -8), (8, -20), (-8, -20), (-17, -8), (-19, 6)), cx, cy, 1.0, "head", 2.0, 3.2, holes=((11, 4, 4.0), (-11, 4, 4.0)))
    two(((3, 21), (3, 44), (8, 66), (14, 72), (18, 62), (18, 40), (12, 21)), cx, cy, 1.0, "ear", 0.5, 3.5, holes=[(10.5, y, 2.4) for y in range(33, 63, 3)])
    eyes(cx, cy + 4, 2, 11)
    for s in (-1.0, 1.0):
        for k in (-1.0, 0.0, 1.0):
            bar(f, at(cx + 7 * s, cy - 10 + 1.5 * k, 9), at(cx + 27 * s, cy - 10 + 6 * k, 7), 1.4, 1.6, "whisker", 5.6)
        f.plate(at(cx + 2.2 * s, cy - 23, 5), NEAR, UP, (3.4, 3.6, 7.0), "front tooth")
    # long-eared bat
    cx, cy = -46.0, -74.0
    shape(f, ((-12, 14), (12, 14), (19, 1), (12, -16), (-12, -16), (-19, 1)), cx, cy, 1.0, "head", 2.0, 3.0, holes=((10, 2, 5.0), (-10, 2, 5.0)))
    two(((3, 14), (7, 36), (18, 54), (30, 56), (34, 38), (28, 18), (14, 6)), cx, cy, 1.0, "ear", 0.5, 3.4, holes=[(x, y, 1.9) for y in (22, 29, 36, 43) for x in (14, 18, 22, 26)])
    for s in (-1.0, 1.0):
        chain(f, ((cx + 9 * s, cy + 13, 8), (cx + 13 * s, cy + 32, 9)), 5.0, 2.6, "inner ear", 3.4, step=4.8)
        bar(f, at(cx + 4 * s, cy - 15, 5), at(cx + 4 * s, cy - 22, 5), 2.4, 2.8, "fang", 4.0)
    f.plate(at(cx, cy - 7, 9), NEAR, UP, (6.6, 4.0, 6.0), "nose")
    eyes(cx, cy + 2, 2, 10)
    # fennec
    cx, cy = 46.0, -80.0
    shape(f, ((-15, 15), (15, 15), (24, 2), (12, -11), (4, -25), (-4, -25), (-12, -11), (-24, 2)), cx, cy, 1.0, "head", 2.0, 3.0, holes=((11, 5, 5.2), (-11, 5, 5.2)))
    two(((5, 17), (16, 46), (28, 62), (34, 58), (34, 34), (21, 8)), cx, cy, 1.0, "ear", 0.5, 3.5, holes=[(x, y, 2.4) for x, y in ((18, 26), (21, 31), (23, 36), (25, 41), (27, 46), (23, 26), (27, 31), (29, 36))])
    eyes(cx, cy + 5, 2, 11)
    f.plate(at(cx, cy - 21, 9), NEAR, UP, (6.0, 5.0, 5.0), "nose")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AllTheBetter": (all_the_better, "Four faces known by their ears: elephant, hare, long-eared bat and fennec fox.", "Say something quietly. You have been heard four times. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
