#!/usr/bin/env python3
"""A butterfly with an owl's eyes on its wings, and a small bird changing its mind."""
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


def wrong_pair_of_eyes(seed=0):
    """An owl butterfly and the bird that thought better of it: the butterfly from behind with its wings spread, on
    each hind wing one huge round eye with a dark ring and a bright middle; at the lower right a small bird thrown
    back with its wings up and its bill open."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(p + RIGHT * -20.0 + UP * 60.0, n, a, s, part)
    fore = ((4, 6), (10, 24), (26, 46), (46, 60), (66, 62), (72, 52), (66, 34), (52, 18), (34, 8), (18, 2))
    hind = ((4, 2), (18, -1), (36, 4), (54, 12), (64, 4), (66, -14), (58, -34), (42, -50), (26, -54), (14, -44), (7, -24))
    for g in (-1.0, 1.0):
        shape(f, fore, 0.0, 0.0, 1.0, "fore wing", 1.5, 4.2, (), g)
        shape(f, hind, 0.0, 0.0, 1.0, "hind wing", 1.5, 4.0, ((38, -20, 16.5),), g)
        for r, w, n in ((15.6, 3.6, 18), (6.4, 5.0, 8)):
            for i in range(n):
                a = TAU * (i + 0.5) / n
                f.plate(at(g * 38.0 + r * math.cos(a), -20.0 + r * math.sin(a), 3.0), NEAR, W.unit(at(-math.sin(a), math.cos(a))), (w, 4.0, TAU * r / n * 0.9), "eye spot")
        f.plate(at(g * 38.0, -20.0, 4.0), NEAR, UP, (5.0, 5.0, 5.0), "eye spot")
        for y, dx, dy in ((14.0, 40.0, 34.0), (11.0, 46.0, 18.0)):
            bar(f, at(6.0 * g, y, 4.6), at((6.0 + dx) * g, y + dy, 4.6), 2.4, 2.4, "vein", 6.0)
        chain(f, ((2 * g, 26, 2), (8 * g, 42, 2), (18 * g, 58, 2)), 2.2, 2.4, "feeler", 2.4, step=5.0)
        f.plate(at(18.6 * g, 60.0, 2.0), NEAR, W.unit(at(0.5 * g, 1.0)), (4.4, 3.4, 6.0), "feeler")
    for i in range(15):
        y = 26.0 - 4.4 * i
        f.plate(at(0.0, y, 2.0), NEAR, UP, (8.0 if i < 2 else 12.0 if i < 6 else 10.0 - 0.6 * (i - 6), 10.0, 4.1), "body")
    del f.plate
    # the bird, side on, veering away to the right with both wings lifted and its bill open
    bird = ((30, 9), (42, 5), (31, 3), (41, -2), (29, -2), (22, -9), (8, -14), (-10, -13), (-26, -8), (-46, -10), (-50, -3), (-30, 2), (-12, 6), (6, 8), (13, 14), (22, 15))
    shape(f, bird, 50.0, -44.0, 1.0, "bird", 6.0, 3.6, holes=((21, 6, 4.4),))
    f.plate(at(71.0, -38.0, 4.0), NEAR, UP, (2.8, 2.8, 2.8), "eye")
    for z, wing in ((9.0, ((12, 4), (4, 24), (-10, 42), (-28, 54), (-30, 44), (-34, 34), (-30, 26), (-28, 16), (-20, 10), (-14, 0))), (-9.0, ((16, 6), (22, 24), (22, 42), (14, 58), (8, 48), (2, 38), (2, 26), (4, 12)))):
        put2 = f.plate
        f.plate = lambda p, n, a, s, part: put2(p + NEAR * z, n, a, s, part)
        shape(f, wing, 50.0, -44.0, 0.9, "bird wing", 2.4, 3.8)
        del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WrongPairOfEyes": (wrong_pair_of_eyes, "A butterfly with an owl's eyes on its wings, and a small bird changing its mind.", "Neither of them can see a thing. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
