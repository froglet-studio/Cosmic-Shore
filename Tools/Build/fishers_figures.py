#!/usr/bin/env python3
"""Four ways to catch a fish: a heron waits, a kingfisher dives, an osprey snatches and a cat dips a paw."""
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




def gone_fishing(seed=0):
    """Four ways to catch a fish, two above two, each with the water cut open: a heron stooped with its bill just over a
    fish; a kingfisher diving in like a dart; an osprey rising with a fish in its feet; and a cat on the bank with one
    paw in the pond."""
    f = Figure()

    def fish(x, y, s=1.0, k=1.0, z=0.0):
        shape(f, [(s * a, b) for a, b in ((12, 0), (5, 6), (-5, 5), (-12, 0), (-20, 7), (-20, -7), (-12, 0), (-5, -5), (5, -6))], x, y, k, "fish", 5.0, 2.7, holes=((s * 6, 1.4, 1.9),))

    def water(ox, y, a, b):
        n = round((b - a) / 10)
        for k in range(n):
            f.plate(at(ox + a + (b - a) * (k + 0.5) / n, y + 1.4 * (-1) ** k), NEAR, RIGHT, (3.0, 12.0, 8.4), "water")
    # heron
    ox, oy = -58.0, 52.0
    shape(f, ((-34, -2), (-20, 10), (-2, 16), (10, 12), (12, 2), (0, -6), (-18, -8)), ox - 4, oy + 8, 1.0, "heron", 6.0, 3.5)
    chain(f, ((ox + 5, oy + 18, 0), (ox + 14, oy + 32, 0), (ox + 25, oy + 32, 0), (ox + 27, oy + 20, 0), (ox + 30, oy + 10, 0)), 5.0, 4.0, "bent neck", 4.6, step=4.8)
    shape(f, ((-6, 7), (5, 9), (9, 0), (7, -8), (0, -7), (-6, -2)), ox + 33, oy + 5, 1.0, "head", 6.0, 2.7, holes=((2, 1, 2.0),))
    bar(f, at(ox + 34, oy + 1), at(ox + 42, oy - 17), 3.2, 3.4, "dagger of a bill", 5.0)
    bar(f, at(ox + 27, oy + 8), at(ox + 15, oy + 13), 2.0, 2.0, "plume", 4.8)
    for x, d in ((-12, -2), (-4, 5)):
        chain(f, ((ox + x, oy, 0), (ox + x + d, oy - 18, 0), (ox + x + d - 2, oy - 46, 0)), 2.8, 2.6, "long leg", 3.4, step=5.2)
    water(ox, oy - 22, -52, 56)
    fish(ox + 40, oy - 34)
    # kingfisher
    ox, oy = 58.0, 52.0
    shape(f, ((-7, -10), (-10, 6), (-8, 22), (0, 30), (8, 22), (10, 6), (7, -10)), ox - 4, oy + 24, 1.0, "kingfisher", 7.0, 3.3)
    shape(f, ((-9, 8), (9, 8), (9, -4), (4, -10), (-4, -10), (-9, -4)), ox - 4, oy + 6, 1.0, "head", 8.0, 2.9, holes=((-4, 0, 2.0), (4, 0, 2.0)))
    bar(f, at(ox - 4, oy - 6), at(ox - 4, oy - 27), 3.8, 3.8, "dart of a bill", 5.0)
    for s in (-1.0, 1.0):
        for k in range(4):
            o = at(ox - 4 + s * 9, oy + 14 + 4.0 * k)
            bar(f, o, o + at(s * math.cos(1.1 - 0.06 * k), math.sin(1.1 - 0.06 * k)) * (30 - 3 * k), 4.0, 2.6, "wing swept back", 5.2)
        for d in (0.9, 0.5):
            for r in (18, 28):
                f.plate(at(ox - 4 + s * r * math.cos(d), oy - 20 + r * math.sin(d)), NEAR, at(s * math.cos(d), math.sin(d)), (2.4, 3.0, 4.8), "splash")
    bar(f, at(ox - 4, oy + 55), at(ox - 4, oy + 62), 6.0, 3.4, "short tail", 4.8)
    water(ox, oy - 22, -54, 54)
    fish(ox - 6, oy - 38)
    # osprey
    ox, oy = -58.0, -66.0
    for s in (-1.0, 1.0):
        shape(f, ((4, 8), (16, 24), (30, 26), (42, 14), (38, 8), (24, 8), (12, -4), (4, -6)), ox, oy + 16, 1.0, "wing", 4.0, 3.5, flip=s)
        for k in range(4):
            o = at(ox + s * (40 - 3 * k), oy + 28 - 2.0 * k)
            d = 0.15 - 0.42 * k
            bar(f, o, o + at(s * math.cos(d), math.sin(d)) * 15, 3.2, 2.4, "feather", 5.0)
        chain(f, ((ox + s * 4, oy + 6, 4), (ox + s * 7, oy - 6, 5)), 4.0, 3.4, "foot", 4.0, step=4.6)
    shape(f, ((-7, -8), (-8, 8), (-4, 18), (4, 18), (8, 8), (7, -8)), ox, oy + 14, 1.0, "osprey", 8.0, 3.2)
    shape(f, ((-7, -6), (-8, 5), (-1, 10), (7, 6), (16, -3), (13, -8), (5, -6)), ox - 1, oy + 40, 1.1, "head", 8.0, 2.7, holes=((2, 1, 2.0),))
    fish(ox + 2, oy - 15, 1.0, 1.25)
    for x in (-24, 4, 26):
        bar(f, at(ox + x, oy - 28), at(ox + x + 1, oy - 34), 2.0, 2.4, "drip", 4.4)
    water(ox, oy - 45, -54, 54)
    # cat
    ox, oy = 56.0, -68.0
    shape(f, ((-22, -16), (-26, 2), (-18, 16), (-4, 20), (8, 16), (12, 2), (6, -16)), ox + 22, oy, 1.0, "cat", 7.0, 3.5)
    shape(f, ((-10, 5), (-11, 17), (-4, 10), (4, 10), (11, 17), (10, 5), (8, -6), (0, -10), (-8, -6)), ox + 0, oy + 25, 1.0, "cat's face", 11.0, 2.9, holes=((-4, 1, 2.1), (4, 1, 2.1)))
    chain(f, ((ox + 2, oy + 4, 5), (ox - 14, oy - 4, 6), (ox - 24, oy - 18, 6), (ox - 28, oy - 32, 6)), 5.4, 4.6, "paw in the pond", 5.0, step=4.8)
    bar(f, at(ox + 4, oy + 0, 4), at(ox + 4, oy - 18, 4), 5.0, 5.0, "front leg", 5.0)
    chain(f, ((ox + 44, oy - 14, 0), (ox + 56, oy - 12, 0), (ox + 64, oy - 2, 0), (ox + 60, oy + 10, 0), (ox + 64, oy + 20, 0)), 4.6, 3.6, "tail", 4.0, step=4.8)
    for r in range(3):
        bar(f, at(ox - 4 - 1.5 * r, oy - 23 - 8 * r), at(ox + 54, oy - 23 - 8 * r), 6.4, 10.0, "bank", 7.0)
    water(ox, oy - 25, -60, -10)
    fish(ox - 34, oy - 43, 1.0, 0.95)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "GoneFishing": (gone_fishing, "Four ways to catch a fish: a heron waits, a kingfisher dives, an osprey snatches and a cat dips a paw.", "The fish have seen all four before. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
