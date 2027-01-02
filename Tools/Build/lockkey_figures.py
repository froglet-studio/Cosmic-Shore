#!/usr/bin/env python3
"""An enzyme at work: the one piece that fits its notch goes in whole and comes out as two."""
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




def only_one_fits(seed=0):
    """How the body takes things apart: the same big lump three times from left to right, each with one notch in its top
    of an exact shape. Over the first comes a piece that fits the notch; in the second the piece sits in it; from the
    third the two halves of the piece are leaving, up and apart. Beside the first a piece of the wrong shape turns
    away."""
    f = Figure()
    def lump(x, y):
        a = [(-31, 8), (-30, -8), (-21, -23), (-4, -29), (14, -27), (27, -15), (31, 2), (28, 16), (18, 20), (13, 20), (13, 6), (4, 6), (0, -4), (-4, 6), (-13, 6), (-13, 20), (-22, 20)]
        shape(f, a, x, y, 0.92, "enzyme", 8.0, 3.9)
    def piece(x, y, a, part, half=0):
        """What fits: a block with a tooth below, in two halves."""
        c, s = math.cos(a), math.sin(a)
        for g in ((-1.0, 1.0) if not half else (half,)):
            for u, v, w, h in ((5.4, 11.0, 9.0, 9.6), (5.4, 21.0, 9.0, 8.6), (2.4, 2.6, 3.8, 6.0)):
                p = (0.92 * g * u, 0.92 * v)
                for z in (-5.0, 5.0):
                    f.plate(at(x + p[0] * c - p[1] * s, y + p[0] * s + p[1] * c, z), NEAR, at(-s, c), (w * 0.86, 4.0, h * 0.86), part)
    X = 63.0
    for k in (-1, 0, 1):
        lump(X * k, -26.0 - (4.0 if k == 0 else 0.0))
    piece(-X, 20.0, 0.0, "fits")
    arrow(f, (-X - 18.0, 40.0), (-X - 18.0, 12.0), 4.4, "arrow")
    piece(0.0, -29.4, 0.0, "fits")
    for g in (-1, 1):
        piece(X + 13.0 * g, 26.0 + 2.0 * g, -0.5 * g, "half", g)
        arrow(f, (X + 23.0 * g, 48.0), (X + 33.0 * g, 68.0), 4.0, "arrow")
    orb(f, -X + 18.0, 74.0, 0.0, 11.0, "does not fit")                    # the wrong one: a plain ball
    for x in (-X / 2, X / 2):
        arrow(f, (x - 7.0, -70.0), (x + 9.0, -70.0), 4.4, "then")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OnlyOneFits": (only_one_fits, "An enzyme at work: the one piece that fits its notch goes in whole and comes out as two.", "Same lock, a thousand keys a second. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
