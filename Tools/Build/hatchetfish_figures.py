#!/usr/bin/env python3
"""Two hatchetfish with lamps along their bellies, under the last of the daylight."""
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




def no_shadow(seed=0):
    """How a hatchetfish hides from below: two hatchetfish side on, one behind the other, each a deep thin blade with a
    narrow stalk of a tail, a big round eye that looks up and a mouth turned up; along the belly's edge a row of
    lamps, each throwing a short beam straight down; above them the last daylight coming down in broken strips."""
    f = Figure()
    side = ((-34, 14), (-30, 22), (-18, 27), (-2, 28), (12, 24), (22, 14), (30, 8), (44, 5), (44, -3), (28, -4), (20, -12), (10, -26), (-4, -34), (-18, -32), (-28, -20), (-36, -2), (-38, 8))
    for X, Y, k in ((-26.0, 30.0, 1.3), (34.0, -46.0, 1.0)):
        shape(f, side, X, Y, k, "hatchetfish", 5.0, 4.2, holes=((-22, 14, 6.4 * k),))
        f.plate(at(X - 22 * k, Y + 15.5 * k, 5.0), NEAR, UP, (6.0 * k, 4.4, 6.0 * k), "eye")
        for s in (-1.0, 1.0):                                             # the tail
            chain(f, ((X + 44 * k, Y + 1 * k), (X + 60 * k, Y + (1 + 14 * s) * k)), 8.0 * k, 4.0 * k, "tail", 3.0, step=4.6)
        for i in range(4):                                                # the back fin
            bar(f, at(X + (2 + 5 * i) * k, Y + 28 * k - 2.0 * i), at(X + (8 + 5 * i) * k, Y + 40 * k - 3.0 * i), 3.4, 2.6, "fin", 5.0)
        lamps = ((-31, -16), (-23, -28), (-13, -35), (-2, -36), (9, -29), (17, -19), (25, -9), (36, -8))
        for i, (x, y) in enumerate(lamps):
            p = at(X + x * k, Y + (y - 4) * k)
            f.plate(p, NEAR, UP, (5.6 * k, 7.0, 6.4 * k), "lamp")
            for j in range(3):
                f.plate(p - UP * (9.0 + 7.0 * j) * k, NEAR, UP, ((2.8 - 0.5 * j) * k, 2.4, 4.8 * k), "beam")
    for i in range(9):                                                    # the daylight, far above
        x = -84.0 + 21.0 * i
        for j in range(2 + (i * 5) % 3):
            f.plate(at(x, 104.0 - 9.6 * j, -6.0), NEAR, UP, (11.0 - 2.0 * j, 3.0, 7.6), "daylight")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NoShadow": (no_shadow, "Two hatchetfish with lamps along their bellies, under the last of the daylight.", "Exactly as bright as the sky, so there is nobody there. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
