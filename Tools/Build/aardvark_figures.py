#!/usr/bin/env python3
"""An aardvark at a termite hill under a new moon."""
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


def tongue_in_the_dark(seed=0):
    """An aardvark at a termite hill by night: side on, arched heavy back, long tube of a snout like a pig's, tall
    upright ears like a rabbit's, thick kangaroo's tail to the ground, stout legs with digging claws; its long
    tongue goes into a hole in a small termite hill; a thin new moon above."""
    f = Figure()
    body = ((-88, -46), (-74, -34), (-60, -14), (-46, 10), (-26, 24), (0, 27), (20, 20), (32, 13), (33, 26), (31, 42), (36, 50), (42, 40), (43, 24), (45, 22), (47, 38), (51, 46), (56, 36), (54, 18), (62, 4), (74, -12), (82, -22), (80, -29), (72, -29), (58, -18), (44, -10), (34, -8), (32, -24), (34, -42), (42, -50), (22, -50), (20, -32), (14, -14), (-6, -16), (-22, -14), (-24, -28), (-32, -40), (-24, -50), (-46, -50), (-44, -34), (-46, -18), (-56, -26), (-70, -40))
    shape(f, body, -18.0, 4.0, 0.96, "aardvark", 9.0, 3.8, holes=((52, 7, 4.4),))
    f.plate(at(-18.0 + 0.96 * 52.0, 4.0 + 0.96 * 7.0, 4.0), NEAR, UP, (3.0, 3.0, 3.0), "eye")
    for pts in (((8, -4, -13), (4, -22, -14), (0, -42, -14)), ((-50, -4, -13), (-54, -24, -14), (-52, -42, -14))):
        chain(f, pts, 11.0, 8.0, "far leg", 7.0, step=5.0)
    for x in (4.0, -58.0, 16.0):
        for g in (-3.0, 3.0):
            f.plate(at(x + 14.0, -45.0 + 0.3 * g, 5.0 + g), NEAR, W.unit(at(1.0, -0.4)), (2.6, 3.0, 9.0), "claw")
    chain(f, ((59, -20, 0), (66, -26, 0), (74, -28, 0), (82, -27, 0)), 2.8, 2.2, "tongue", 2.8, step=4.0)
    for j in range(8):                                                    # the hill, a rough cone, with a hole
        y = -44.0 + 8.0 * j
        r = 26.0 * (1.0 - j / 9.0) + 2.0
        n = max(4, round(TAU * r / 8.0))
        for i in range(n):
            a = TAU * (i + 0.5 * (j % 2)) / n
            p = at(90.0 + r * math.cos(a), y, r * math.sin(a))
            if math.hypot(p @ RIGHT - 76.0, y + 28.0) < 8.0 and p @ NEAR > 0:
                continue
            f.plate(p, W.unit(at(math.cos(a), 0.3, math.sin(a))), at(-math.sin(a), 0.0, math.cos(a)), (7.4, 4.0, TAU * r / n * 0.9), "termite hill")
    for i in range(15):                                                   # the moon
        q = (i + 0.5) / 15
        a = -1.9 + 3.8 * q
        w = 1.6 + 7.0 * math.sin(math.pi * q)
        f.plate(at(-50.0 + (24.0 - 0.5 * w) * math.cos(a), 84.0 + (24.0 - 0.5 * w) * math.sin(a), -6.0), NEAR, at(-math.sin(a), math.cos(a)), (w, 4.0, 5.6), "moon")
    for m in range(28):
        f.plate(at(-102.0 + 7.6 * m, -50.0 + 1.4 * math.sin(1.7 * m)), UP, RIGHT, (60.0, 5.0, 7.0), "ground")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TongueInTheDark": (tongue_in_the_dark, "An aardvark at a termite hill under a new moon.", "A pig's nose, a rabbit's ears, and somewhere to be. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
