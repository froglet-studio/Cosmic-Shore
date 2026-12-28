#!/usr/bin/env python3
"""Four plans for the winter: geese leaving, a bear asleep in its den, a squirrel with a store of nuts, and a musk ox in a thick coat in the snow."""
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


def rim(f, pts, part, w=4.4, thick=6.0, z=0.0, step=5.6, closed=True):
    """Only the edge of a shape, so that what is inside shows."""
    P = list(pts) + ([pts[0]] if closed else [])
    chain(f, [(x, y, z) for x, y in P], w, w, part, thick, step=step)




def winter_plans(seed=0):
    """Four plans for the winter, two above two: leave, a skein of geese in a V flying off; sleep, a bear curled in a den
    under a bank of snow; stock up, a squirrel up a bare tree by a hollow full of nuts; and grow a coat, a musk ox standing
    in falling snow with its hair down to its feet."""
    f = Figure()

    def flake(x, y, r=5.0):
        for k in range(3):
            u = at(math.cos(math.pi * k / 3 + 0.3), math.sin(math.pi * k / 3 + 0.3))
            bar(f, at(x, y) - u * r, at(x, y) + u * r, 1.5, 2.0, "snowflake", 5.0)
    # geese
    ox, oy = -58.0, 62.0
    for i, (x, y) in enumerate(((34, 10), (8, 26), (12, -8), (-18, 40), (-10, -27), (-44, 53), (-32, -46))):
        k = 0.95
        o = at(ox + x, oy + y)
        bar(f, o - RIGHT * 8 * k, o + RIGHT * 7 * k, 5.0, 5.0, "goose", 5.0)
        bar(f, o + RIGHT * 8 * k, o + RIGHT * 19 * k, 2.4, 3.4, "goose's neck", 5.0)
        for s in (-1.0, 1.0):
            bar(f, o + UP * s * 3, o + UP * s * 11 + RIGHT * 3, 4.6, 3.0, "wing", 4.6)
            bar(f, o + UP * s * 11 + RIGHT * 2, o + UP * s * 18 - RIGHT * 5, 3.4, 2.6, "wing", 4.6)
    # bear in its den
    ox, oy = 58.0, 56.0
    top = [(-50, 24), (-34, 40), (-12, 48), (12, 46), (34, 36), (50, 22)]
    for j in range(2):
        chain(f, [(ox + x, oy + y - 8 * j, 0) for x, y in top], 6.4, 6.4, "snow", 11.0, step=7.0)
    rim(f, [(ox + 36 * math.cos(a), oy - 8 + 29 * math.sin(a)) for a in [math.pi * (-0.06 + 1.12 * i / 14) for i in range(15)]], "den", 4.4, 10.0, closed=False)
    bar(f, at(ox - 50, oy - 26), at(ox + 50, oy - 26), 6.0, 12.0, "ground", 7.4)
    n = 16
    shape(f, [(25 * math.cos(TAU * i / n) - 3, 14 * math.sin(TAU * i / n)) for i in range(n)], ox, oy - 7, 1.0, "bear", 6.0, 3.7)
    shape(f, ((-9, -6), (-9, 6), (-2, 10), (6, 7), (15, 0), (14, -6)), ox + 16, oy - 13, 1.0, "bear's head", 13.0, 3.0)
    f.plate(at(ox + 9, oy - 1, 12), NEAR, UP, (6.0, 4.0, 6.0), "bear's ear")
    # squirrel's larder
    ox, oy = -62.0, -66.0
    for s, x0, x1 in ((-1, -15, -12), (1, 15, 12)):
        chain(f, ((ox + s * 17, oy - 48, 0), (ox + s * 13, oy - 20, 0), (ox + s * 13, oy + 26, 0)), 5.0, 5.0, "trunk", 9.0, step=6.0)
    for y in (-42, -32, 24):
        for x in (-6, 1, 8):
            f.plate(at(ox + x - 1, oy + y), NEAR, UP, (6.0, 6.0, 8.6), "trunk")
    n = 14
    rim(f, [(ox + 9.5 * math.cos(TAU * i / n), oy - 6 + 17 * math.sin(TAU * i / n)) for i in range(n)], "hollow", 3.0, 9.0, step=5.0)
    for x, y in ((-3, -15), (4, -14), (0, -7), (-4, -1), (4, -1)):
        orb(f, ox + x, oy + y, 2.0, 3.5, "nut")
    for pts in (((-13, 26), (-28, 38), (-34, 52)), ((-28, 38), (-44, 40)), ((13, 26), (26, 40), (28, 54)), ((0, 28), (2, 46), (-4, 58)), ((26, 40), (42, 46))):
        chain(f, [(ox + x, oy + y, 0) for x, y in pts], 4.4, 2.4, "bare branch", 4.0, step=5.4)
    x0, y0 = ox + 40, oy - 12
    shape(f, ((-14, -14), (-18, 0), (-10, 14), (2, 18), (6, 6), (2, -12)), x0, y0, 1.0, "squirrel", 5.0, 3.4)
    shape(f, ((9, -6), (10, 5), (4, 10), (-4, 8), (-12, 1), (-14, -4), (-5, -8)), x0 - 10, y0 + 23, 0.95, "squirrel's head", 5.0, 2.9)
    bar(f, at(x0 - 6, y0 + 33), at(x0 - 5, y0 + 40), 3.6, 3.0, "squirrel's ear", 4.0)
    orb(f, x0 - 22, y0 + 8, 2.0, 3.6, "nut")
    shape(f, ((4, -14), (18, -14), (27, 0), (25, 18), (32, 30), (23, 37), (13, 28), (15, 6), (11, -4)), x0 + 3, y0, 1.0, "squirrel's tail", 6.0, 3.5)
    bar(f, at(ox + 22, oy - 32), at(ox + 60, oy - 28), 4.6, 5.0, "bough", 5.6)
    # musk ox
    ox, oy = 58.0, -72.0
    shape(f, ((-34, 2), (-30, 18), (-10, 26), (10, 28), (22, 18), (24, 2)), ox, oy, 1.0, "musk ox", 8.0, 3.8)
    for i in range(12):
        x = -33 + 5.0 * i
        bar(f, at(ox + x, oy + 1), at(ox + x + 0.6 * math.sin(2.0 * i), oy - 21 - 3 * (i % 2)), 3.8, 5.0, "long hair", 5.6)
    for x in (-26, -16, 6, 15):
        bar(f, at(ox + x, oy - 27), at(ox + x, oy - 36), 5.0, 6.0, "leg", 4.8)
    shape(f, ((-8, 14), (6, 14), (9, 0), (5, -14), (-4, -15), (-9, 0)), ox + 32, oy + 3, 1.0, "head", 9.0, 3.2)
    chain(f, ((ox + 25, oy + 20, 9), (ox + 23, oy + 4, 11), (ox + 30, oy - 5, 12), (ox + 42, oy + 2, 11)), 5.6, 2.6, "horn", 4.0, step=4.6)
    for x, y in ((-44, 40), (-20, 44), (4, 40), (28, 42), (48, 28), (-48, 12), (54, -8), (-46, -16)):
        flake(ox + x, oy + y)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourWinterPlans": (winter_plans, "Four plans for the winter: geese leaving, a bear asleep in its den, a squirrel with a store of nuts, and a musk ox in a thick coat in the snow.", "All four work. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
