#!/usr/bin/env python3
"""Elephants shoulder to shoulder round a calf, and two lions thinking again."""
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


def nobody_gets_through(seed=0):
    """Elephants round a calf: three big elephants from in front, shoulder to shoulder, ears spread, trunks and tusks
    out, and between the front legs of the middle one a calf; before them at each side a lion on its belly, looking up."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.9 * p + RIGHT * 0.0 + UP * -2.0, n, a, tuple(0.9 * v for v in s), part)
    head = ((0, 34), (10, 33), (17, 27), (22, 30), (36, 29), (45, 18), (44, 0), (36, -15), (28, -20), (21, -10), (16, 2), (12, -8), (8, -14))
    def elephant(cx, cy, k, step, trunk):
        full = [(x, y) for x, y in head] + [(-x, y) for x, y in reversed(head) if x > 0]
        shape(f, full, cx, cy, k, "elephant", 6.0, step, holes=((-10.4, 9, 2.8 if k > 0.6 else 2.2), (10.4, 9, 2.8 if k > 0.6 else 2.2)))
        chain(f, [(cx + k * x, cy + k * y, 12.0 * k + 2) for x, y in trunk], 11.0 * k, 5.0 * k, "trunk", 9.0 * k, step=max(3.8, 5.2 * k))
        for g in (-1.0, 1.0):
            if k > 0.6:
                chain(f, ((cx + g * 9 * k, cy - 11 * k, 14.0), (cx + g * 14 * k, cy - 26 * k, 20.0), (cx + g * 11 * k, cy - 36 * k, 25.0)), 4.4, 2.6, "tusk", 4.4, step=4.6)
            chain(f, ((cx + g * 20 * k, cy - 14 * k, -8.0 * k), (cx + g * 20 * k, cy - 78 * k, -8.0 * k)), 15.0 * k, 14.0 * k, "foreleg", 12.0 * k, step=max(4.4, 6.4 * k))
        for i in range(5):                                                 # the back, over the head
            a = math.radians(25.0 + 32.5 * i)
            f.plate(at(cx + 34 * k * math.cos(a), cy + (16 + 26 * math.sin(a)) * k, -12.0 * k), NEAR, at(-math.sin(a), math.cos(a)), (8.0 * k, 8.0 * k, 19.0 * k), "back")
    T = ((0, -12), (1, -26), (-1, -42), (4, -56), (13, -62), (19, -56))
    elephant(-68.0, 26.0, 0.74, 4.4, T)
    elephant(68.0, 26.0, 0.74, 4.4, [(-x, y) for x, y in T])
    elephant(0.0, 44.0, 0.94, 4.6, ((0, -12), (0, -24), (5, -34), (14, -38), (20, -32)))
    elephant(0.0, -20.0, 0.35, 2.6, ((0, -12), (3, -28), (-2, -44)))
    lion = ((-34, 6), (-33, 15), (-26, 21), (-17, 20), (-10, 12), (6, 11), (22, 13), (32, 8), (35, -4), (30, -10), (-20, -10), (-24, -2), (-30, 0))
    mane = ((-31, -3), (-37, 6), (-36, 17), (-28, 25), (-16, 25), (-9, 17), (-9, 6), (-14, -3))
    for g in (-1.0, 1.0):
        shape(f, lion, g * 60.0, -70.0, 0.84, "lion", 5.0, 3.6, holes=((-26, 12, 2.6),), flip=g)
        chain(f, ((g * 60.0 - g * 20.0, -77.0, 9.0), (g * 60.0 - g * 40.0, -79.0, 9.0)), 6.0, 5.0, "paw", 5.0, step=5.0)
        shape(f, mane, g * 60.0, -70.0, 0.84, "mane", 11.0, 3.4, holes=((-26, 11, 4.0),), flip=g)
        chain(f, ((g * 88.0, -74.0, 0.0), (g * 96.0, -66.0, 0.0), (g * 93.0, -56.0, 0.0)), 3.0, 2.6, "tail", 3.0, step=4.8)
    for m in range(28):
        f.plate(at(-95.0 + 7.0 * m, -83.0 + 1.4 * math.sin(m), 0.0), UP, RIGHT, (50.0, 5.0, 6.6), "ground")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NobodyGetsThrough": (nobody_gets_through, "Elephants shoulder to shoulder round a calf, and two lions thinking again.", "The way to the smallest one is past all the biggest ones. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
