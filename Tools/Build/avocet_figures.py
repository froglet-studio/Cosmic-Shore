#!/usr/bin/env python3
"""An avocet with its turned-up bill in the shallows, two chicks beside it."""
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


def sweeps_the_shallows(seed=0):
    """An avocet and its chicks in shallow water: the bird side on, slim, on very long thin legs, neck curved down, a
    long thin bill that bends upward at the end like a fine curved needle, just touching the water; two bold bars
    along the folded wing; two fluffy chicks with short bills already turned up; rings on the water."""
    f = Figure()
    body = ((-46, 20), (-34, 26), (-14, 30), (8, 31), (22, 31), (34, 36), (44, 34), (51, 24), (53, 12), (55, 4), (61, 0), (64, -7), (61, -14), (53, -15), (47, -9), (46, 2), (44, 14), (39, 23), (32, 22), (22, 12), (8, 6), (-18, 10), (-34, 15))
    shape(f, body, -18.0, 32.0, 1.0, "avocet", 8.0, 3.6, holes=((56, -6, 3.4), (4, 21, 0.1)))
    f.plate(at(38.0, 26.0, 4.0), NEAR, UP, (2.6, 2.6, 2.6), "eye")
    chain(f, ((44, 18, 0), (52, 2, 0), (62, -16, 0), (71, -26, 0), (79, -29, 0), (87, -28, 0), (94, -22, 0)), 4.6, 1.6, "bill", 3.6, step=4.4)
    for y in (0.0, -9.0):
        chain(f, ((-50, 54 + y, 9), (-36, 57 + y, 9), (-14, 57 + 0.8 * y, 9)), 5.0, 5.0, "bar on the wing", 3.0, step=5.6)
    for pts in (((-20, 40, 4), (-14, 14, 5), (-22, -14, 5), (-20, -44, 5)), ((-30, 42, -4), (-40, 18, -5), (-38, -12, -5), (-46, -44, -5))):
        chain(f, pts, 4.0, 3.2, "leg", 4.0, step=5.0)
    chick = ((-15, 5), (-6, 12), (3, 11), (7, 15), (13, 19), (19, 16), (20, 10), (15, 6), (11, 1), (5, -6), (-6, -7), (-14, -2))
    for x, y, k in ((22.0, -29.0, 0.95), (-78.0, -29.0, 0.9)):
        shape(f, chick, x, y, k, "chick", 8.0, 3.2, holes=((14, 12, 3.0),))
        chain(f, ((x + 19 * k, y + 12 * k, 0), (x + 27 * k, y + 10 * k, 0), (x + 33 * k, y + 13 * k, 0)), 2.6, 1.6, "chick bill", 2.4, step=4.0)
        for h in (-3.0, 4.0):
            chain(f, ((x + h, y - 6, 0), (x + h, y - 16, 0)), 2.6, 2.4, "chick leg", 2.6, step=4.4)
    for m in range(27):
        f.plate(at(-98.0 + 7.5 * m, -48.0 + 2.0 * math.sin(0.9 * m)), UP, RIGHT, (62.0, 3.0, 6.9), "water")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SweepsTheShallows": (sweeps_the_shallows, "An avocet with its turned-up bill in the shallows, two chicks beside it.", "A bill bent the wrong way for everything but this. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
