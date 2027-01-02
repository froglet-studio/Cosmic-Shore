#!/usr/bin/env python3
"""A warthog lying down while four mongooses pick it over for ticks."""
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


def lies_down_for_it(seed=0):
    """A warthog having its ticks picked off: the warthog lying down side on with its legs folded, a long flat face with
    a wart under the eye and two curved tusks, a mane along its neck; and four mongooses at work on it, one on its
    back, one on its rump, one standing at its cheek and one at its belly."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.94 * p + RIGHT * 0.0 + UP * -18.0, n, a, tuple(0.94 * v for v in s), part)
    hog = ((-90, -52), (-88, -40), (-74, -30), (-58, -18), (-44, -10), (-30, -8), (-10, -14), (20, -14), (44, -16), (62, -24), (70, -40), (68, -58), (56, -66), (0, -68), (-30, -66), (-48, -58), (-66, -58), (-82, -60))
    shape(f, hog, 0.0, 0.0, 1.0, "warthog", 8.0, 4.4, holes=((-55, -29, 6.0), (-84, -48, 2.8)))
    f.plate(at(-55.0, -29.0, 5.0), NEAR, UP, (3.8, 3.8, 3.8), "eye")
    f.plate(at(-62.0, -42.0, 11.0), NEAR, W.unit(at(-0.6, -0.5, 0.6)), (7.0, 7.0, 9.0), "wart")
    for z in (15.0, -13.0):
        chain(f, ((-78, -50, z), (-90, -48, z + 3), (-97, -38, z + 3), (-94, -27, z)), 5.4, 2.4, "tusk", 5.0, step=4.0)
        f.plate(at(-40.0, -2.0, 0.6 * z), NEAR, W.unit(at(0.5, 1.0)), (5.4, 4.0, 14.0), "ear")
    for m in range(5):
        x = 4.0 + 5.0 * m
        f.plate(at(x, -4.0 - 0.6 * m), NEAR, W.unit(at(0.7, 1.0)), (2.6, 3.0, 17.0 - m), "mane")
    chain(f, ((-22, -62, 16), (-40, -72, 20), (-62, -74, 20)), 11.0, 6.0, "fore leg", 9.0, step=5.0)
    chain(f, ((50, -58, 16), (30, -72, 20), (8, -75, 20)), 15.0, 6.0, "hind leg", 9.0, step=5.0)
    chain(f, ((68, -34, 0), (80, -44, 0), (84, -60, 0)), 4.0, 3.0, "tail", 3.4, step=5.0)
    goose = ((-12, 22), (-6, 33), (8, 38), (24, 36), (38, 32), (48, 36), (55, 42), (64, 41), (80, 31), (79, 27), (66, 26), (56, 24), (48, 17), (36, 14), (18, 16), (2, 15), (-9, 13))
    def picker(X, Y, k, g, z):
        """feet at Y, the body from X on toward g"""
        o = f.plate
        f.plate = lambda p, n, a, s, part: o(p + NEAR * z, n, a, s, part)
        shape(f, goose, X, Y, k, "mongoose", 4.0, 3.2, holes=((65, 35, 1.8),), flip=g)
        f.plate(at(X + g * 54 * k, Y + 42 * k, 3.0), NEAR, UP, (4.0, 3.0, 4.0), "ear")
        for x in (0.0, 38.0):
            for e in (0.0, 9.0):
                chain(f, ((X + g * (x + e) * k, Y + 18 * k, 3.0 - 0.6 * e), (X + g * (x + e - 2) * k, Y, 3.0 - 0.6 * e)), 4.0, 3.0, "foot", 3.6, step=4.0)
        chain(f, ((X - g * 12 * k, Y + 26 * k, 0), (X - g * 32 * k, Y + 36 * k, 0), (X - g * 56 * k, Y + 60 * k, 0)), 5.0, 2.2, "tail", 3.4, step=4.0)
        f.plate = o
    picker(-2.0, -5.0, 0.62, -1.0, 0.0)
    picker(32.0, -14.0, 0.62, 1.0, 0.0)
    picker(-22.0, -92.0, 0.62, -1.0, 34.0)
    picker(78.0, -92.0, 0.62, -1.0, 34.0)
    for m in range(26):
        f.plate(at(-92.0 + 7.4 * m, -95.0 + 1.2 * math.sin(1.9 * m), 14.0), UP, RIGHT, (60.0, 5.0, 6.8), "ground")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LiesDownForIt": (lies_down_for_it, "A warthog lying down while four mongooses pick it over for ticks.", "It takes a good deal of trust, on both sides. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
