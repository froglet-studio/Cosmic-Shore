#!/usr/bin/env python3
"""Four fish by their tails: a tuna's crescent, a shark's lopsided one, a trout's broad brush and an eel that has only a point."""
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




def steers_from_the_back(seed=0):
    """Four fish by their tails, two above two: a tuna with a stiff thin crescent, built to go far and fast; a shark with
    the upper half much the longer; a trout with a broad square brush, for the quick start; and an eel whose tail simply
    runs to a point."""
    f = Figure()

    def fins(pts, ox, oy, part):
        shape(f, pts, ox, oy, 1.0, part, 2.0, 3.2)
    # tuna, facing left
    ox, oy = -58.0, 48.0
    shape(f, ((-50, 0), (-36, 13), (-12, 19), (10, 14), (30, 3), (30, -3), (10, -13), (-12, -18), (-36, -12)), ox, oy, 1.0, "tuna", 1.0, 3.7, holes=((-29, 4, 3.6),))
    fins(((30, 2), (38, 16), (50, 36), (46, 14), (40, 0), (46, -14), (50, -36), (38, -16), (30, -2)), ox, oy, "thin crescent tail")
    fins(((-10, 19), (2, 34), (2, 17)), ox, oy, "back fin")
    for x in (10, 16, 22):
        for s in (-1.0, 1.0):
            f.plate(at(ox + x, oy + s * (17 - 0.55 * (x - 4))), NEAR, UP, (2.6, 2.6, 4.2), "finlet")
    # shark, facing left
    ox, oy = 60.0, 48.0
    shape(f, ((-50, 2), (-34, 11), (-8, 13), (14, 9), (32, 4), (32, -1), (12, -7), (-10, -12), (-32, -10)), ox, oy, 1.0, "shark", 1.0, 3.6, holes=((-28, 3, 3.4),))
    fins(((-10, 13), (4, 34), (8, 11)), ox, oy, "back fin")
    fins(((31, 3), (42, 20), (60, 42), (52, 18), (44, 2), (44, -16), (34, -2)), ox, oy, "tail with a long upper half")
    fins(((-16, -11), (0, -30), (-2, -11)), ox, oy, "side fin")
    # trout, facing left
    ox, oy = -58.0, -64.0
    shape(f, ((-48, 1), (-34, 13), (-10, 18), (14, 13), (28, 8), (28, -8), (14, -12), (-10, -17), (-34, -12)), ox, oy, 1.0, "trout", 1.0, 3.7, holes=((-28, 5, 3.6),))
    fins(((28, 8), (48, 24), (50, 0), (48, -24), (28, -8)), ox, oy, "broad square tail")
    fins(((-10, 18), (-6, 31), (8, 28), (10, 14)), ox, oy, "back fin")
    fins(((-14, -16), (-6, -28), (2, -16)), ox, oy, "belly fin")
    # eel
    ox, oy = 68.0, -64.0
    pts = [(ox - 46 + 98 * t, oy + 14 * math.sin(TAU * 1.15 * t + 0.4), 0) for t in [i / 16.0 for i in range(17)]]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        w = 15.0 - 12.0 * (i / 15.0) ** 1.4
        A, B = at(*a), at(*b)
        u = (B - A) / np.linalg.norm(B - A)
        for s in (-1.0, 1.0):
            f.plate((A + B) / 2 + np.cross(u, NEAR) * s * w * 0.27, NEAR, u, (w * 0.5, 7.0, np.linalg.norm(B - A) * 0.94), "eel")
    for i in range(5, 15):
        q = at(*pts[i])
        w = 15.0 - 12.0 * (i / 15.0) ** 1.4
        f.plate(q + UP * (w * 0.5 + 3.4), NEAR, RIGHT, (3.0, 2.6, 5.6), "low fin all along its back")
    shape(f, ((6, 8), (-4, 9), (-18, 4), (-18, -1), (-4, -7), (6, -8)), pts[0][0], pts[0][1], 1.0, "eel's head", 1.0, 2.7, holes=((-6, 3, 2.4),))
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SteersFromTheBack": (steers_from_the_back, "Four fish by their tails: a tuna's crescent, a shark's lopsided one, a trout's broad brush and an eel that has only a point.", "You can tell a fish by the way it leaves. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
