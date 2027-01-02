#!/usr/bin/env python3
"""A small finch standing on a booby's back, pecking for its blood."""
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


def hardly_feels_it(seed=0):
    """A vampire finch at its meal: a booby sitting side on on a rock, long pointed bill, thick neck, folded wing; and
    on its back a small round finch on two thin legs, head down, pecking among the quills; a second finch waits its
    turn on the rock."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.86 * p + RIGHT * 6.0 + UP * 2.0, n, a, tuple(0.86 * v for v in s), part)
    booby = ((-46, 66), (-36, 76), (-22, 76), (-12, 66), (-8, 50), (2, 36), (20, 28), (42, 18), (64, 2), (92, -14), (90, -20), (66, -16), (48, -26), (28, -40), (4, -46), (-18, -40), (-30, -22), (-32, 0), (-28, 22), (-28, 42), (-34, 56))
    shape(f, booby, 0.0, 8.0, 1.0, "booby", 11.0, 4.2, holes=((-29, 66, 4.6),))
    f.plate(at(-29.0, 74.0, 6.0), NEAR, UP, (3.4, 3.4, 3.4), "eye")
    shape(f, ((-40, 60), (-88, 48), (-89, 52), (-58, 64), (-42, 74)), 0.0, 8.0, 1.0, "bill", 4.0, 3.6)
    for j in range(4):
        chain(f, ((-8 + 5 * j, 14 - 8 * j, 15), (26 + 5 * j, 8 - 9 * j, 16), (58 + 6 * j, -4 - 5 * j, 10)), 6.0, 4.0, "wing", 3.4, step=6.4)
    for x in (-4.0, 14.0):
        chain(f, ((x, -36, 9), (x - 4, -50, 11)), 5.0, 5.0, "leg", 5.0, step=5.0)
        for g in (-0.5, 0.0, 0.5):
            f.plate(at(x - 11.0, -54.0, 11.0 + 9.0 * g), UP, W.unit(at(-1.0, 0.0, g)), (6.0, 3.0, 15.0), "web foot")
    finch = ((-25, 8), (-15, 16), (-6, 20), (4, 17), (10, 9), (20, 3), (40, -4), (39, -10), (22, -11), (8, -17), (-4, -15), (-11, -7), (-13, 2))
    def bird(X, Y, k, g, a, z):
        c, s = math.cos(a), math.sin(a)
        shape(f, tuple((k * (x * c - y * s), k * (x * s + y * c)) for x, y in finch), X, Y, 1.0, "finch", 5.0, 3.2, ((k * (-7 * c - 10 * s), k * (-7 * s + 10 * c), 3.6),), g)
    for X, Y, k, g, a, foot in ((44.0, 58.0, 1.15, 1.0, 0.62, 31.0), (-60.0, -33.0, 0.85, -1.0, 0.0, -56.0)):
        bird(X, Y, k, g, a, 0.0)
        for q in (-3.0, 6.0):
            chain(f, ((X + g * q, Y - 13.0 * k, 3.0), (X + g * (q + 3.0), 0.5 * (Y - 13.0 * k + foot), 3.0), (X + g * q, foot, 3.0)), 3.2, 3.0, "finch leg", 3.0, step=5.0)
        d = at(math.cos(a), math.sin(a)) if g > 0 else at(-1.0, 0.0)
        e = at(-math.sin(a), math.cos(a))
        f.plate(at(X, Y) + d * -7.0 * k + e * 10.0 * k + NEAR * 3.0, NEAR, UP, (2.6, 3.0, 2.6), "eye")
    for m in range(25):
        h = 14.0 + 5.0 * math.sin(1.3 * m) + 4.0 * math.sin(0.6 * m)
        f.plate(at(-94.0 + 7.6 * m, -58.0 - 0.5 * h, 4.0 * math.sin(2.0 * m)), NEAR, UP, (7.0, 46.0, h), "rock")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HardlyFeelsIt": (hardly_feels_it, "A small finch standing on a booby's back, pecking for its blood.", "There is no water on the island. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
