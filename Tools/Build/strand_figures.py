#!/usr/bin/env python3
"""A dolphin chasing fish up a mud bank."""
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


def supper_on_the_beach():
    """A dolphin driving fish ashore: a big dolphin with a long open beak, a curved back fin and flukes has shot up out of the water and lies tilted on a sloping bank of mud with its tail still over the waves; in front of its beak a scatter of small fish is leaping up the slope; at the left the water in two lines of waves."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.88 * p + UP * 13.0 + RIGHT * 4.0, n, a, tuple(0.88 * v for v in s), part)
    D = ((-62, 4), (-46, 14), (-30, 20), (-14, 22), (-12, 34), (-4, 38), (-1, 24), (14, 20), (26, 16), (33, 10), (50, 9), (52, 6), (36, 4), (50, -1), (48, -4), (30, -4), (18, -8), (10, -10), (2, -22), (-6, -24), (-4, -10), (-24, -6), (-44, -1), (-60, -4), (-76, -10), (-70, 1), (-80, 12), (-70, 10))
    ca, sa = math.cos(0.30), math.sin(0.30)
    rot = [(x * ca - y * sa, x * sa + y * ca) for x, y in D]
    e = (27.0 * ca - 9.6 * sa, 27.0 * sa + 9.6 * ca)
    shape(f, rot, -22.0, -24.0, 1.12, "dolphin", 14.0, 4.6, holes=((*e, 3.6),))
    def bank(x):
        return -62.0 + 0.36 * (x + 20.0) if x > -20.0 else -62.0
    for m in range(17):                                                  # the mud, a stepped slope
        x = -20.0 + 6.8 * (m + 0.5)
        h = 26.0
        f.plate(at(x, bank(x) - 0.5 * h + 2.0), NEAR, UP, (6.4, 34.0, h), "mud")
    for j in range(2):
        for m in range(13):
            x = -98.0 + 78.0 * (m + 0.5) / 13
            y = lambda q: -62.0 - 14.0 * j + 3.6 * math.sin(q * TAU / 30.0 + j)
            a, b = at(x - 2.9, y(x - 2.9)), at(x + 2.9, y(x + 2.9))
            f.plate(0.5 * (a + b), NEAR, W.unit(b - a), (5.0, 26.0, 5.6), "wave")
    for x, y, t in ((52.0, 2.0, 0.9), (66.0, 20.0, 0.3), (84.0, 8.0, -0.6), (68.0, -6.0, 0.5), (56.0, 36.0, 1.1), (82.0, 38.0, -0.2), (94.0, 26.0, 0.8)):
        u = W.unit(at(math.cos(t), math.sin(t)))
        s = W.unit(np.cross(u, NEAR))
        for q, w in ((-7.6, 8.4), (-4.0, 3.4), (0.0, 8.4), (4.2, 8.0), (8.0, 4.0)):
            f.plate(at(x, y) + u * q, NEAR, u, (w, 5.0, 3.7), "fish")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SupperOnTheBeach": (supper_on_the_beach, "A dolphin chasing fish up a mud bank.", "The fish left the sea to get away from it. It followed, just this once, and just far enough. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
