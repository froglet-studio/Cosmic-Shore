#!/usr/bin/env python3
"""A wasp and a hoverfly."""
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


def one_of_them_stings():
    """A wasp and the hoverfly that copies it, side by side, seen from above, heads up, both with the same striped oval tail: the wasp at the left with a thread of a waist, four long narrow wings, long elbowed feelers, a small face and a sting; the hoverfly at the right with no waist, only two wings, two stubs for feelers and a head that is nearly all eyes."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.94 * p + UP * 26.0, n, a, tuple(0.94 * v for v in s), part)
    def tail(x, y, sting):
        for m, w in enumerate((18.0, 27.0, 31.0, 30.0, 26.0, 20.0, 12.0)):
            f.plate(at(x, y - 8.4 * m), NEAR, UP, (w, 15.0, 5.6), "stripe")
            if m < 6:
                f.plate(at(x, y - 8.4 * m - 4.2), NEAR, UP, (w - 9.0, 9.0, 2.4), "band")
        if sting:
            for m in range(2):
                f.plate(at(x, y - 57.0 - 7.0 * m), NEAR, UP, (4.0 - 1.4 * m, 4.0, 6.6), "sting")
    def wing(x, y, ang, L, w0, g):
        u = at(g * math.cos(math.radians(ang)), math.sin(math.radians(ang)))
        n = round(L / 8.0)
        for m in range(n):
            t = (m + 0.5) / n
            w = w0 * math.sin(math.pi * (0.12 + 0.76 * t)) ** 0.7
            f.plate(at(x, y, 7.0) + u * (L * t), NEAR, u, (w, 2.6, L / n * 0.95), "wing")
    def legs(x, y):
        for g in (-1.0, 1.0):
            for a, b, c, d in ((20.0, 14.0, 26.0, 30.0), (24.0, -2.0, 34.0, -6.0), (18.0, -16.0, 27.0, -38.0)):
                chain(f, ((x + 9.0 * g, y), (x + a * g, y + b), (x + c * g, y + d)), 3.0, 2.6, "leg", 3.0, step=7.0, z=-6.0)
    A = -53.0                                                            # the wasp
    for m, w in enumerate((14.0, 21.0, 23.0, 20.0, 13.0)):
        f.plate(at(A, 32.0 - 6.4 * m), NEAR, UP, (w, 17.0, 6.0), "wasp")
    for m in range(2):
        f.plate(at(A, 0.6 - 6.6 * m), NEAR, UP, (4.6, 4.6, 6.2), "waist")
    tail(A, -16.0, True)
    for m, w in enumerate((18.0, 21.0, 15.0)):
        f.plate(at(A, 42.0 + 5.4 * m), NEAR, UP, (w, 13.0, 5.0), "head")
    for g in (-1.0, 1.0):
        chain(f, ((A + 5.0 * g, 58.0), (A + 9.0 * g, 70.0), (A + 20.0 * g, 80.0), (A + 24.0 * g, 94.0)), 3.4, 3.0, "feeler", 3.0, step=6.0, z=2.0)
        wing(A + 9.0 * g, 24.0, -22.0, 48.0, 11.0, g)
        wing(A + 8.0 * g, 14.0, -52.0, 36.0, 9.0, g)
    legs(A, 20.0)
    B = 53.0                                                             # the hoverfly
    for m, w in enumerate((20.0, 26.0, 27.0, 25.0, 19.0)):
        f.plate(at(B, 26.0 - 6.4 * m), NEAR, UP, (w, 18.0, 6.0), "fly")
    tail(B, -8.0, False)
    for g in (-1.0, 1.0):
        for m, w in enumerate((10.0, 14.0, 14.0, 10.0)):
            f.plate(at(B + g * (3.0 + 0.5 * w), 33.6 + 5.4 * m), NEAR, UP, (w, 15.0, 5.0), "eye")
        f.plate(at(B + 3.4 * g, 58.0), NEAR, W.unit(at(0.3 * g, 1.0)), (3.0, 3.0, 6.0), "stub")
        wing(B + 11.0 * g, 18.0, -18.0, 52.0, 19.0, g)
    legs(B, 14.0)
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneOfThemStings": (one_of_them_stings, "A wasp beside the hoverfly that copies it.", "Count the wings before you scream. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
