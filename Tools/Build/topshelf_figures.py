#!/usr/bin/env python3
"""Four ways to reach high leaves: a giraffe's neck, an elephant's trunk, a gerenuk on its hind legs and a goat up the tree."""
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




def top_shelf(seed=0):
    """Four ways to reach the high leaves, two above two, each at its own tree: a giraffe with its long neck; an elephant
    with its trunk straight up; a gerenuk stood on its hind legs; and a goat that has climbed the tree."""
    f = Figure()

    def tree(ox, oy, x, h, leaves, ground=(-54, 54)):
        chain(f, ((ox + x + 3, oy, 0), (ox + x, oy + 0.5 * h, 0), (ox + x + 2, oy + h, 0)), 6.0, 4.4, "trunk", 6.0, step=6.0)
        for dx, dy, r in leaves:
            orb(f, ox + x + dx, oy + h + dy, 0.0, r, "leaves", 6.0)
        bar(f, at(ox + ground[0], oy - 3), at(ox + ground[1], oy - 3), 3.6, 10.0, "ground", 7.0)
    # giraffe
    ox, oy = -60.0, 16.0
    tree(ox, oy, 38, 66, ((-9, 5, 8.5), (3, 9, 10.0), (14, 4, 8.0)))
    shape(f, ((-32, 26), (-32, 38), (-22, 42), (-6, 46), (2, 42), (0, 30), (-8, 25)), ox, oy, 1.0, "giraffe", 8.0, 3.2)
    chain(f, ((ox - 4, oy + 42, 0), (ox + 3, oy + 58, 0), (ox + 8, oy + 78, 0)), 9.0, 5.6, "long neck", 6.4, step=4.8)
    shape(f, ((-6, -4), (-6, 5), (2, 7), (15, 1), (14, -4), (3, -5)), ox + 9, oy + 83, 1.0, "head", 7.0, 2.6, holes=((2, 2, 1.9),))
    for x in (4, 9):
        bar(f, at(ox + x, oy + 91), at(ox + x - 1, oy + 98), 2.2, 2.4, "knobbed horn", 4.4)
    for x in (-30, -24, -8, -2):
        bar(f, at(ox + x, oy + 27), at(ox + x, oy + 1), 3.6, 4.0, "long leg", 5.0)
    chain(f, ((ox - 33, oy + 38, 0), (ox - 38, oy + 26, 0), (ox - 38, oy + 16, 0)), 1.9, 2.6, "tail", 2.4, step=4.8)
    # elephant
    ox, oy = 58.0, 16.0
    tree(ox, oy, 44, 70, ((-14, 4, 8.5), (-2, 9, 10.0), (9, 3, 8.0)))
    shape(f, ((-44, 14), (-46, 32), (-36, 43), (-18, 45), (-4, 38), (0, 18), (-10, 13), (-32, 13)), ox, oy, 1.0, "elephant", 12.0, 3.9)
    shape(f, ((-10, -8), (-12, 6), (-4, 14), (8, 12), (14, 2), (8, -9)), ox + 5, oy + 38, 1.0, "head", 11.0, 3.0, holes=((7, 3, 2.2),))
    shape(f, ((-10, -10), (-13, 4), (-6, 12), (4, 8), (4, -8), (-2, -14)), ox - 4, oy + 34, 1.0, "ear", 20.0, 3.2)
    chain(f, ((ox + 17, oy + 38, 0), (ox + 25, oy + 46, 0), (ox + 25, oy + 60, 0), (ox + 29, oy + 74, 0)), 7.0, 4.0, "trunk held up", 6.0, step=4.8)
    chain(f, ((ox + 14, oy + 30, 5), (ox + 26, oy + 29, 6), (ox + 33, oy + 36, 6)), 3.0, 2.2, "tusk", 3.0, step=4.8)
    for x in (-40, -30, -14, -5):
        bar(f, at(ox + x, oy + 15), at(ox + x, oy + 1), 7.0, 7.0, "leg", 5.0)
    chain(f, ((ox - 46, oy + 34, 0), (ox - 52, oy + 16, 0)), 1.9, 2.4, "tail", 2.4, step=4.8)
    # gerenuk
    ox, oy = -60.0, -108.0
    tree(ox, oy, 34, 60, ((-12, 5, 8.5), (0, 10, 10.0), (11, 4, 8.0)))
    shape(f, ((-22, 22), (-24, 32), (-16, 42), (-6, 54), (2, 54), (2, 44), (-8, 30), (-14, 21)), ox, oy, 1.0, "gerenuk", 7.0, 3.0)
    chain(f, ((ox - 1, oy + 53, 0), (ox + 1, oy + 66, 0), (ox + 5, oy + 76, 0)), 4.6, 4.0, "thin neck", 4.6, step=4.6)
    shape(f, ((-5, -4), (-5, 4), (1, 6), (12, 0), (11, -4)), ox + 7, oy + 79, 1.0, "head", 6.0, 2.5, holes=((2, 1, 1.8),))
    bar(f, at(ox + 2, oy + 84), at(ox - 7, oy + 91), 3.6, 2.6, "ear", 4.8)
    chain(f, ((ox + 6, oy + 86, 0), (ox + 2, oy + 96, 0), (ox + 6, oy + 104, 0)), 2.2, 2.0, "horn", 2.6, step=4.6)
    for x, k, t in ((-20, -15, -20), (-15, -7, -11)):
        chain(f, ((ox + x, oy + 24, 0), (ox + k - 8, oy + 14, 0), (ox + t, oy + 1, 0)), 3.6, 2.8, "hind leg", 3.6, step=4.8)
    for dy in (0, -7):
        chain(f, ((ox + 1, oy + 48 + dy, 4), (ox + 14, oy + 50 + dy, 5), (ox + 26, oy + 47 + dy, 5)), 3.0, 2.4, "front leg on the tree", 3.2, step=4.8)
    # goat in the tree
    ox, oy = 58.0, -108.0
    tree(ox, oy, -30, 46, ((-11, 8, 8.0), (1, 14, 9.0), (-8, 21, 8.0)))
    chain(f, ((ox - 28, oy + 30, 0), (ox - 6, oy + 41, 0), (ox + 24, oy + 44, 0), (ox + 48, oy + 50, 0)), 6.4, 4.0, "bough", 6.0, step=6.0)
    for dx, dy, r in ((50, 54, 8.0), (46, 64, 7.5), (57, 63, 7.0)):
        orb(f, ox + dx, oy + dy, 0.0, r, "leaves", 6.0)
    shape(f, ((-15, -7), (-16, 6), (-8, 10), (8, 10), (14, 12), (15, -2), (6, -8)), ox + 6, oy + 65, 1.0, "goat", 8.0, 3.0)
    shape(f, ((-7, -5), (-6, 6), (2, 8), (13, -1), (10, -6)), ox + 26, oy + 80, 1.0, "head", 7.0, 2.6, holes=((2, 2, 1.9),))
    for dx in (0, 5):
        chain(f, ((ox + 23 + dx, oy + 88, 0), (ox + 17 + dx, oy + 97, 0), (ox + 8 + dx, oy + 100, 0)), 2.8, 2.2, "horn", 3.0, step=4.6)
    bar(f, at(ox + 28, oy + 73), at(ox + 27, oy + 64), 2.6, 3.0, "beard", 4.6)
    for x in (-7, -2, 13, 18):
        bar(f, at(ox + x, oy + 58, 3), at(ox + x, oy + 47, 3), 3.0, 3.4, "leg", 4.8)
    bar(f, at(ox - 10, oy + 72), at(ox - 15, oy + 80), 3.2, 3.0, "short tail", 4.6)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TopShelf": (top_shelf, "Four ways to reach high leaves: a giraffe's neck, an elephant's trunk, a gerenuk on its hind legs and a goat up the tree.", "One of them read the question again. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
