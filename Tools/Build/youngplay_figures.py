#!/usr/bin/env python3
"""Four games: fox cubs wrestling, an otter sliding on snow, a kid on its mother's back and dolphins with a rag of weed."""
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




def nobody_is_winning(seed=0):
    """Four games, two above two: two fox cubs, one on its back with its paws up and one pouncing on it; an otter sliding
    down a snowy bank on its belly with a second waiting at the top; a kid standing on its mother goat's back; and two
    dolphins leaping with a rag of weed between them."""
    f = Figure()
    # fox cubs
    ox, oy = -58.0, 48.0

    def foxhead(hx, hy, s, z=6.0):
        shape(f, ((-9, 5), (-11, 16), (-3, 10), (5, 13), (5, 4), (16, -4), (14, -8), (0, -8), (-9, -5)), hx, hy, 1.0, "fox's head", z, 2.8, flip=s, holes=((2, 0, 2.1),))
    shape(f, ((-22, -4), (-22, 6), (-8, 9), (12, 7), (20, 2), (18, -8), (-4, -9)), ox - 6, oy - 20, 1.0, "fox cub on its back", 6.0, 3.3)
    foxhead(ox + 22, oy - 18, 1.0)
    for x, d in ((-22, 2.0), (-12, 1.6), (6, 1.4), (14, 1.0)):
        bar(f, at(ox + x, oy - 11), at(ox + x, oy - 11) + at(math.cos(d), math.sin(d)) * 14, 4.0, 4.0, "paw in the air", 4.6)
    shape(f, ((0, -5), (-12, -8), (-26, -2), (-32, 2), (-20, 6), (-6, 5)), ox - 27, oy - 22, 1.0, "brush", 5.0, 3.0)
    shape(f, ((-20, 8), (-18, 18), (-6, 16), (10, 6), (18, -2), (12, -8), (-2, 0)), ox - 8, oy + 20, 1.0, "fox cub pouncing", 6.0, 3.3)
    foxhead(ox + 15, oy + 21, 1.0)
    for x, y, d in ((8, 14, -1.2), (2, 16, -1.7), (-24, 28, -2.2), (-20, 26, -1.8)):
        bar(f, at(ox + x, oy + y), at(ox + x, oy + y) + at(math.cos(d), math.sin(d)) * 15, 4.0, 4.0, "leg", 4.6)
    shape(f, ((2, -4), (-6, 8), (-10, 24), (-4, 30), (4, 20), (8, 4)), ox - 28, oy + 34, 1.0, "brush", 5.0, 3.0)
    bar(f, at(ox - 60, oy - 33), at(ox + 44, oy - 33), 4.0, 10.0, "ground", 7.0)
    # otter's slide
    ox, oy = 60.0, 50.0
    top = [(-58, 30), (-40, 29), (-20, 14), (4, -10), (26, -24), (56, -28)]
    for j in range(3):
        chain(f, [(ox + x + (2 if j else 0), oy + y - 8 * j, 0) for x, y in top], 6.4, 6.4, "snowy bank", 11.0, step=7.0)
    a = -0.78
    c, s = math.cos(a), math.sin(a)

    def t(x, y):
        return (ox - 4 + c * x - s * y, oy + 8 + s * x + c * y)
    shape(f, [(t(x, y)[0] - ox, t(x, y)[1] - oy) for x, y in ((-24, 0), (-18, 9), (0, 11), (16, 9), (18, 0))], ox, oy, 1.0, "otter sliding", 7.0, 3.2)
    shape(f, [(t(x, y)[0] - ox, t(x, y)[1] - oy) for x, y in ((17, 2), (17, 13), (24, 16), (32, 11), (32, 4))], ox, oy, 1.0, "otter's head", 7.0, 2.7)
    chain(f, (t(-24, 4) + (0,), t(-36, 6) + (0,), t(-46, 12) + (0,)), 5.0, 3.0, "tail", 4.4, step=4.8)
    shape(f, ((-8, 0), (-10, 12), (-4, 26), (4, 28), (8, 16), (8, 0)), ox - 46, oy + 35, 1.0, "otter waiting", 6.0, 3.2)
    shape(f, ((-7, -4), (-7, 5), (0, 8), (7, 4), (11, 0), (7, -5)), ox - 42, oy + 69, 1.0, "head", 6.0, 2.7, holes=((1, 2, 2.0),))
    for d in (0.5, 0.9):
        for r in (12, 20):
            f.plate(at(ox + 30 + r * math.cos(d), oy - 18 + r * math.sin(d)), NEAR, at(math.cos(d), math.sin(d)), (3.0, 3.6, 5.0), "flying snow")
    # goats
    ox, oy = -58.0, -74.0
    shape(f, ((-28, -9), (-31, 6), (-22, 13), (6, 12), (20, 16), (26, 8), (18, -8)), ox, oy, 1.0, "mother goat", 7.0, 3.6)

    def goathead(hx, hy, k):
        shape(f, ((-8, -4), (-8, 6), (0, 9), (8, 3), (15, -5), (12, -9), (2, -7)), hx, hy, k, "goat's head", 6.0, 2.8 * (0.6 + 0.4 * k), holes=((1 * k, 2 * k, 2.0),))
        bar(f, at(hx - 6 * k, hy + 3 * k, 5), at(hx - 16 * k, hy - 1 * k, 5), 3.4, 2.4, "ear", 4.4)
    goathead(ox + 30, oy + 22, 1.0)
    for z in (3.0, -3.0):
        chain(f, ((ox + 28, oy + 32, z), (ox + 21, oy + 44, z), (ox + 10, oy + 48, z)), 3.6, 2.8, "horn", 3.4, step=4.6)
    bar(f, at(ox + 37, oy + 11), at(ox + 36, oy + 2), 3.0, 3.0, "beard", 4.4)
    for x, d in ((-26, -2), (-17, 1), (10, 0), (18, 2)):
        chain(f, ((ox + x, oy - 11, 0), (ox + x + d, oy - 34, 0)), 4.4, 3.8, "leg", 4.4, step=5.0)
    bar(f, at(ox - 30, oy + 9), at(ox - 38, oy + 16), 4.0, 3.0, "tail", 4.6)
    shape(f, ((-15, -5), (-16, 4), (-8, 8), (6, 8), (13, 5), (12, -5)), ox - 10, oy + 37, 1.0, "kid", 5.0, 3.0)
    goathead(ox + 7, oy + 51, 0.75)
    for x in (-23, -18, -4, 1):
        bar(f, at(ox + x, oy + 31), at(ox + x, oy + 16), 3.0, 3.4, "kid's leg", 4.4)
    bar(f, at(ox - 52, oy - 38), at(ox + 48, oy - 38), 4.0, 10.0, "ground", 7.0)
    # dolphins
    ox, oy = 60.0, -72.0
    for s, dx, dy in ((1.0, -30, 4), (-1.0, 30, 12)):
        shape(f, ((-24, -26), (-22, -6), (-12, 12), (2, 21), (14, 20), (26, 12), (24, 8), (14, 8), (8, 0), (-4, -10), (-14, -26)), ox + dx, oy + dy, 0.95, "dolphin", 7.0, 3.2, flip=s, holes=((13, 14, 2.1),))
        bar(f, at(ox + dx - s * 12, oy + dy + 13), at(ox + dx - s * 22, oy + dy + 21), 6.0, 3.0, "back fin", 4.8)
        bar(f, at(ox + dx + s * 3, oy + dy - 3), at(ox + dx + s * 8, oy + dy - 15), 5.0, 3.0, "flipper", 4.8)
        for d in (-2.7, -0.45):
            o = at(ox + dx - s * 18, oy + dy - 28)
            bar(f, o, o + at(s * math.cos(d), math.sin(d)) * 13, 5.4, 3.0, "tail fluke", 4.8)
    chain(f, ((ox - 2, oy + 16, 0), (ox + 1, oy + 27, 0), (ox - 3, oy + 38, 0), (ox + 2, oy + 48, 0)), 4.0, 3.4, "rag of weed", 3.0, step=4.6)
    for r in range(2):
        for k in range(11):
            f.plate(at(ox - 56 + 10.4 * k + 5 * r, oy - 40 - 8 * r + 1.6 * (-1) ** k), NEAR, RIGHT, (3.2, 12.0, 8.8), "sea")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NobodyIsWinning": (nobody_is_winning, "Four games: fox cubs wrestling, an otter sliding on snow, a kid on its mother's back and dolphins with a rag of weed.", "It is practice for something, they say. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
