#!/usr/bin/env python3
"""Four ways to cool off: a dog panting, an elephant showering its back, a hippopotamus in the river and a big-eared fennec in the shade."""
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


def rim(f, pts, part, w=4.4, thick=6.0, z=0.0, step=5.6, closed=True):
    """Only the edge of a shape, so that what is inside shows."""
    P = list(pts) + ([pts[0]] if closed else [])
    chain(f, [(x, y, z) for x, y in P], w, w, part, thick, step=step)




def too_hot_today(seed=0):
    """Four ways to cool off, two above two: a dog sat panting with its tongue hanging right out; an elephant throwing water
    over its own back; a hippopotamus sunk in the river, only the top of it showing; and a fennec fox with ears bigger than
    its face, sitting in the shade under a palm."""
    f = Figure()
    # dog
    ox, oy = -60.0, 46.0
    shape(f, ((-22, -26), (-24, -8), (-14, 10), (0, 24), (12, 22), (14, 4), (10, -26)), ox, oy, 1.0, "dog", 7.0, 3.7)
    shape(f, ((-12, -6), (-13, 7), (-4, 14), (6, 9), (22, 5), (22, 0), (6, -1), (-2, -9)), ox + 10, oy + 34, 1.0, "head", 7.0, 3.0, holes=((0, 5, 2.4),))
    chain(f, ((ox + 8, oy + 27, 0), (ox + 20, oy + 24, 0), (ox + 27, oy + 25, 0)), 4.0, 3.4, "lower jaw", 6.0, step=4.6)
    chain(f, ((ox + 20, oy + 28, 5), (ox + 29, oy + 25, 6), (ox + 32, oy + 16, 6), (ox + 32, oy + 4, 6)), 6.0, 8.0, "tongue", 3.0, step=4.4)
    chain(f, ((ox + 1, oy + 46, 6), (ox - 10, oy + 40, 8), (ox - 11, oy + 26, 8)), 7.0, 6.0, "ear", 3.4, step=4.8)
    for x in (5, 14):
        bar(f, at(ox + x, oy + 2, 4), at(ox + x + 2, oy - 28, 4), 5.4, 5.0, "front leg", 5.2)
    chain(f, ((ox - 22, oy - 26, 0), (ox - 38, oy - 26, 0), (ox - 47, oy - 16, 0)), 5.4, 4.0, "tail", 4.0, step=5.0)
    # elephant
    ox, oy = 62.0, 44.0
    shape(f, ((-30, -10), (-33, 10), (-20, 24), (2, 25), (16, 16), (16, -10)), ox, oy, 1.0, "elephant", 8.0, 3.9)
    shape(f, ((-10, -10), (-12, 6), (-3, 15), (8, 12), (11, 0), (4, -10)), ox + 22, oy + 15, 1.0, "head", 13.0, 3.1, holes=((5, 3, 2.2),))
    shape(f, ((-9, -12), (-12, 4), (-4, 13), (6, 9), (6, -6), (0, -15)), ox + 9, oy + 12, 1.0, "ear", 20.0, 3.4)
    chain(f, ((ox + 33, oy + 14, 4), (ox + 44, oy + 20, 5), (ox + 46, oy + 36, 6), (ox + 36, oy + 48, 6), (ox + 22, oy + 49, 6)), 6.0, 3.8, "trunk", 5.0, step=5.0)
    for x in (-25, -14, 4, 13):
        bar(f, at(ox + x, oy - 12), at(ox + x, oy - 33), 7.4, 8.0, "leg", 5.6)
    chain(f, ((ox - 34, oy + 10, 0), (ox - 41, oy - 2, 0), (ox - 41, oy - 14, 0)), 2.8, 2.6, "tail", 3.0, step=5.0)
    for d in (2.75, 3.1, 3.45):
        for k in range(5):
            r = 9 + 8.6 * k
            f.plate(at(ox + 20 + r * math.cos(d), oy + 50 + r * math.sin(d) - 0.0068 * r * r), NEAR, at(math.cos(d), math.sin(d) - 0.0136 * r), (2.8, 3.4, 5.0), "water")
    # hippo
    ox, oy = -60.0, -72.0
    shape(f, ((-44, 0), (-36, 13), (-18, 17), (-2, 12), (4, 0)), ox, oy, 1.0, "hippopotamus's back", 9.0, 3.7)
    shape(f, ((-14, -2), (-13, 10), (-5, 16), (4, 11), (16, 9), (27, 13), (33, 6), (32, -3)), ox + 16, oy, 1.0, "head", 11.0, 3.1, holes=((-2, 9, 2.4),))
    for x in (5, 14):
        orb(f, ox + x, oy + 20, 3.0, 4.0, "ear")
    orb(f, ox + 43, oy + 15, 2.0, 3.4, "nostril")
    for r in range(4):
        for k in range(11):
            f.plate(at(ox - 52 + 10.0 * k + 5 * (r % 2), oy - 7 - 8.0 * r + 1.4 * (-1) ** k), NEAR, RIGHT, (3.2, 12.0, 8.6), "river")
    # fennec under a palm
    ox, oy = 62.0, -78.0
    chain(f, ((ox + 38, oy - 28, 0), (ox + 40, oy + 0, 0), (ox + 32, oy + 26, 0), (ox + 20, oy + 46, 0)), 7.0, 5.4, "palm trunk", 6.0, step=5.8)
    for d, L in ((0.15, 34), (0.9, 26), (2.2, 28), (2.85, 38), (3.4, 40), (-0.5, 28)):
        pts = [(ox + 20 + L * t * math.cos(d), oy + 48 + L * t * math.sin(d) - 13 * t * t, 0) for t in (0.12, 0.45, 0.75, 1.0)]
        chain(f, pts, 6.4, 3.6, "palm leaf", 3.4, step=5.4)
    shape(f, ((-14, -24), (-15, -8), (-8, 6), (4, 6), (10, -8), (9, -24)), ox - 18, oy, 1.0, "fennec", 6.0, 3.4)
    shape(f, ((-11, 0), (-20, 25), (-6, 14), (0, 9), (6, 14), (20, 25), (11, 0), (4, -9), (-4, -9)), ox - 16, oy + 13, 1.0, "fennec's face and ears", 12.0, 2.9, holes=((-4.4, 1, 2.2), (4.4, 1, 2.2)))
    shape(f, ((0, -6), (12, -7), (24, 0), (32, 2), (22, 8), (8, 4)), ox - 10, oy - 18, 1.0, "bushy tail", 10.0, 3.2)
    bar(f, at(ox - 46, oy - 30), at(ox + 50, oy - 30), 4.6, 12.0, "sand", 7.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TooHotToday": (too_hot_today, "Four ways to cool off: a dog panting, an elephant showering its back, a hippopotamus in the river and a big-eared fennec in the shade.", "Shade, water, ears or tongue. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
