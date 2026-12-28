#!/usr/bin/env python3
"""A Portuguese man o' war with a fish caught in its threads."""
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


def goes_where_blown(seed=0):
    """A Portuguese man o' war with a fish in its threads: on the water a clear bladder, one end drawn out to a point,
    with a puckered sail along its top; under it a clump of short curled feeding parts, and from that long beaded
    threads trailing down, some coiled like springs; a fish hangs caught among them."""
    f = Figure()
    bag = ((-66, 58), (-60, 48), (-40, 42), (-10, 40), (20, 42), (42, 48), (60, 58), (76, 64), (64, 70), (44, 74), (20, 78), (-14, 78), (-42, 74), (-58, 68))
    shape(f, bag, 0.0, 0.0, 1.0, "bladder", 13.0, 4.6)
    n = 15
    for i in range(n):                                                    # the sail
        q = (i + 0.5) / n
        x = -52.0 + 106.0 * q
        h = 6.0 + 20.0 * math.sin(math.pi * q) ** 0.8
        y = 75.0 + 5.0 * math.sin(math.pi * q)
        f.plate(at(x, y + 0.5 * h, 4.0 * (-1) ** i), W.unit(NEAR + RIGHT * 0.5 * (-1) ** i), UP, (6.6, 2.8, h), "sail")
        f.plate(at(x, y + h + 2.0), NEAR, W.unit(at(1.0, 0.5 * (-1) ** i)), (3.4, 5.0, 7.6), "sail edge")
    for j in range(3):                                                    # water
        for m in range(26):
            x = -94.0 + 7.5 * m
            if j != 1 or abs(x) > 62.0:
                f.plate(at(x, 45.0 + 2.6 * math.sin(0.9 * m + j), 30.0 - 30.0 * j), UP, W.unit(at(1.0, 0.3 * math.cos(0.9 * m + j))), (17.0, 3.0, 7.0), "water")
    for i in range(9):
        x = -40.0 + 10.0 * i
        chain(f, ((x, 38, 5 * math.sin(2 * i)), (x + 3, 30, 5 * math.sin(2 * i)), (x - 2, 21 - 3 * (i % 3), 6 * math.sin(2 * i))), 6.6, 3.6, "feeding part", 5.0, step=4.4)
    for i, (x, L, dx, w) in enumerate(((-44, 120, -34, 5), (-32, 96, -20, 4), (-20, 142, -14, 6), (-12, 84, -10, 4), (14, 150, 2, 5), (24, 108, 14, 5), (34, 138, 22, 6), (44, 90, 32, 4))):
        P = [(x + dx * u + w * math.sin(9.0 * u + i), 32.0 - L * u, 9.0 * math.sin(2.1 * i)) for u in [k / 14.0 for k in range(15)]]
        chain(f, P, 3.0, 2.6, "thread", 2.8, step=6.0)
        for k in range(2, 15, 2):
            f.plate(at(*P[k]), NEAR, UP, (5.6, 5.0, 4.0), "sting")
    fish = ((-26, 0), (-16, 9), (0, 13), (14, 9), (24, 3), (36, 13), (34, 0), (36, -13), (24, -3), (14, -8), (0, -11), (-16, -7))
    c, s = math.cos(-0.9), math.sin(-0.9)
    shape(f, tuple((x * c - y * s, x * s + y * c) for x, y in fish), 0.0, -62.0, 0.96, "fish", 6.0, 3.8, holes=((-15 * c - 3 * s, -15 * s + 3 * c, 3.8),))
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "GoesWhereBlown": (goes_where_blown, "A Portuguese man o' war with a fish caught in its threads.", "It is not one animal, and it has never once chosen a direction. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
