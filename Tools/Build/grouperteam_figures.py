#!/usr/bin/env python3
"""A moray going down a hole in a rock after a small fish, and a grouper waiting at the way out."""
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


def one_each_side(seed=0):
    """A grouper and a moray eel hunting together: a rock with a crooked tunnel cut in it and a small fish hiding at the
    bend; the moray has come over the top of the rock and is going down the shaft head first with its jaws open; the
    grouper, a heavy fish with a wide mouth and a row of spines, waits at the way out."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.96 * p + RIGHT * -2.0 + UP * -18.0, n, a, tuple(0.96 * v for v in s), part)
    fish = ((82, -2), (76, 8), (64, 18), (46, 27), (26, 30), (8, 27), (-8, 18), (-16, 14), (-34, 23), (-38, 14), (-36, 0), (-38, -12), (-33, -20), (-16, -8), (-4, -13), (14, -20), (36, -24), (56, -22), (72, -16), (80, -11), (62, -6))
    shape(f, fish, -56.0, -18.0, 0.78, "grouper", 7.0, 4.0, holes=((58, 11, 6.4),))
    f.plate(at(-10.8, -9.4, 5.0), NEAR, UP, (3.2, 3.2, 3.2), "eye")
    for m in range(8):
        f.plate(at(-46.0 + 5.8 * m, 7.6 - 0.05 * (m - 4) ** 2 * 3.0, 0.0), NEAR, W.unit(at(-0.35, 1.0)), (3.4, 3.0, 11.0), "spine")
    shape(f, ((0, 0), (-14, 7), (-20, 0), (-15, -9), (-4, -7)), -20.0, -24.0, 1.0, "side fin", 1.0, 3.8)
    chain(f, ((-52, -36, 0), (-58, -46, 0), (-64, -54, 0)), 9.0, 5.0, "belly fin", 4.0, step=5.0)
    low = ((22, -86), (18, -60), (22, -40), (34, -34), (56, -34), (74, -30), (79, -8), (80, 16), (74, 40), (80, 48), (92, 42), (94, 10), (94, -86))
    top = ((26, -10), (20, 10), (26, 32), (38, 44), (50, 44), (48, 26), (44, 8), (46, -10), (38, -14))
    shape(f, low, 0.0, 0.0, 1.0, "rock", 16.0, 5.0)
    shape(f, top, 0.0, 0.0, 1.0, "rock", 16.0, 4.8)
    B = ((-30, 54, 0), (-14, 66, 0), (6, 62, 0), (22, 58, 0), (40, 64, 0), (56, 66, 0), (64, 56, 0), (63, 40, 0), (64, 26, 0))
    chain(f, B[:-1], 6.0, 17.0, "moray", 11.0, step=4.0)
    shape(f, ((52, 40), (51, 26), (51, 8), (56, 1), (59, 18), (63, 22), (67, 16), (71, 0), (76, 8), (77, 26), (75, 40)), 0.0, 0.0, 1.0, "moray head", 5.0, 3.4, holes=((68, 30, 3.8),))
    chain(f, tuple((x, y + 9.0, 0) for x, y, _ in B[:5]), 3.0, 6.0, "frill", 3.0, step=5.4)
    for i, w in enumerate((5.0, 9.0, 10.0, 7.0)):
        f.plate(at(46.0 + 4.4 * i, -23.0, 0.0), NEAR, RIGHT, (w, 5.0, 4.0), "small fish")
    for g in (-1.0, 1.0):
        f.plate(at(65.0, -23.0 + 3.0 * g, 0.0), NEAR, W.unit(at(1.0, 0.8 * g)), (3.0, 3.0, 6.4), "small fish")
    for m in range(17):
        f.plate(at(-90.0 + 7.0 * m, -84.0 + 1.6 * math.sin(1.7 * m)), UP, RIGHT, (44.0, 5.0, 6.6), "sand")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneEachSide": (one_each_side, "A moray going down a hole in a rock after a small fish, and a grouper waiting at the way out.", "They shook heads on it first. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
