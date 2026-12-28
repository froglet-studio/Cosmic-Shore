#!/usr/bin/env python3
"""Four from the ice age: a woolly mammoth, a woolly rhinoceros, a giant deer and a sabre-toothed cat."""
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


def rim(f, pts, part, w=4.4, thick=6.0, z=0.0, step=5.6, closed=True):
    """Only the edge of a shape, so that what is inside shows."""
    P = list(pts) + ([pts[0]] if closed else [])
    chain(f, [(x, y, z) for x, y in P], w, w, part, thick, step=step)



def dressed_for_the_cold(seed=0):
    """Four animals of the ice age, side on, all facing right, two over two on strips of snow: a woolly mammoth with great
    curled tusks; a woolly rhinoceros with a long flat front horn; a giant deer with antlers as wide as it is long; and a
    sabre-toothed cat with its two long teeth."""
    f = Figure()

    def snow(ox, y):
        chain(f, ((ox - 46, y - 1, 0), (ox, y + 1, 0), (ox + 46, y - 1, 0)), 5.0, 5.0, "snow", 11.0, step=7.0)

    def legs(ox, oy, xs, top, w, part="leg"):
        for k, x in enumerate(xs):
            z = 7 if k % 2 else -7
            chain(f, ((ox + x, oy + top, z), (ox + x - 1, oy + 0.5 * top, z), (ox + x + 1, oy + 4, z)), w, 0.86 * w, part, 0.8 * w, step=5.2)

    def shag(ox, pts, L=11):
        for x, y in pts:
            chain(f, ((ox + x, y, 8), (ox + x - 2, y - L, 9)), 3.4, 2.0, "long hair", 2.4, step=5.0)
    # mammoth
    ox, oy = -58.0, 20.0
    snow(ox, oy)
    legs(ox, oy, (-28, -20, 4, 12), 24, 9.0)
    shape(f, ((-36, 26), (-38, 42), (-28, 58), (-6, 70), (4, 66), (9, 70), (15, 84), (25, 84), (32, 72), (32, 56), (26, 46), (16, 40), (12, 26), (-10, 22)), ox, oy, 1.0, "domed head and sloping back", 1.0, 4.0, holes=((23, 65, 5.0),))
    f.plate(at(ox + 23, oy + 65, 3), NEAR, UP, (3.8, 4.0, 3.8), "eye")
    chain(f, ((ox + 32, oy + 54, 0), (ox + 35, oy + 36, 0), (ox + 32, oy + 18, 0), (ox + 37, oy + 8, 0)), 9.0, 5.0, "trunk", 7.0, step=5.0)
    chain(f, ((ox + 31, oy + 50, 9), (ox + 42, oy + 36, 12), (ox + 52, oy + 33, 13), (ox + 58, oy + 42, 12), (ox + 55, oy + 54, 10)), 5.6, 3.0, "curled tusk", 4.6, step=5.0)
    shag(ox, [(x, oy + 30) for x in (-34, -25, -16, -7, 2, 11)])
    chain(f, ((ox - 38, oy + 44, 0), (ox - 45, oy + 30, 0)), 3.4, 2.4, "short tail", 3.0, step=5.0)
    # rhino
    ox, oy = 62.0, 26.0
    snow(ox, oy)
    legs(ox, oy, (-30, -22, 0, 8), 19, 8.4)
    shape(f, ((-38, 20), (-40, 36), (-28, 47), (-10, 48), (2, 55), (13, 46), (25, 34), (38, 26), (39, 17), (28, 14), (14, 22), (4, 18), (-18, 16)), ox, oy, 1.0, "low heavy head and humped back", 1.0, 3.9, holes=((21, 29, 5.0),))
    f.plate(at(ox + 21, oy + 29, 3), NEAR, UP, (3.8, 4.0, 3.8), "eye")
    chain(f, ((ox + 34, oy + 24, 0), (ox + 42, oy + 42, 0), (ox + 44, oy + 60, 0)), 10.0, 3.0, "long front horn", 5.0, step=5.0)
    chain(f, ((ox + 26, oy + 36, 0), (ox + 29, oy + 47, 0)), 6.0, 3.0, "second horn", 4.0, step=5.0)
    shape(f, ((-3, 0), (-4, 9), (0, 14), (4, 8), (3, 0)), ox + 12, oy + 46, 1.0, "ear", 2.0, 2.6)
    shag(ox, [(x, oy + 21) for x in (-36, -27, -17, -8, 1)], 9)
    # giant deer
    ox, oy = -58.0, -116.0
    snow(ox, oy)
    legs(ox, oy, (-26, -20, 4, 10), 32, 4.8)
    shape(f, ((-32, 34), (-33, 48), (-20, 54), (0, 58), (12, 60), (20, 72), (24, 80), (34, 78), (45, 70), (43, 65), (31, 66), (25, 52), (15, 36), (0, 32), (-18, 31)), ox, oy, 1.0, "tall deer", 1.0, 3.6, holes=((29, 73, 4.2),))
    for s, z in ((1.0, 8), (-1.0, -8)):
        x0, y0 = ox + 24, oy + 82
        P = ((0, 0), (s * 11, 5), (s * 20, 4), (s * 32, 12), (s * 37, 24), (s * 22, 18), (s * 10, 14), (s * 3, 8))
        shape(f, list(P), x0, y0, 1.0, "broad antler", 1.6, 3.1)
        for a, b, c, d in ((18, 17, 13, 29), (27, 21, 25, 34), (35, 25, 38, 38)):
            chain(f, ((x0 + s * a, y0 + b, z), (x0 + s * c, y0 + d, z)), 3.2, 2.2, "point of the antler", 3.0, step=5.0)
    # sabre cat
    ox, oy = 52.0, -104.0
    snow(ox, oy)
    legs(ox, oy, (-26, -18, 2, 11), 24, 8.0)
    shape(f, ((-34, 25), (-35, 38), (-24, 45), (-6, 46), (4, 54), (16, 52), (20, 40), (14, 26), (0, 21), (-18, 21)), ox, oy, 1.0, "strong shoulders", 7.0, 3.6)
    shape(f, ((-14, -6), (-13, 9), (-3, 17), (8, 15), (17, 9), (27, 7), (28, -1), (15, -3), (9, -8), (14, -15), (23, -17), (21, -23), (8, -22), (-6, -17)), ox + 17, oy + 62, 1.0, "cat's head with its jaws wide open", 1.0, 3.3, holes=((7, 7, 5.6),))
    f.plate(at(ox + 24, oy + 69, 3), NEAR, UP, (4.2, 4.0, 4.2), "eye")
    for z, x in ((6, 40), (-3, 34)):
        chain(f, ((ox + x, oy + 61, z), (ox + x + 1, oy + 48, z), (ox + x - 3, oy + 33, z)), 4.4, 2.0, "long tooth", 3.6, step=4.8)
    shape(f, ((-6, 0), (-6, 8), (-1, 13), (4, 7), (5, 0)), ox + 9, oy + 76, 1.0, "ear", 2.0, 2.6)
    chain(f, ((ox - 33, oy + 36, 0), (ox - 42, oy + 32, 0)), 4.4, 3.4, "bob of a tail", 3.6, step=4.8)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "DressedForTheCold": (dressed_for_the_cold, "Four from the ice age: a woolly mammoth, a woolly rhinoceros, a giant deer and a sabre-toothed cat.", "It got warmer. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
