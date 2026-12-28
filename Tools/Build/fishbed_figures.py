#!/usr/bin/env python3
"""A parrotfish asleep in a bubble of its own making while a moray goes by overhead."""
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


def blows_its_own_bed(seed=0):
    """A parrotfish asleep in the bubble it blows itself every night: the fish side on on the sand, blunt head, beak
    of a mouth, big scales; round it a clear bag, drawn as an outline and a few thin hoops, open a little at the nose;
    and over it a moray eel going by without noticing."""
    f = Figure()
    X, Y = 0.0, -50.0
    fish = ((-54, -2), (-53, 5), (-46, 14), (-32, 21), (-12, 23), (10, 20), (28, 12), (38, 7), (52, 18), (57, 17), (52, 0), (57, -17), (52, -18), (38, -7), (28, -11), (10, -19), (-12, -21), (-32, -18), (-46, -10), (-52, -6), (-44, -3))
    shape(f, fish, X, Y, 1.0, "parrotfish", 7.0, 4.0, holes=((-35, 8, 6.6),))
    f.plate(at(X - 35.0, Y + 8.0, 4.0), NEAR, UP, (4.0, 4.0, 4.0), "eye")
    f.plate(at(X - 57.0, Y + 1.0), NEAR, W.unit(at(-1.0, -0.5)), (5.0, 6.0, 5.0), "beak")
    f.plate(at(X - 54.0, Y - 6.0), NEAR, W.unit(at(-1.0, 0.3)), (4.0, 6.0, 5.0), "beak")
    chain(f, tuple((X - 20 + 8 * i, Y + 27 - 0.011 * (i - 2) ** 2 * 20, 0) for i in range(7)), 6.0, 5.0, "back fin", 2.6, step=5.0)
    shape(f, ((0, 0), (12, 6), (20, 0), (14, -8)), X - 22.0, Y - 2.0, 1.0, "side fin", 1.0, 3.8)
    rx, ry = 82.0, 37.0
    for i in range(46):                                                   # the bag
        a = TAU * (i + 0.5) / 46
        if abs(a - math.pi) < 0.12:
            continue
        d = W.unit(at(-rx * math.sin(a), ry * math.cos(a)))
        f.plate(at(X + rx * math.cos(a), Y + 1.0 + ry * math.sin(a)), NEAR, d, (3.0, 3.0, TAU * math.hypot(rx * math.sin(a), ry * math.cos(a)) / 46 * 0.72), "bubble")
    for x in (-62.0, -4.0, 30.0, 66.0):                                   # hoops round it
        r = ry * math.sqrt(1 - (x / rx) ** 2)
        for i in range(12):
            a = math.pi * (i + 0.5) / 12
            o = UP * math.cos(a) + NEAR * math.sin(a)
            f.plate(at(X + x, Y + 1.0) + o * r, o, W.unit(np.cross(RIGHT, o)), (2.0, 2.0, math.pi * r / 12 * 0.6), "bubble")
    for m in range(27):
        f.plate(at(-94.0 + 7.2 * m, Y - 41.0 + 1.2 * math.sin(1.9 * m)), UP, RIGHT, (62.0, 5.0, 6.7), "sand")
    P = ((90, 26, 0), (74, 42, 0), (52, 44, 0), (30, 32, 0), (8, 30, 0), (-14, 42, 0), (-34, 50, 0), (-48, 48, 0))
    chain(f, P, 6.0, 17.0, "moray", 10.0, step=4.2)
    chain(f, tuple((x + 1.0, y + 6.0 + 0.6 * i, 0) for i, (x, y, _) in enumerate(P)), 3.0, 6.0, "frill", 2.8, step=5.0)
    shape(f, ((-46, 38), (-46, 58), (-56, 62), (-68, 60), (-84, 52), (-85, 48), (-68, 48), (-60, 46), (-68, 42), (-82, 40), (-82, 36), (-64, 35)), 0.0, 0.0, 1.0, "moray head", 4.0, 3.5, holes=((-66, 54.5, 3.4),))
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "BlowsItsOwnBed": (blows_its_own_bed, "A parrotfish asleep in a bubble of its own making while a moray goes by overhead.", "Nobody can smell him in there. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
