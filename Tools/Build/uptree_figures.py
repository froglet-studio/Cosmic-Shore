#!/usr/bin/env python3
"""A leopard carrying a gazelle up a tree, out of a hyena's reach."""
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


def larder_upstairs():
    """A leopard with its catch up a tree: a stout trunk at the right and one thick bough reaching out from it to the left; along the bough the leopard standing side on, long and low, spots along its side and its tail hanging, one paw on a gazelle that lies slung over the bough like a cloth, its head with two ringed horns hanging down on one side and its thin legs on the other; far below on the ground a hyena looking up."""
    f = Figure()
    for m in range(30):                                                   # the trunk
        y = -98.0 + 204.0 * (m + 0.5) / 30
        w = 25.0 - 0.05 * (y + 98.0) + 9.0 * math.exp(-(y + 98.0) / 9.0)
        for g in (-1.0, 1.0):
            f.plate(at(80.0 + g * 0.25 * w, y, 0.0), NEAR, UP, (0.47 * w, 18.0, 6.6), "trunk")
    chain(f, ((70.0, 14.0), (40.0, 19.0), (0.0, 18.0), (-50.0, 20.0), (-96.0, 28.0)), 12.0, 8.0, "bough", 14.0, step=5.6)
    chain(f, ((84.0, 88.0), (104.0, 104.0)), 12.0, 8.0, "bough", 12.0, step=5.6)
    spots = ((-4.0, 53.0, 2.6), (8.0, 47.0, 2.7), (19.0, 54.0, 2.6), (31.0, 47.0, 2.7), (41.0, 54.0, 2.6), (50.0, 46.0, 2.5))
    shape(f, ((60, 40), (62, 52), (54, 62), (38, 64), (18, 61), (0, 63), (-12, 68), (-20, 75), (-30, 76), (-39, 70), (-46, 62), (-43, 57), (-32, 56), (-22, 52), (-14, 42), (6, 40), (30, 41), (46, 36)), 0.0, 0.0, 1.0, "leopard", 11.0, 3.9, holes=spots + ((-33.0, 66.0, 2.6),))
    f.plate(at(-24.0, 79.0), NEAR, W.unit(at(0.3, 1.0)), (6.6, 6.0, 6.0), "ear")
    for x, z, dx in ((-8.0, 5.0, -4.0), (2.0, -5.0, 0.0), (50.0, 5.0, 4.0), (42.0, -5.0, -3.0)):
        chain(f, ((x, 42.0, z), (x + dx, 27.0, z)), 9.0, 7.0, "leopard leg", 6.0, step=4.4)
    chain(f, ((61.0, 50.0, 4.0), (69.0, 36.0, 12.0), (64.0, 8.0, 14.0), (66.0, -14.0, 13.0), (58.0, -26.0, 13.0)), 6.0, 5.0, "tail", 6.0, step=4.6)
    # the gazelle slung over the bough: neck and head down on the left, haunch and legs on the right
    shape(f, ((-72, 30), (-60, 37), (-46, 37), (-34, 30), (-28, 18), (-28, 4), (-34, -4), (-42, 0), (-48, 10), (-56, 16), (-64, 12), (-68, 0), (-69, -14), (-66, -22), (-68, -32), (-76, -42), (-82, -40), (-82, -30), (-79, -20), (-80, -4), (-79, 14)), 0.0, 0.0, 1.0, "gazelle", 17.0, 3.6)
    for g in (0.0, 6.0):                                                  # ringed horns, pointing down and forward
        chain(f, ((-66.0 + g, -24.0, 4.0 - g), (-57.0 + g, -30.0, 4.0 - g), (-54.0 + g, -50.0, 4.0 - g)), 4.6, 2.6, "horn", 4.4, step=4.0)
    f.plate(at(-85.0, -20.0), NEAR, W.unit(at(-1.0, 0.5)), (5.0, 4.0, 9.0), "gazelle ear")
    for x, dx, z in ((-38.0, 2.0, 4.0), (-31.0, 7.0, -4.0)):
        chain(f, ((x, -4.0, z), (x + dx, -22.0, z), (x + dx - 4.0, -46.0, z)), 6.0, 3.4, "gazelle leg", 4.0, step=4.4)
    # below, a hyena
    shape(f, ((-84, -78), (-86, -66), (-76, -60), (-60, -54), (-52, -50), (-44, -40), (-34, -34), (-30, -38), (-36, -46), (-40, -56), (-44, -68), (-50, -73), (-68, -74), (-74, -80)), 42.0, -9.0, 0.94, "hyena", 9.0, 3.7)
    for x, z in ((-74.0, 4.0), (-68.0, -4.0), (-46.0, 4.0), (-41.0, -4.0)):
        chain(f, ((x + 43.0, -78.0, z), (x + 44.0, -95.0, z)), 5.0, 3.6, "hyena leg", 4.0, step=4.4)
    f.plate(at(2.0, -41.0), NEAR, W.unit(at(-0.6, 1.0)), (6.0, 5.0, 6.0), "hyena ear")
    for m in range(28):
        f.plate(at(-92.0 + 194.0 * (m + 0.5) / 28, -101.0 + 1.0 * math.sin(m * 1.9)), NEAR, UP, (6.6, 18.0, 6.0), "ground")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LarderUpstairs": (larder_upstairs, "A leopard carrying a gazelle up a tree, out of a hyena's reach.", "Stairs are the best lock there is. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
