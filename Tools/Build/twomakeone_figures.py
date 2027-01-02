#!/usr/bin/env python3
"""Two swans and one heart."""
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


def swan(f, x, y, g, k=1.0):
    """A swan afloat, its breast toward g (1 right, -1 left): a boat of a body with raised wings, and no neck yet."""
    for a, lo, hi in ((-40.0, 9.0, 17.0), (-34.0, 4.0, 22.0), (-28.0, 1.0, 28.0), (-22.0, 0.0, 32.0), (-16.0, 0.0, 34.0), (-10.0, 0.0, 34.0), (-4.0, 0.0, 32.0), (2.0, 0.0, 28.0), (8.0, 1.0, 24.0), (14.0, 3.0, 21.0)):
        f.plate(at(x + g * k * a, y + k * (lo + hi) / 2), NEAR, UP, (5.8 * k, 0.7 * (hi - lo) * k, (hi - lo) * k), "swan")
    for m in range(5):                                                   # the wing, long feathers sweeping up and back
        f.plate(at(x + g * k * (-19.0 - 3.0 * m), y + k * (13.0 + 6.6 * m), 14.6 * k), NEAR, W.unit(at(-g, 0.5)), (5.6 * k, 3.4, 34.0 * k), "wing")


def two_make_one():
    """Two swans courting on still water, breast to breast, their necks curving out, up and in again until the two bowed heads touch beak to beak, so that the dark between the necks is a heart."""
    f = Figure()
    Y = -44.0
    for g in (1.0, -1.0):                                                # g: which way this one faces
        swan(f, -46.0 * g, Y - 4.0, g, 1.0)
        neck = [at(g * a, Y + b) for a, b in ((-37.0, 6.0), (-26.0, 9.0), (-17.0, 17.0), (-15.0, 29.0), (-21.0, 43.0), (-31.0, 56.0), (-37.0, 70.0), (-34.0, 83.0), (-23.0, 91.0), (-11.0, 86.0), (-9.0, 78.0))]
        line = []
        for m in range(1, len(neck) - 1):                                # one smooth bend through the points
            a, b, c = (neck[m - 1] + neck[m]) / 2, neck[m], (neck[m] + neck[m + 1]) / 2
            line += [(1 - q) ** 2 * a + 2 * q * (1 - q) * b + q * q * c for q in (0.0, 0.25, 0.5, 0.75)]
        walk, here = 0.0, line[0]
        for m in range(1, len(line)):
            walk = float(np.linalg.norm(line[m] - here))
            if walk > 4.8 or m == len(line) - 1:
                f.plate((here + line[m]) / 2, NEAR, W.unit(line[m] - here), (12.0 - 4.4 * m / len(line), 11.0 - 3.0 * m / len(line), walk * 0.96), "neck")
                here = line[m]
        for m, w in enumerate((9.6, 9.0, 6.6)):
            f.plate(at(g * (-9.0 + 0.4 * m), Y + 79.0 - 4.6 * m), NEAR, UP, (w + 1.6, 9.0, 4.5), "head")
        for m, w in enumerate((5.0, 3.8)):
            f.plate(at(g * (-6.6 + 1.6 * m), Y + 65.6 - 4.6 * m), NEAR, W.unit(at(0.3 * g, -1.0)), (w, 5.0, 4.6), "beak")
        f.plate(at(g * -9.6, Y + 77.0, 5.8), NEAR, UP, (2.6, 2.2, 2.6), "eye")
    for i in range(16):
        f.plate(at(-97.5 + 13.0 * i, Y - 6.0 + 1.2 * math.sin(1.7 * i)), UP, RIGHT, (54.0, 3.4, 12.4), "water")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TwoMakeOne": (two_make_one, "Two swans breast to breast, their necks bent into a heart.", "Neither of them can see what they have drawn. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
