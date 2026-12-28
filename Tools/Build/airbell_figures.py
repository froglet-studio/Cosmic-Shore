#!/usr/bin/env python3
"""A water spider in its bell of air under the surface, and another bringing down a bubble."""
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


def packs_its_own_air(seed=0):
    """A water spider at home: under the surface, a bell of air held in a net of silk and tied to two water plants; the
    spider sits in the mouth of it with its legs on the rim; below and to the left another comes down from the top
    with a fresh bubble wrapped round its belly."""
    f = Figure()

    def spider(X, Y, a, k, z, legs):
        """a spider side on: a round belly, a smaller fore part, and legs given as bent lines in its own frame"""
        c, s = math.cos(a), math.sin(a)
        def q(x, y, w=0.0):
            return at(X + k * (x * c - y * s), Y + k * (x * s + y * c), z + w)
        d = at(c, s)
        for x, w in ((-23.0, 9.0), (-18.6, 16.0), (-14.2, 19.0), (-9.8, 18.0), (-5.4, 12.0)):
            f.plate(q(x, 0), NEAR, d, (w * k, 13.0 * k, 4.1 * k), "belly")
        for x, w in ((1.0, 11.0), (5.4, 13.0), (9.8, 10.0)):
            f.plate(q(x, 0), NEAR, d, (w * k, 10.0 * k, 4.1 * k), "fore part")
        for g in (-1.0, 1.0):
            f.plate(q(14.0, 2.6 * g), NEAR, d, (2.4 * k, 3.0, 6.0 * k), "fang")
        for leg in legs:
            for (x0, y0, z0), (x1, y1, z1) in zip(leg, leg[1:]):
                bar(f, q(x0, y0, z0), q(x1, y1, z1), 3.0, 3.0, "leg", 6.0)

    for j in range(3):                                                    # the top of the water
        for m in range(25):
            x = -90.0 + 7.5 * m
            f.plate(at(x, 92.0 + 2.6 * math.sin(0.9 * m + j), 22.0 - 22.0 * j), UP, W.unit(at(1.0, 0.3 * math.cos(0.9 * m + j))), (19.0, 3.0, 7.0), "surface")
    for i, (x, top) in enumerate(((-84.0, 70.0), (62.0, 78.0), (84.0, 40.0))):
        chain(f, ((x, -104, 0), (x + 5, -50, 0), (x - 4, 10, 0), (x + 2, top, 0)), 5.0, 4.0, "stem", 4.0, step=6.0)
        for m in range(9):
            y = -92.0 + 18.0 * m
            if y < top:
                for g in (-1.0, 1.0):
                    f.plate(at(x + 8.0 * g + 2.0 * math.sin(m), y + 5.0, 5.0 * math.sin(2.0 * m + g)), NEAR, W.unit(at(g, 0.8)), (4.6, 2.4, 15.0), "leaf")
    cx, cy, r = 8.0, 6.0, 38.0                                             # the bell, open below
    for j, th in enumerate((0.16, 0.42, 0.68, 0.94, 1.20, 1.46, 1.72)):
        n = max(5, round(TAU * r * math.sin(th) / 11.0))
        for i in range(n):
            a = TAU * (i + 0.5 * (j % 2)) / n
            o = at(math.sin(th) * math.cos(a), math.cos(th), math.sin(th) * math.sin(a))
            f.plate(at(cx, cy) + o * r, o, W.unit(np.cross(o, NEAR + UP * 0.2)), (5.0, 2.6, 5.0), "air bell")
    n = 40
    for i in range(n):                                                    # its outline
        a = -0.22 + (math.pi + 0.44) * (i + 0.5) / n
        f.plate(at(cx + r * math.cos(a), cy + r * math.sin(a)), NEAR, W.unit(at(-math.sin(a), math.cos(a))), (3.6, 4.0, (math.pi + 0.44) * r / n * 0.9), "air bell")
    for a, b in (((-24, 28), (-82, 46)), ((-28, 2), (-80, -8)), ((40, 28), (60, 52)), ((44, 2), (62, -14)), ((8, 44), (62, 72))):
        bar(f, at(*a), at(*b), 1.8, 1.8, "silk", 9.0)
    spider(8.0, -26.0, -math.pi / 2, 1.0, 6.0, (((2, 5, 3), (-8, 24, 6), (-26, 34, 2)), ((4, 5, 3), (4, 28, 8), (-14, 40, 0)), ((6, 5, 3), (18, 24, 6), (30, 34, 0)), ((8, 4, 3), (24, 14, 6), (38, 16, 0)), ((2, -5, 3), (-8, -24, 6), (-26, -34, 2)), ((4, -5, 3), (4, -28, 8), (-14, -40, 0)), ((6, -5, 3), (18, -24, 6), (30, -34, 0)), ((8, -4, 3), (24, -14, 6), (38, -16, 0))))
    X, Y, a = -44.0, -66.0, 0.5
    spider(X, Y, a, 0.8, 0.0, (((3, 4, 3), (0, 20, 5), (-14, 32, 0)), ((5, 5, 3), (12, 24, 5), (6, 38, 0)), ((7, 5, 3), (22, 20, 5), (26, 36, 0)), ((9, 3, 3), (28, 10, 5), (42, 16, 0)), ((3, -4, 3), (0, -20, 5), (-14, -32, 0)), ((5, -5, 3), (12, -24, 5), (6, -38, 0)), ((7, -5, 3), (22, -20, 5), (26, -36, 0)), ((9, -3, 3), (28, -10, 5), (42, -16, 0))))
    bx, by, br = X - 13.0 * 0.8 * math.cos(a), Y - 13.0 * 0.8 * math.sin(a), 19.0
    for i in range(20):
        b = TAU * i / 20
        f.plate(at(bx + br * math.cos(b), by + br * math.sin(b)), NEAR, W.unit(at(-math.sin(b), math.cos(b))), (3.0, 3.6, 5.2), "bubble")
    for x, y, r0 in ((-62.0, -30.0, 4.6), (-54.0, -10.0, 3.6), (-60.0, 26.0, 4.0)):
        orb(f, x, y, 6.0, r0, "bubble", 2.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "PacksItsOwnAir": (packs_its_own_air, "A water spider in its bell of air under the surface, and another bringing down a bubble.", "It moved to the bottom of the pond and took the sky along. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
