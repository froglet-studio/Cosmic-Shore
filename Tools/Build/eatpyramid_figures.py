#!/usr/bin/env python3
"""The food pyramid of a meadow: a floor of grass, four rabbits, and one fox in the point."""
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




def costs_nine_tenths(seed=0):
    """The pyramid of who feeds whom, as a school wall shows it: a tall triangle cut in three floors; on the wide floor at the
    bottom a crowded row of grass, on the middle one four rabbits, and in the point at the top one single fox."""
    f = Figure()
    A, B, C = (0, 118), (-104, -100), (104, -100)
    side = lambda y: 104.0 * (118.0 - y) / 218.0
    for a, b in ((A, B), (B, C), (C, A)):
        bar(f, at(*a, -6), at(*b, -6), 5.0, 8.0, "pyramid", 7.0)
    for y in (-52.0, 15.0):
        bar(f, at(-side(y) + 4, y, -6), at(side(y) - 4, y, -6), 5.0, 14.0, "floor", 7.0)
    # grass
    for i in range(11):
        x = -84 + 16.8 * i
        h = min(34.0, (side(-94) - abs(x)) * 2.0 + 14)
        for d in (-0.42, -0.14, 0.14, 0.42):
            k = 1.0 - 0.6 * abs(d)
            chain(f, ((x + 3 * d, -96, 3 * d), (x + 12 * d, -96 + h * 0.6 * k, 6 * d), (x + 30 * d, -96 + h * k, 8 * d)), 3.4, 1.6, "grass", 2.6, step=5.2)
    # rabbits, side on, facing right
    for x0 in (-48.0, -16.0, 16.0, 48.0):
        body = ((-16, 1), (-18, 10), (-13, 19), (-3, 21), (5, 17), (8, 25), (15, 27), (21, 22), (20, 16), (13, 13), (12, 1))
        shape(f, body, x0, -48.0, 0.8, "rabbit", 3.0, 2.9, holes=((14, 21, 1.9),))
        for z, d in ((3.0, 0.0), (-3.0, 5.0)):
            chain(f, ((x0 + 7 - d, -25, z), (x0 + 4 - d, -17, z), (x0 + 2 - d, -10, z)), 3.6, 2.6, "ear", 2.8, step=4.8)
        orb(f, x0 - 14, -41, 0, 3.2, "tail")
    # the fox
    shape(f, ((-19, 36), (-20, 46), (-12, 51), (6, 50), (14, 44), (11, 34), (-6, 37)), 0.0, -6.0, 1.0, "fox", 3.0, 3.0)
    shape(f, ((6, 51), (5, 60), (9, 65), (16, 62), (28, 55), (16, 50)), 0.0, -9.0, 1.0, "fox's head", 2.0, 2.8)
    for z in (-3.0, 3.0):
        f.plate(at(8 + z * 0.8, 59, z), NEAR, at(-0.2, 1), (4.8, 2.8, 6.0), "ear")
    for x, z in ((-16, 3), (-10, -3), (6, 3), (11, -3)):
        bar(f, at(x, 30, z), at(x, 19, z), 3.2, 3.4, "leg", 5.0)
    chain(f, ((-21, 40, 0), (-31, 36, 0), (-36, 25, 0)), 7.4, 8.4, "brush", 5.0, step=4.6)
    lit(f, clear=12.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NineTenthsLostOnTheStairs": (costs_nine_tenths, "The food pyramid of a meadow: a floor of grass, four rabbits, and one fox in the point.", "All that grass, for one fox. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
