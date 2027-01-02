#!/usr/bin/env python3
"""A net-casting spider holding its net open over an ant."""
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


def throws_the_whole_net(seed=0):
    """A net-casting spider about to strike: a long thin spider seen from in front, hanging head down from silk
    stretched under a twig, two huge round eyes; its four hind legs hold the silk, its four front legs hold a small
    square net stretched between them; under the net an ant walks along the ground."""
    f = Figure()
    chain(f, ((-94, 92, 0), (-40, 100, 0), (20, 96, 0), (94, 102, 0)), 8.0, 7.0, "twig", 7.0, step=7.0)
    for x, y in ((-60.0, 88.0), (66.0, 90.0)):
        f.plate(at(x, y), NEAR, W.unit(at(0.3, -1.0)), (9.0, 2.4, 20.0), "leaf")
    for i in range(12):                                                   # belly above, long and thin, then chest and head
        f.plate(at(0.0, 84.0 - 3.9 * i), NEAR, UP, (6.0 + 6.0 * math.sin(math.pi * (i + 0.7) / 12.6), 9.0, 3.6), "belly")
    for i, w in enumerate((8.0, 13.0, 15.0, 14.0)):
        f.plate(at(0.0, 35.0 - 3.9 * i), NEAR, UP, (w, 9.0, 3.6), "chest")
    for g in (-1.0, 1.0):
        for i in range(9):
            a = TAU * i / 9
            f.plate(at(7.4 * g + 5.0 * math.cos(a), 17.0 + 5.0 * math.sin(a), 6.0), NEAR, W.unit(at(-math.sin(a), math.cos(a))), (2.6, 4.0, 3.4), "eye")
        f.plate(at(7.4 * g, 17.0, 7.0), NEAR, UP, (3.4, 4.0, 3.4), "eye")
        for (x0, y0), (x1, y1), (x2, y2) in (((5, 34), (38, 62), (30, 97)), ((6, 31), (58, 50), (74, 97)), ((7, 27), (44, 22), (40, -22)), ((6, 23), (62, 4), (40, -62))):
            bar(f, at(g * x0, y0, 2.0), at(g * x1, y1, 8.0), 3.8, 3.8, "leg", 6.0)
            bar(f, at(g * x1, y1, 8.0), at(g * x2, y2, 8.0), 3.0, 3.0, "leg", 6.0)
    for i in range(8):                                                    # the net
        q = -38.0 + 76.0 * i / 7
        sag = 4.0 * (1.0 - (q / 38.0) ** 2)
        chain(f, ((q, -22 - sag, 8), (0.9 * q, -42, 8 + sag), (q, -62 + sag, 8)), 2.4, 2.4, "net", 2.4, step=5.6)
    for j in range(5):
        y = -22.0 - 10.0 * j
        w = 38.0 - 3.0 * (1.0 - abs(j - 2) / 2.0)
        chain(f, ((-w, y, 8), (0, y + 3.0 * (j - 2) * 0.6, 8), (w, y, 8)), 2.4, 2.4, "net", 2.4, step=5.6)
    X, Y = 4.0, -90.0                                                     # the ant
    for x, w in ((-27.0, 7.0), (-23.0, 13.0), (-19.0, 15.0), (-15.0, 12.0), (-11.0, 6.0), (-5.0, 6.0), (-1.0, 8.0), (3.0, 7.0), (8.0, 9.0), (12.0, 12.0), (16.0, 9.0)):
        f.plate(at(X + x, Y, 8.0), NEAR, RIGHT, (w, w * 0.8, 3.6), "ant")
    for x, dx in ((-3.0, -14.0), (0.0, 2.0), (4.0, 15.0)):
        for g in (-1.0, 1.0):
            chain(f, ((X + x, Y - 2, 8 + 4 * g), (X + x + 0.6 * dx, Y + 5, 8 + 13 * g), (X + x + dx, Y - 14, 8 + 18 * g)), 2.6, 2.4, "ant leg", 2.6, step=5.0)
    for g in (-1.0, 1.0):
        chain(f, ((X + 17, Y + 4, 8 + 2 * g), (X + 24, Y + 12, 8 + 5 * g), (X + 32, Y + 7, 8 + 7 * g)), 2.0, 2.0, "feeler", 2.0, step=4.6)
    for m in range(25):
        f.plate(at(-90.0 + 7.5 * m, -107.0 + 1.6 * math.sin(1.7 * m)), UP, RIGHT, (50.0, 5.0, 6.9), "ground")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ThrowsTheWholeNet": (throws_the_whole_net, "A net-casting spider holding its net open over an ant.", "Why wait for them to find it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
