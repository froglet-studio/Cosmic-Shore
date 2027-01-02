#!/usr/bin/env python3
"""A silverback gorilla up on its hind legs beating its chest."""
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


def heard_a_mile_off(seed=0):
    """A gorilla beating its chest: a silverback from in front, up on its short hind legs, a peaked head sunk between
    huge shoulders, one cupped hand on the chest and the other swung out to strike, mouth
    a hard line."""
    f = Figure()
    torso = ((-16, 46), (-36, 43), (-46, 32), (-44, 14), (-36, -4), (-34, -24), (-28, -36), (28, -36), (34, -24), (36, -4), (44, 14), (46, 32), (36, 43), (16, 46))
    shape(f, torso, 0.0, 0.0, 1.0, "gorilla", 15.0, 4.6)
    head = ((-14, 40), (-22, 50), (-24, 62), (-20, 74), (-12, 88), (0, 96), (12, 88), (20, 74), (24, 62), (22, 50), (14, 40))
    shape(f, head, 0.0, 6.0, 1.0, "head", 3.0, 3.4, holes=((-9.4, 68, 4.6), (9.4, 68, 4.6)))
    for g in (-1.0, 1.0):
        f.plate(at(9.4 * g, 74.0, 4.0), NEAR, UP, (3.2, 3.2, 3.2), "eye")
        f.plate(at(9.4 * g, 82.0, 10.0), NEAR, W.unit(at(1.0, 0.14 * -g)), (5.0, 7.0, 17.0), "brow")
        f.plate(at(27.0 * g, 66.0, 0.0), NEAR, UP, (5.0, 4.0, 8.0), "ear")
        shape(f, ((8, -30), (6, -48), (12, -66), (10, -84), (22, -90), (38, -88), (38, -78), (32, -72), (38, -52), (34, -28)), 0.0, 0.0, 1.0, "leg", 13.0, 4.6, (), g)
        for i in range(4):
            f.plate(at((13.0 + 7.0 * i) * g, -86.0, 20.0), NEAR, UP, (6.0, 14.0, 7.0), "toe")
        chain(f, ((6 * g, 30, 17), (20 * g, 24, 18), (34 * g, 32, 15)), 4.0, 4.0, "chest", 3.0, step=5.0)
    muzzle = ((-15, 46), (-16, 56), (-9, 64), (9, 64), (16, 56), (15, 46), (9, 40), (-9, 40))
    o = f.plate
    f.plate = lambda p, n, a, s, part: o(p + NEAR * 13.0, n, a, s, part)
    shape(f, muzzle, 0.0, 6.0, 1.0, "muzzle", 3.0, 3.2, holes=((-4, 57, 2.6), (4, 57, 2.6), (-7, 47, 2.6), (-3, 46.4, 2.6), (3, 46.4, 2.6), (7, 47, 2.6)))
    f.plate = lambda p, n, a, s, part: o(p + NEAR * 24.0, n, a, s, part)
    shape(f, ((-28, 47), (-46, 46), (-62, 30), (-78, 4), (-82, -12), (-74, -21), (-60, -18), (-40, 0), (-18, 10), (-11, 20), (-18, 31), (-32, 27), (-56, 8), (-50, 22), (-34, 32)), 0.0, 0.0, 1.0, "arm", 6.0, 4.2)
    shape(f, ((24, 26), (40, 16), (60, 3), (76, -12), (90, -8), (96, 12), (90, 40), (84, 58), (76, 72), (60, 72), (53, 60), (62, 48), (72, 24), (62, 38), (46, 50), (22, 48)), 0.0, 0.0, 1.0, "arm", 6.0, 4.2)
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HeardAMileOff": (heard_a_mile_off, "A silverback gorilla up on its hind legs beating its chest.", "It says how big he is, so that nobody has to find out. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
