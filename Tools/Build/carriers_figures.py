#!/usr/bin/env python3
"""Four ways to carry the young: an opossum's back, a kangaroo's pouch, a swan's back and a crocodile's mouth."""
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




def no_pram_needed(seed=0):
    """Four ways to carry your young, two above two: an opossum with three on her back; a kangaroo with one looking out of
    her pouch; a swan with two riding between her wings; and a crocodile's head with three small ones looking out between
    her teeth."""
    f = Figure()
    # opossum
    ox, oy = -56.0, 46.0
    shape(f, ((-28, -4), (-26, 10), (-12, 18), (8, 17), (22, 9), (34, 5), (44, -3), (36, -8), (20, -8), (0, -10), (-20, -10)), ox - 4, oy, 1.0, "opossum", 6.0, 3.8, holes=((30, 0, 2.6),))
    f.plate(at(ox + 14, oy + 16, 2), NEAR, UP, (7.0, 4.0, 7.0), "ear")
    for x, d in ((-22, -4), (-14, 2), (8, -3), (15, 3)):
        chain(f, ((ox + x, oy - 12, 0), (ox + x + d, oy - 26, 0)), 4.4, 3.6, "leg", 5.0, step=4.8)
    chain(f, ((ox - 33, oy + 4, 0), (ox - 40, oy + 16, 0), (ox - 36, oy + 30, 0), (ox - 26, oy + 32, 0)), 3.4, 2.2, "tail", 4.0, step=4.8)
    for x, y in ((-24, 24), (-10, 28), (4, 27)):
        orb(f, ox + x, oy + y, 0.0, 5.6, "young one")
        orb(f, ox + x + 7, oy + y + 4, 0.0, 3.4, "young one's head")
        for d in (-1.6, 1.6):
            bar(f, at(ox + x + 6.6 + d, oy + y + 8), at(ox + x + 6.6 + 1.5 * d, oy + y + 12), 1.8, 2.4, "young one's ear", 3.4)
    # kangaroo
    ox, oy = 56.0, 34.0
    shape(f, ((-22, -16), (-20, 4), (-8, 22), (4, 38), (10, 40), (15, 30), (18, 12), (22, -6), (14, -18), (-4, -22)), ox, oy, 1.0, "kangaroo", 7.0, 3.8)
    shape(f, ((-8, -4), (-8, 6), (0, 9), (9, 4), (19, -2), (17, -8), (4, -7)), ox + 12, oy + 50, 1.0, "head", 5.0, 3.2)
    for x in (4, 10):
        bar(f, at(ox + x, oy + 60), at(ox + x - 4, oy + 74), 4.4, 3.6, "ear", 5.0)
    chain(f, ((ox + 19, oy + 22, 3), (ox + 28, oy + 14, 3), (ox + 34, oy + 18, 3)), 3.6, 2.8, "arm", 4.0, step=4.6)
    chain(f, ((ox - 6, oy - 20, 3), (ox + 4, oy - 29, 3), (ox + 28, oy - 30, 3)), 7.0, 4.6, "long foot", 6.0, step=5.2)
    chain(f, ((ox - 22, oy - 14, 0), (ox - 32, oy - 26, 0), (ox - 46, oy - 30, 0)), 8.0, 4.0, "tail", 6.0, step=5.4)
    orb(f, ox + 27, oy + 0, 4.0, 5.8, "joey")
    for d in (-2.0, 2.0):
        bar(f, at(ox + 26 + d, oy + 6, 4), at(ox + 25 + 1.8 * d, oy + 13, 4), 2.4, 2.6, "joey's ear", 3.8)
    # swan
    ox, oy = -56.0, -78.0
    shape(f, ((-36, 14), (-22, 10), (-6, 6), (12, 4), (24, 6), (30, -4), (20, -15), (-10, -16), (-28, -8)), ox, oy, 1.0, "swan", 7.0, 3.8)
    chain(f, ((ox + 25, oy + 6, 0), (ox + 33, oy + 18, 0), (ox + 27, oy + 32, 0), (ox + 24, oy + 44, 0), (ox + 30, oy + 54, 0)), 7.0, 5.0, "swan's neck", 6.0, step=4.8)
    orb(f, ox + 34, oy + 56, 0.0, 5.4, "swan's head")
    bar(f, at(ox + 39, oy + 55), at(ox + 49, oy + 50), 4.0, 4.0, "bill", 4.6)
    for x in (-16, 3):
        orb(f, ox + x, oy + 17, 0.0, 6.6, "cygnet")
        orb(f, ox + x + 5, oy + 27, 0.0, 4.2, "cygnet's head")
        bar(f, at(ox + x + 9, oy + 27), at(ox + x + 14, oy + 25), 2.0, 2.4, "cygnet's bill", 4.0)
    for k in range(9):
        f.plate(at(ox - 42 + 10.4 * k, oy - 22 + 1.6 * (-1) ** k), NEAR, RIGHT, (3.0, 9.0, 8.6), "water")
    # crocodile
    ox, oy = 56.0, -84.0
    shape(f, ((-36, 2), (-34, 20), (-24, 30), (-14, 26), (2, 20), (24, 16), (40, 18), (44, 12), (36, 9), (10, 8), (-10, 6), (-22, 2)), ox, oy + 4, 1.0, "crocodile", 6.0, 3.6, holes=((-23, 21, 2.8),))
    shape(f, ((-36, 0), (-22, -4), (0, -8), (30, -8), (40, -6), (38, -13), (10, -18), (-20, -16), (-36, -10)), ox, oy, 1.0, "lower jaw", 6.0, 3.6)
    for x in (-2, 12, 26, 36):
        bar(f, at(ox + x, oy + 11, 3), at(ox + x, oy + 5, 3), 2.8, 3.0, "tooth", 6.0)
    for x in (-10, 6, 21):
        orb(f, ox + x, oy - 2, 2.0, 4.0, "hatchling's head")
        bar(f, at(ox + x + 4, oy - 2, 3), at(ox + x + 10, oy - 3, 3), 2.8, 3.0, "hatchling's snout", 4.4)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NoPramNeeded": (no_pram_needed, "Four ways to carry the young: an opossum's back, a kangaroo's pouch, a swan's back and a crocodile's mouth.", "The one with the teeth is the gentlest. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
