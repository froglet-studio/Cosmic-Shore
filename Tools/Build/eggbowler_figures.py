#!/usr/bin/env python3
"""A banded mongoose throwing an egg backwards between its legs at a rock."""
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


def bowls_backwards():
    """A banded mongoose breaking an egg: the mongoose side on with its back to a boulder, long and slim with a pointed face, a small round ear and bars across its back, a thin tapering tail held up out of the way; behind it an egg in the air on its way to the boulder, and at the foot of the boulder the last egg, a jagged half shell with the yolk running out; one more whole egg waiting by its forepaws."""
    f = Figure()
    shape(f, ((-12, 22), (-6, 33), (8, 38), (24, 36), (38, 32), (48, 36), (55, 42), (64, 41), (80, 31), (79, 27), (66, 26), (56, 24), (48, 17), (36, 14), (18, 16), (2, 15), (-9, 13)), 0.0, 0.0, 1.0, "mongoose", 8.0, 3.9, holes=((65.0, 35.0, 2.8),))
    f.plate(at(54.0, 38.0, 8.0), NEAR, W.unit(at(-0.6, 1.0)), (7.0, 4.0, 7.0), "ear")
    for m in range(6):                                                    # bars over the back
        x = -2.0 + 7.6 * m
        f.plate(at(x, 29.0 - 0.012 * (x - 14.0) ** 2, 12.0), NEAR, W.unit(at(0.15, 1.0)), (3.4, 4.0, 13.0), "bar")
    for z in (5.0, -5.0):
        s = 0.0 if z > 0 else 7.0
        chain(f, ((-7.0 - s, 19.0, z), (-20.0 - s, 5.0, z), (-27.0 - s, -10.0, z), (-20.0 - s, -34.0, z), (-11.0 - s, -36.0, z)), 12.0, 4.0, "hind leg", 6.0, step=4.4)
        chain(f, ((44.0 + s, 18.0, z), (46.0 + s, -4.0, z), (42.0 + s, -34.0, z), (50.0 + s, -36.0, z)), 7.0, 4.0, "fore leg", 5.0, step=4.4)
    for m in range(15):                                                   # the tail, thick at the root and ending in a point
        q = m / 14.0
        x, y = -14.0 - 46.0 * q, 24.0 + 40.0 * q ** 1.5
        f.plate(at(x, y), NEAR, W.unit(at(-46.0, 60.0 * q ** 0.5)), (9.0 - 6.5 * q, 7.0 - 4.0 * q, 4.1), "tail")
    def egg(x, y, a):
        pts = []
        for m in range(14):
            b = TAU * m / 14
            u, v = 11.0 * math.cos(b), (8.0 - 1.6 * math.cos(b)) * math.sin(b)
            pts.append((x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)))
        shape(f, tuple(pts), 0.0, 0.0, 1.0, "egg", 11.0, 3.8)
    egg(-46.0, 6.0, 0.7)
    egg(66.0, -30.0, 0.0)
    shape(f, ((-88, -40), (-91, -20), (-88, 6), (-79, 18), (-68, 14), (-59, 2), (-57, -20), (-60, -40)), 0.0, 0.0, 1.0, "boulder", 22.0, 5.0)
    shape(f, ((-56, -40), (-58, -30), (-54, -20), (-49, -27), (-45, -19), (-41, -27), (-37, -20), (-34, -30), (-37, -40)), 0.0, 0.0, 1.0, "shell", 11.0, 3.4)
    f.plate(at(-46.0, -39.5, 12.0), NEAR, RIGHT, (4.0, 14.0, 26.0), "yolk")
    for m in range(28):
        x = -90.0 + 176.0 * (m + 0.5) / 28
        f.plate(at(x, -45.0 + 1.0 * math.sin(m * 1.9)), NEAR, UP, (5.8, 20.0, 7.0), "ground")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "BowlsBackwards": (bowls_backwards, "A banded mongoose throwing an egg backwards between its legs at a rock.", "Too round to bite. So it turns its back on the problem. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
