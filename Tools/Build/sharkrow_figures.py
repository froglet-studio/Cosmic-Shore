#!/usr/bin/env python3
"""Three sharks from above: hammerhead, whale shark and great white."""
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
        f.plate(P[k] + d * s, W.unit(NEAR - d * float(NEAR @ d)), d, (w0 + (w1 - w0) * q, thick, T / n), part)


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




def three_from_above(seed=0):
    """Three sharks from above, side by side, all heading up: a hammerhead with an eye at each end of its bar, a whale shark
    broad as a boat with rows of round spots, and a great white with a pointed snout and swept fins."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.82 * p + RIGHT * 23.0 + UP * 28.0, n, a, tuple(0.82 * v for v in s), part)
    half = {
        "hammerhead": ((0, 97), (14, 101), (30, 95), (31, 85), (14, 84), (8, 76), (10, 48), (27, 26), (29, 18), (11, 26), (9, -14), (17, -28), (7, -26), (4, -66), (13, -92), (0, -80)),
        "whale shark": ((0, 108), (15, 107), (20, 97), (20, 62), (33, 40), (36, 26), (19, 36), (15, -10), (23, -26), (11, -22), (5, -66), (14, -96), (0, -82)),
        "great white": ((0, 106), (7, 90), (12, 68), (14, 48), (33, 20), (35, 10), (14, 24), (11, -14), (18, -28), (8, -26), (4, -66), (14, -92), (0, -80)),
    }
    for name, x0 in (("hammerhead", -58.0), ("whale shark", 4.0), ("great white", 66.0)):
        k = 1.0
        h = half[name]
        side = list(h) + [(-x, y) for x, y in h[-2:0:-1]]
        spots = ()
        if name == "whale shark":
            spots = [(x, y, 2.2) for i, y in enumerate(range(-24, 88, 12)) for x in ((-7, 7) if i % 2 else (0,))]
        elif name == "hammerhead":
            spots = ((26, 90, 2.6), (-26, 90, 2.6))
        else:
            spots = ((7, 80, 2.4), (-7, 80, 2.4))
        shape(f, side, x0, 0.0, k, name, 6.0, 3.4, holes=spots)
        for i, y in enumerate((20, -34)):  # the fins on the back, edge up
            f.plate(at(x0, k * y, 14.0), RIGHT, UP, (9.0 - 3 * i, 2.8, 13.0 - 4 * i), name)
        if name == "whale shark":
            chain(f, ((x0 - 12, k * 104, 8), (x0 + 12, k * 104, 8)), 2.6, 2.6, "wide mouth", 3.0, step=5.0)
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ThreeFromAbove": (three_from_above, "Three sharks from above: hammerhead, whale shark and great white.", "One brought a hammer, one drinks soup, one has a reputation. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
