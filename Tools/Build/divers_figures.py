#!/usr/bin/env python3
"""How deep they dive: a duck, a penguin, a seal and, far below the rest, a sperm whale."""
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




def how_far_down(seed=0):
    """How deep they go: the sea's flat top right across, and under it four divers side on, each lower than the last,
    with a few bubbles going up from its head: a duck just under, a penguin with its flippers out, a seal, and far down
    over the sea bed a sperm whale."""
    f = Figure()
    top = 98.0
    for k in range(22):
        f.plate(at(-115 + 11.0 * k, top + 1.6 * (-1) ** k), NEAR, RIGHT, (3.6, 14.0, 9.4), "top of the sea")

    def bubbles(x, y, n):
        for i in range(n):
            s = 5.0 - 0.5 * i
            f.plate(at(x + 4.0 * (-1) ** i, y + 11.0 * i), NEAR, at(1.0, 1.0), (s, 5.0, s), "bubble")
    # duck
    ox, oy = -84.0, 74.0
    shape(f, ((-24, 7), (-14, 9), (2, 9), (13, 3), (13, -5), (2, -10), (-12, -7)), ox, oy, 1.0, "duck", 9.0, 3.0)
    chain(f, ((ox + 12, oy - 2, 0), (ox + 20, oy - 8, 0)), 6.0, 5.6, "neck", 5.0, step=4.4)
    shape(f, ((-6, -4), (-6, 4), (0, 7), (7, 3), (7, -4), (0, -7)), ox + 26, oy - 10, 1.0, "head", 8.0, 2.5, holes=((2, 2, 1.9),))
    bar(f, at(ox + 34, oy - 13), at(ox + 46, oy - 18), 3.8, 6.0, "flat bill", 4.8)
    for x, y in ((-15, -19), (-24, -13)):
        chain(f, ((ox - 8, oy - 7, 2), (ox + x, oy + y, 3)), 2.8, 5.6, "paddling foot", 3.0, step=4.6)
    bubbles(ox + 30, oy + 3, 1)
    # penguin
    ox, oy = 4.0, 46.0
    shape(f, ((-28, 0), (-14, 9), (4, 10), (16, 5), (17, -4), (4, -9), (-14, -8)), ox, oy, 1.0, "penguin", 10.0, 3.1)
    shape(f, ((-6, -4), (-6, 5), (1, 8), (8, 3), (7, -4), (0, -6)), ox + 22, oy + 2, 1.0, "head", 8.0, 2.5, holes=((2, 2, 1.9),))
    bar(f, at(ox + 31, oy + 2), at(ox + 43, oy + 0), 2.8, 3.2, "bill", 4.8)
    chain(f, ((ox + 5, oy - 8, 5), (ox - 5, oy - 20, 7), (ox - 17, oy - 27, 8)), 6.6, 4.0, "flipper", 3.4, step=4.8)
    chain(f, ((ox + 5, oy + 9, -4), (ox - 6, oy + 19, -6), (ox - 17, oy + 24, -7)), 6.0, 3.6, "flipper", 3.4, step=4.8)
    for d in (2.9, 3.4):
        bar(f, at(ox - 27, oy), at(ox - 27, oy) + at(math.cos(d), math.sin(d)) * 11, 4.0, 3.0, "foot", 4.6)
    bubbles(ox + 28, oy + 17, 3)
    # seal
    ox, oy = 76.0, -2.0
    shape(f, ((-36, 0), (-20, 11), (2, 14), (18, 11), (20, -4), (4, -13), (-18, -9)), ox, oy, 1.0, "seal", 11.0, 3.4)
    shape(f, ((-9, -8), (-8, 6), (0, 11), (9, 7), (13, 0), (10, -7), (0, -10)), ox + 27, oy + 7, 1.0, "head", 10.0, 2.7, holes=((3, 3, 2.3),))
    for d in (-0.1, -0.5):
        bar(f, at(ox + 38, oy + 4, 5), at(ox + 38, oy + 4, 5) + at(math.cos(d), math.sin(d)) * 11, 1.4, 1.6, "whisker", 5.0)
    chain(f, ((ox + 7, oy - 10, 5), (ox + 1, oy - 21, 6), (ox - 9, oy - 27, 6)), 6.6, 4.4, "flipper", 3.4, step=4.8)
    for dy in (7, -7):
        chain(f, ((ox - 34, oy, 0), (ox - 44, oy + 0.6 * dy, 0), (ox - 53, oy + 1.5 * dy, 0)), 4.6, 6.4, "hind flipper", 3.4, step=4.6)
    bubbles(ox + 30, oy + 25, 6)
    # sperm whale
    ox, oy = -30.0, -62.0
    shape(f, ((-62, 4), (-34, 14), (-6, 20), (22, 25), (52, 25), (60, 17), (60, -4), (50, -10), (22, -16), (-8, -13), (-36, -4)), ox, oy, 1.0, "sperm whale", 16.0, 4.7, holes=((24, -4, 3.0),))
    bar(f, at(ox + 20, oy - 21, 0), at(ox + 54, oy - 17, 0), 3.6, 5.0, "thin jaw", 5.4)
    for dy in (1.0, -1.0):
        chain(f, ((ox - 60, oy + 5, 0), (ox - 72, oy + 6 + 10 * dy, 0), (ox - 86, oy + 8 + 17 * dy, 0)), 7.6, 6.0, "fluke", 5.0, step=5.2)
    chain(f, ((ox + 4, oy - 12, 6), (ox - 4, oy - 23, 7), (ox - 13, oy - 28, 7)), 7.0, 5.0, "flipper", 4.0, step=4.8)
    bubbles(ox + 56, oy + 33, 5)
    for k in range(22):
        f.plate(at(-115 + 11.0 * k, -106 + 2.0 * math.sin(1.3 * k)), NEAR, RIGHT, (6.0, 16.0, 9.6), "sea bed")
    lit(f, clear=10.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HowFarDown": (how_far_down, "How deep they dive: a duck, a penguin, a seal and, far below the rest, a sperm whale.", "All of them are holding the same breath. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
