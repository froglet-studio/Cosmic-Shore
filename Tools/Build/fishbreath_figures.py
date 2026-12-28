#!/usr/bin/env python3
"""How a fish breathes: water in at the mouth, over the combs of the gills, and out at the sides."""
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




def in_at_the_front(seed=0):
    """How a fish breathes, its head cut level and seen from above, mouth up: the two sides of the head as thick walls that
    come round to an open mouth; inside, four curved combs of gill on each side, fine teeth on their outer edges; arrows
    of water going in at the mouth and coming out between the combs, under the two open gill covers; behind, the body
    narrowing, with a fin on each side."""
    f = Figure()
    for s in (-1.0, 1.0):
        chain(f, ((13 * s, 88, 0), (27 * s, 74, 0), (38 * s, 50, 0), (44 * s, 28, 0)), 9.0, 9.0, "head", 12.0, step=6.0)
        chain(f, ((47 * s, 24, 0), (56 * s, 2, 0), (62 * s, -22, 0), (60 * s, -40, 0)), 7.4, 4.6, "gill cover", 10.0, step=5.6)
        for k in range(4):                                                # the combs
            y = 34.0 - 17.0 * k
            pts = [(12.0 * s, y + 9.0), (22.0 * s, y + 5.0), (31.0 * s, y - 3.0), (36.0 * s, y - 13.0)]
            chain(f, pts, 4.6, 4.0, "gill", 9.0, step=5.0)
            for i in range(9):
                q = (i + 0.5) / 9 * 3.0
                j = min(2, int(q))
                x0, y0 = pts[j]
                x1, y1 = pts[j + 1]
                x, yy = x0 + (x1 - x0) * (q - j), y0 + (y1 - y0) * (q - j)
                d = W.unit(at(-(y1 - y0) * s, (x1 - x0) * s)) * -1.0
                f.plate(at(x, yy) + d * 6.4, NEAR, d, (2.0, 7.0, 6.4), "gill comb")
        chain(f, ((40 * s, -54, 0), (36 * s, -76, 0), (24 * s, -100, 0), (12 * s, -116, 0)), 8.0, 6.0, "body", 12.0, step=6.0)
        shape(f, ((40, -66), (62, -74), (78, -92), (70, -94), (52, -88), (38, -82)) if s > 0 else ((-40, -66), (-62, -74), (-78, -92), (-70, -94), (-52, -88), (-38, -82)), 0.0, 0.0, 1.0, "fin", 2.0, 4.4)
        orb(f, 39.0 * s, 62.0, 7.0, 5.0, "eye")
        arrow(f, (74.0 * s, -28.0, 6.0), (84.0 * s, -52.0, 6.0), 5.0, "water out")
        chain(f, ((44 * s, 6, 8), (51 * s, -14, 8), (52 * s, -38, 8), (56 * s, -52, 8)), 3.4, 3.4, "water out", 3.0, step=6.6)
    for i in range(7):                                                    # the backbone, below the gills
        f.plate(at(0.0, -52.0 - 9.4 * i), NEAR, UP, (9.0 - 0.6 * i, 7.0, 7.4), "backbone")
        for s in (-1.0, 1.0):
            f.plate(at(s * (11.0 - 0.5 * i), -54.0 - 9.4 * i), NEAR, W.unit(at(s, -0.5)), (2.6, 4.0, 11.0 - 0.8 * i), "backbone")
    chain(f, ((0, 118, 6), (0, 92, 6)), 6.0, 6.0, "water in", 3.6, step=5.4)
    for k in range(3):
        f.plate(at(0.0, 89.0 - 4.4 * k, 6.0), NEAR, RIGHT, (4.0, 4.0, 19.0 - 6.6 * k), "water in")
    for s in (-1.0, 1.0):
        chain(f, ((5 * s, 64, 6), (6 * s, 36, 6), (6 * s, 18, 6)), 3.4, 3.4, "water in", 3.0, step=6.6)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "InAtTheFront": (in_at_the_front, "How a fish breathes: water in at the mouth, over the combs of the gills, and out at the sides.", "It never has to breathe out through its nose. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
