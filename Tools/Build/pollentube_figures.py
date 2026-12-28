#!/usr/bin/env python3
"""How a flower gets its seed: a grain on the sticky head sends a tube down the neck to the egg."""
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




def all_the_way_down(seed=0):
    """How a flower gets its seed, the middle of a flower cut open: a flask of a seed-case with a thick wall, a long neck
    going up from it to a broad sticky head, four round grains lying on the head; from one grain a thin tube runs down
    inside the neck, into the flask and up to a round egg on a short stalk; two petals and two stamens at the sides."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.9 * p + RIGHT * 22.0, n, a, tuple(0.9 * v for v in s), part)
    def wall(pts, w=7.0, part="wall"):
        for s in (-1.0, 1.0):
            chain(f, tuple((s * x, y) for x, y in pts), w, w, part, 9.0, step=5.4)
    wall(((0, -108), (20, -104), (33, -90), (37, -70), (31, -50), (20, -36), (13, -22), (11, 0), (11, 30), (13, 44)))
    wall(((13, 44), (24, 52), (34, 62)))
    for i in range(9):                                                    # the sticky head
        x = -32.0 + 8.0 * i
        if abs(x - 8.0) < 3.0:
            continue
        f.plate(at(x, 66.0 - 0.006 * x * x), NEAR, UP, (6.8, 12.0, 6.4), "sticky head")
        f.plate(at(x, 72.0 - 0.006 * x * x), NEAR, UP, (3.2, 4.0, 5.0), "sticky hair")
    for x, y, r in ((-28.0, 82.0, 9.0), (-9.0, 85.0, 9.0), (8.0, 84.0, 10.0), (30.0, 81.0, 9.0)):
        orb(f, x, y, 2.0, r, "pollen grain")
    chain(f, ((8, 73, 3), (6, 52, 3), (0, 30, 3), (3, 10, 6), (-4, -14, 8), (0, -34, 6), (-14, -50, 6), (-20, -68, 6), (-12, -76, 6)), 4.0, 4.0, "pollen tube", 4.4, step=4.6)
    orb(f, 2.0, -74.0, 2.0, 13.0, "egg")
    chain(f, ((8, -86, 0), (12, -98, 0)), 6.0, 7.0, "egg's stalk", 6.0)
    for s in (-1.0, 1.0):
        petal = ((40, -92), (62, -80), (82, -48), (92, -8), (88, 20), (74, 14), (60, -20), (48, -58))
        shape(f, petal, 0.0, 0.0, 1.0, "petal", 2.0, 5.0, flip=s)
        chain(f, ((40 * s, -84), (50 * s, -40), (52 * s, 0), (50 * s, 42)), 3.4, 3.0, "stamen", 3.6, step=6.0, z=9.0)
        for g in (-1.0, 1.0):
            f.plate(at((50 + 4.4 * g) * s, 52, 9), NEAR, UP, (7.6, 7.0, 18.0), "anther")
    chain(f, ((0, -108), (0, -118)), 12.0, 10.0, "stalk", 10.0)
    del f.plate
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AllTheWayDown": (all_the_way_down, "How a flower gets its seed: a grain on the sticky head sends a tube down the neck to the egg.", "The grain is dust, the road is a hundred times its length, and it starts at once. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
