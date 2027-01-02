#!/usr/bin/env python3
"""A wildebeest leaping over a crocodile in the river."""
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


def mind_the_river():
    """A wildebeest crossing a river: in the middle of a leap from the bank at the left, big shoulders, a long hanging face with a beard, two horns curved up like a bracket, a mane, a tufted tail and its thin legs flung out before and behind; under it, straight up out of the waves, the long open jaws of a crocodile, saw-edged with teeth, with an eye on its bump."""
    f = Figure()
    B = ((-50, 12), (-42, 18), (-22, 15), (0, 22), (16, 28), (30, 28), (44, 32), (52, 28), (60, 10), (67, -8), (64, -16), (56, -15), (50, -4), (45, 7), (36, 10), (28, 2), (20, -12), (6, -14), (-14, -7), (-32, -4), (-46, -8), (-54, -2))
    shape(f, B, -4.0, 54.0, 1.0, "gnu", 13.0, 4.0, holes=((51.0, 16.0, 3.2),))
    ox, oy, k = -4.0, 54.0, 1.0
    P = lambda x, y, z=0.0: (ox + k * x, oy + k * y, z)
    for z in (-3.0, 3.0):                                                # horns
        chain(f, (P(48, 32, z), P(58, 30, 2.4 * z), P(65, 37, 2.8 * z), P(60, 47, 2.4 * z)), 5.0, 3.4, "horn", 4.4, step=4.4)
    for m in range(4):                                                   # beard and mane
        f.plate(at(ox + k * (47.0 - 4.0 * m), oy + k * (-4.0 + 3.0 * m)), NEAR, W.unit(at(-0.2, -1.0)), (3.4, 4.0, 11.0), "beard")
        f.plate(at(ox + k * (38.0 - 7.0 * m), oy + k * (34.0 - 2.2 * m)), NEAR, W.unit(at(-0.7, 1.0)), (3.4, 4.0, 9.0), "mane")
    for z, dx in ((-5.0, 0.0), (5.0, 6.0)):
        chain(f, (P(12 + dx, -12, z), P(26 + dx, -24, z), P(44 + dx, -25 - dx, z), P(58 + dx, -34 - dx, z)), 6.4, 3.8, "foreleg", 5.6, step=6.0)
        chain(f, (P(-44 - dx, -4, z), P(-54 - dx, -16, z), P(-70 - dx, -14 + dx, z), P(-84 - dx, -24 + dx, z)), 8.0, 3.8, "hind leg", 6.0, step=6.0)
    chain(f, (P(-52, 16), P(-66, 22), P(-80, 16)), 3.6, 3.0, "tail", 3.6, step=5.0)
    for m, w in enumerate((6.0, 8.0, 6.0)):
        f.plate(at(ox + k * (-83.0 - 3.6 * m), oy + k * (14.0 - 2.6 * m)), NEAR, W.unit(at(-1.0, -0.7)), (w, 5.0, 4.6), "tuft")
    # the crocodile
    up = ((-14, -60), (-6, -52), (4, -46), (10, -38), (18, -34), (24, -22), (40, 0), (46, 12), (42, 19), (36, 16), (22, 0), (6, -18), (-8, -32), (-20, -42), (-30, -50), (-34, -60))
    shape(f, [(-x, y) for x, y in up], 2.0, 0.0, 1.0, "upper jaw", 13.0, 3.8, holes=((-6.0, -40.0, 3.0),))
    lo = ((-6, -62), (12, -60), (34, -48), (58, -30), (62, -19), (52, -16), (32, -32), (12, -44), (-4, -50))
    shape(f, lo, 14.0, 0.0, 1.0, "lower jaw", 13.0, 3.8)
    for m in range(6):
        t = (m + 0.5) / 6
        f.plate(at(-30.0 + 38.0 * t, 11.0 - 42.0 * t) + W.unit(at(1.0, 0.95)) * 4.0, NEAR, W.unit(at(1.0, 0.95)), (5.0, 5.0, 8.0), "tooth")
        f.plate(at(64.0 - 38.0 * t, -17.0 - 26.0 * t) + W.unit(at(-0.6, 1.0)) * 3.6, NEAR, W.unit(at(-0.6, 1.0)), (5.0, 5.0, 8.0), "tooth")
    for j in range(2):
        for m in range(30):
            x = -98.0 + 196.0 * (m + 0.5) / 30
            y = lambda q: -64.0 - 13.0 * j + 3.4 * math.sin(q * TAU / 34.0 + 1.5 * j)
            a, b = at(x - 3.0, y(x - 3.0)), at(x + 3.0, y(x + 3.0))
            f.plate(0.5 * (a + b), NEAR, W.unit(b - a), (5.0, 30.0 - 10.0 * j, 5.9), "wave")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "MindTheRiver": (mind_the_river, "A wildebeest leaping over a crocodile in the river.", "The grass is better on the other side. The river knows that too. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
