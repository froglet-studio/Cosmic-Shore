#!/usr/bin/env python3
"""A hip and a knee: a ball in a cup that turns every way, and a hinge."""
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




def two_ways_to_bend(seed=0):
    """Two joints side by side: at the left a hip, a round ball at the end of a slanting neck of bone sitting deep in a
    cup, with a ring of arrows for turning every way; at the right a knee, two round knuckles resting on a flat
    top with a small round cap in front, and one curved arrow for the one way it goes."""
    f = Figure()
    X = -44.0                                                             # the hip
    cup = ((-40, 86), (-34, 98), (-12, 104), (14, 102), (30, 92), (36, 74), (34, 54), (28, 40), (24, 46), (24, 60), (18, 71), (6, 77), (-8, 75), (-18, 68), (-24, 57), (-30, 52), (-38, 66))
    shape(f, cup, X, -12.0, 1.0, "cup", 8.0, 4.4)
    orb(f, X, 42.0, 0.0, 18.0, "ball", 3.0)
    shape(f, ((-8, 30), (12, 24), (4, 12), (2, -4), (4, -40), (6, -92), (-16, -92), (-16, -40), (-22, -4), (-34, 4), (-36, 16), (-26, 22)), X, 0.0, 1.0, "thigh bone", 8.0, 4.4)
    def swing(cx, cy, r, a0, a1):
        n = max(3, round(abs(a1 - a0) * r / 6.0))
        for i in range(n):
            a = a0 + (a1 - a0) * (i + 0.5) / n
            f.plate(at(cx + r * math.cos(a), cy + r * math.sin(a), 6.0), NEAR, at(-math.sin(a), math.cos(a)), (3.8, 3.4, abs(a1 - a0) * r / n * 0.92), "swing")
        for a, s in ((a0, -1.0), (a1, 1.0)):
            s *= 1.0 if a1 > a0 else -1.0
            u, t = at(math.cos(a), math.sin(a)), at(-math.sin(a), math.cos(a)) * s
            for i in range(3):
                f.plate(at(cx, cy, 6.0) + u * r + t * (1.6 + 3.2 * i), NEAR, u, (3.0, 3.8, 13.0 - 4.4 * i), "swing")
    swing(X - 5.0, 8.0, 92.0, -math.pi / 2 - 0.34, -math.pi / 2 + 0.34)
    swing(X + 26.0, -52.0, 13.0, -2.5, 2.5)
    K = 48.0                                                              # the knee
    shape(f, ((-9, 104), (9, 104), (8, 62), (12, 46), (21, 38), (23, 24), (16, 13), (4, 14), (0, 19), (-4, 14), (-16, 13), (-23, 24), (-21, 38), (-12, 46), (-8, 62)), K, 0.0, 1.0, "thigh bone", 8.0, 4.2)
    shape(f, ((-24, 6), (24, 6), (23, -6), (12, -20), (8, -40), (7, -92), (-8, -92), (-8, -40), (-13, -20), (-23, -6)), K, 0.0, 1.0, "shin bone", 8.0, 4.2)
    shape(f, ((31, 4), (34, 4), (34, -8), (33, -90), (29, -90), (28, -8)), K, 0.0, 1.0, "thin bone", 3.0, 4.2)
    for i in range(14):                                                   # the cap
        a = TAU * i / 14
        f.plate(at(K + 8.4 * math.cos(a), 33.0 + 9.4 * math.sin(a), 19.0), W.unit(NEAR + 0.4 * at(math.cos(a), math.sin(a))), at(-math.sin(a), math.cos(a)), (4.0, 3.4, 4.0), "cap")
    f.plate(at(K, 33.0, 21.0), NEAR, UP, (9.0, 3.4, 10.0), "cap")
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TwoWaysToBend": (two_ways_to_bend, "A hip and a knee: a ball in a cup that turns every way, and a hinge.", "One goes anywhere, one goes back and forth, and walking takes both. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
