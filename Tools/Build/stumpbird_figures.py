#!/usr/bin/env python3
"""A potoo on its stump."""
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


def stump_with_an_owner():
    """A potoo by day and by night on the same dead stump: at the left, by day, the bird is the top of the stump, stretched up thin and straight in one line with it, bill to the sky, eye shut to a slit, tail laid down the wood; at the right, at night, the same stump under a thin moon with the bird sitting up on it wide awake, a broad flat head with two huge round eyes and a mouth as wide as the head, its tail hanging down the wood, and a moth coming in."""
    f = Figure()
    G = -100.0
    def stump(x, top):
        n = int((top - G) / 6.4)
        for m in range(n):
            w = 24.0 - 5.0 * m / n + 2.4 * math.sin(2.1 * m)
            f.plate(at(x + 1.4 * math.sin(1.3 * m), G + 3.2 + 6.4 * m), NEAR, UP, (w, 0.8 * w, 6.1), "stump")
        for s, h in ((-1.0, 0.45), (1.0, 0.25)):                         # a snapped twig on each side
            y = G + h * (top - G)
            for m in range(3):
                f.plate(at(x + s * (15.0 + 5.4 * m), y + 4.0 * m), NEAR, W.unit(at(s, 0.75)), (6.0 - m, 6.0 - m, 6.2), "stump")
        for s in (-1.0, 0.0, 1.0):
            f.plate(at(x + 15.0 * s, G - 1.0), NEAR, UP, (12.0, 14.0, 9.0), "stump")
    X = -46.0
    stump(X, 2.0)
    for m, w in enumerate((19.0, 20.0, 21.0, 21.0, 20.0, 18.0, 16.0, 15.0, 15.0, 13.0, 9.0, 6.0, 4.0)):   # by day
        f.plate(at(X + 0.7 * m, 6.0 + 6.4 * m), NEAR, W.unit(at(0.1, 1.0)), (w, 0.8 * w, 6.0), "potoo")
    for m in range(6):                                                   # tail down the wood
        f.plate(at(X + 2.0, 0.0 - 6.2 * m, 14.0), NEAR, UP, (9.0 - 0.8 * m, 4.0, 5.8), "tail")
    f.plate(at(X + 9.0, 58.0, 8.0), NEAR, W.unit(at(1.0, 0.7)), (2.6, 3.0, 9.0), "slit")
    for g in (-1.0, 1.0):
        for m in range(5):
            f.plate(at(X + 0.7 * m + g * 12.0, 8.0 + 6.4 * m), NEAR, W.unit(at(0.05, 1.0)), (4.0, 10.0, 6.0), "wing")
    X = 44.0
    stump(X, -34.0)
    for m, w in enumerate((14.0, 21.0, 26.0, 29.0, 31.0, 33.0, 34.0)):   # by night
        f.plate(at(X, -30.0 + 6.0 * m), NEAR, UP, (w, 0.66 * w, 5.7), "potoo")
    shape(f, ((-15.0, -14.0), (-27.0, -7.0), (-34.0, 5.0), (-34.0, 17.0), (-25.0, 27.0), (-9.0, 29.0), (0.0, 26.0), (9.0, 29.0), (25.0, 27.0), (34.0, 17.0), (34.0, 5.0), (27.0, -7.0), (15.0, -14.0)), X, 28.0, 1.0, "head", 5.0, 5.2, holes=((-17.0, 11.0, 13.0), (17.0, 11.0, 13.0)))
    for a, b in (((-29.0, 27.0), (-12.0, 19.0)), ((-12.0, 19.0), (12.0, 19.0)), ((12.0, 19.0), (29.0, 27.0))):   # the wide mouth
        bar(f, at(X + a[0], a[1] - 2.0, 13.0), at(X + b[0], b[1] - 2.0, 13.0), 3.6, 4.0, "mouth", 5.0)
    f.plate(at(X, 24.0, 15.0), NEAR, UP, (7.0, 7.0, 9.0), "bill")
    for g in (-1.0, 1.0):
        for m, w in enumerate((9.0, 15.0, 17.0, 15.0, 9.0)):                   # great round eyes, each in its dark socket
            f.plate(at(X + 17.0 * g, 39.0 + 3.5 * (m - 2.0), 5.0), NEAR, UP, (w, 6.0, 3.3), "eye")
        f.plate(at(X + 17.0 * g, 39.0, 14.0), NEAR, UP, (6.0, 5.0, 6.0), "pupil")
        f.plate(at(X + 6.0 * g, -37.0, 13.0), NEAR, UP, (6.0, 5.0, 7.0), "toe")
        for m in range(6):
            f.plate(at(X + g * (18.0 - 1.6 * m), 1.0 - 6.4 * m, 3.0), NEAR, W.unit(at(-0.25 * g, -1.0)), (6.0, 14.0, 6.2), "wing")
        f.plate(at(X + 17.0 * g, 39.0, 14.0), NEAR, UP, (6.0, 5.0, 6.0), "pupil")
        f.plate(at(X + 6.0 * g, -37.0, 13.0), NEAR, UP, (6.0, 5.0, 7.0), "toe")
    for m in range(6):                                                   # tail down the wood
        f.plate(at(X, -46.0 - 6.2 * m, 14.0), NEAR, UP, (12.0 - 0.8 * m, 4.0, 5.8), "tail")
    for a in range(9):                                                   # a thin moon
        q = math.radians(120.0 + 20.0 * a)
        f.plate(at(6.0 + 14.0 * math.cos(q), 88.0 + 14.0 * math.sin(q)), NEAR, W.unit(at(-math.sin(q), math.cos(q))), (6.6 - 0.32 * (a - 4) ** 2, 5.0, 4.8), "moon")
    for m, w in enumerate((5.0, 6.0, 5.0, 4.0)):                         # the moth
        f.plate(at(62.0, 82.0 - 4.4 * m), NEAR, UP, (w, w, 4.2), "moth")
    for g in (-1.0, 1.0):
        for m, h in enumerate((8.0, 14.0, 16.0, 11.0)):
            f.plate(at(62.0 + g * (5.4 + 4.6 * m), 79.0 + 1.6 * m), NEAR, UP, (4.3, 3.0, h), "moth wing")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "StumpWithAnOwner": (stump_with_an_owner, "A potoo passing as a dead stump by day, and wide awake on it at night.", "By day the stump is a little taller than it should be. By night it has opinions about moths. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
