#!/usr/bin/env python3
"""A mimic octopus."""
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


def whole_cast_of_one():
    """A mimic octopus and what it plays: at the top the octopus as itself, a round bag of a head with two raised eyes and arms curling out to both sides; under it at the left it lies flat with all its arms swept back together into one leaf, and at the right is the flounder it is being, an oval with a fringe all round, two eyes and a tail; below at the left it has gone down a hole with two banded arms stretched out opposite ways, and at the right is the banded sea snake it is being, in loose curves with a flat paddle of a tail."""
    f = Figure()
    def eyes(x, y, d, z=8.0, r=5.0):
        for g in (-1.0, 1.0):
            f.plate(at(x + d * g, y, z), NEAR, UP, (r, 5.0, r), "eye")
    X, Y = 0.0, 78.0                                                     # itself
    for m, w in enumerate((16.0, 22.0, 28.0, 32.0, 32.0, 27.0, 17.0)):
        f.plate(at(X, Y + 6.0 * m - 2.0), NEAR, UP, (w, 20.0, 5.7), "octopus")
    eyes(X, Y + 7.0, 11.0, 13.4, 7.0)
    for g in (-1.0, 1.0):
        for k, pts in enumerate((((7.0, 0.0), (26.0, -4.0), (44.0, 6.0), (56.0, 2.0), (58.0, 14.0)), ((7.0, -4.0), (24.0, -14.0), (42.0, -12.0), (52.0, -20.0), (62.0, -14.0)), ((5.0, -6.0), (14.0, -22.0), (28.0, -28.0), (38.0, -24.0)))):
            chain(f, [(X + g * a, Y + b) for a, b in pts], 7.4, 3.0, "arm", 7.0, step=6.6, z=3.0 - 3.0 * k)
    Y1 = 10.0
    for m, w in enumerate((12.0, 20.0, 25.0, 27.0)):                     # playing flat, heading left
        f.plate(at(-84.0 + 6.4 * m, Y1), NEAR, UP, (6.0, 9.0, w), "octopus")
    for b in (-5.0, 5.0):
        f.plate(at(-76.0, Y1 + b, 7.0), NEAR, UP, (5.0, 5.0, 5.0), "eye")
    for k in range(5):
        b = -2.0 + k
        chain(f, ((-60.0, Y1 + 5.4 * b), (-44.0, Y1 + 5.8 * b), (-28.0, Y1 + 2.6 * b), (-20.0, Y1 + 1.6 * b)), 5.0, 3.0, "arm", 5.0, step=6.6)
    for m, w in enumerate((13.0, 23.0, 30.0, 34.0, 35.0, 33.0, 28.0, 20.0, 11.0)):    # the flounder
        f.plate(at(26.0 + 6.4 * m, Y1), NEAR, UP, (6.0, 8.0, w), "fish")
        for g in (-1.0, 1.0):
            if 0 < m < 8:
                f.plate(at(26.0 + 6.4 * m, Y1 + g * (0.5 * w + 5.0)), NEAR, W.unit(at(0.35, g)), (4.4, 3.0, 7.0), "fringe")
    for b in (-4.0, 6.0):
        f.plate(at(36.0, Y1 + b, 6.0), NEAR, UP, (5.0, 5.0, 5.0), "eye")
    for b in (-1.0, 0.0, 1.0):
        f.plate(at(88.0, Y1 + 5.4 * b), NEAR, W.unit(at(1.0, 0.3 * b)), (5.0, 3.6, 12.0), "tail")
    Y2 = -62.0
    def banded(pts, w, part, z=0.0):
        L = [math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(pts, pts[1:])]
        i, s = 0, 0.0
        n = round(sum(L) / 6.0)
        for m in range(n):
            t = (m + 0.5) * sum(L) / n
            j, u = 0, t
            while u > L[j] and j < len(L) - 1:
                u -= L[j]
                j += 1
            p, q = pts[j], pts[j + 1]
            d = at((q[0] - p[0]) / L[j], (q[1] - p[1]) / L[j])
            a = u / L[j]
            f.plate(at(p[0] + (q[0] - p[0]) * a, p[1] + (q[1] - p[1]) * a, z), NEAR, d, (w if m % 2 else 0.55 * w, w if m % 2 else 0.55 * w, 5.4), part)
    banded(((-62.0, Y2), (-74.0, Y2 + 10.0), (-84.0, Y2 + 4.0), (-96.0, Y2 + 14.0)), 9.0, "arm")
    banded(((-42.0, Y2), (-30.0, Y2 + 10.0), (-20.0, Y2 + 2.0), (-8.0, Y2 + 12.0)), 9.0, "arm")
    for m, w in enumerate((22.0, 20.0, 14.0)):
        f.plate(at(-52.0, Y2 - 2.0 + 5.4 * m), NEAR, UP, (w, 14.0, 5.0), "octopus")
    eyes(-52.0, Y2 + 11.0, 7.0, 8.0, 5.4)
    for m in range(9):
        a = TAU * m / 9
        f.plate(at(-52.0 + 24.0 * math.cos(a), Y2 - 12.0, 14.0 * math.sin(a)), UP, W.unit(at(-math.sin(a), 0.0, 0.6 * math.cos(a))), (8.0, 7.0, 14.0), "sand")
    banded(((26.0, Y2 + 4.0), (38.0, Y2 + 12.0), (50.0, Y2 + 2.0), (60.0, Y2 - 10.0), (72.0, Y2 - 6.0), (84.0, Y2 + 6.0)), 11.0, "snake")
    for m, w in enumerate((12.0, 14.0, 10.0)):
        f.plate(at(22.0 - 5.4 * m, Y2 + 1.0 - 2.0 * m), NEAR, UP, (5.0, 11.0, w), "snake")
    f.plate(at(18.0, Y2 + 3.0, 7.0), NEAR, UP, (4.0, 3.0, 4.0), "eye")
    for m, w in enumerate((13.0, 16.0, 11.0)):
        f.plate(at(88.0 + 4.6 * m, Y2 + 11.0 + 4.0 * m), NEAR, W.unit(at(1.0, 0.8)), (w, 4.0, 5.6), "paddle")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WholeCastOfOne": (whole_cast_of_one, "A mimic octopus as itself, as a flounder and as a sea snake, each beside the real one.", "It has read for every part except the oyster. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
