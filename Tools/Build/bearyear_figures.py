#!/usr/bin/env python3
"""One bear's year: out with two cubs in spring, fishing in summer, fat among the berries in autumn and asleep in winter."""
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




def four_times_a_bear(seed=0):
    """One bear's year, two above two: spring, a thin mother walking out with two cubs behind; summer, standing in a
    waterfall with its mouth open for a leaping salmon; autumn, sat down fat among berry bushes; and winter, curled asleep
    underground beneath a bare tree and snow."""
    f = Figure()

    def bear(ox, oy, k, fat=1.0, part="bear"):
        shape(f, ((-28, -4 * fat), (-30, 8), (-20, 15), (-4, 15), (8, 19), (18, 15), (20, 2), (12, -6 * fat), (-10, -7 * fat)), ox, oy, k, part, 6.0, 3.6 if k > 0.7 else 2.9)
        for x, d in ((-24, -3), (-16, 2), (6, -2), (14, 3)):
            chain(f, ((ox + k * x, oy - 6 * k, 0), (ox + k * (x + d), oy - 24 * k, 0)), 7.4 * k, 6.4 * k, "leg", 6.0 * k, step=5.2 * k + 0.6)

    def head(ox, oy, k, open_mouth=False):
        shape(f, ((-10, -6), (-10, 6), (-3, 11), (5, 8), (17, 3), (17, -2 if not open_mouth else 0), (6, -4 if open_mouth else -8), (-3, -9)), ox, oy, k, "head", 6.0, 3.0 * (0.8 + 0.2 * k), holes=((3 * k, 3 * k, 2.2),))
        if open_mouth:
            chain(f, ((ox + 3 * k, oy - 8 * k, 0), (ox + 15 * k, oy - 9 * k, 0)), 4.0, 3.4, "lower jaw", 5.0, step=4.4)
        bar(f, at(ox - 5 * k, oy + 10 * k), at(ox - 6 * k, oy + 16 * k), 5.4 * k + 0.4, 4.0, "ear", 4.4)
    # spring
    ox, oy = -52.0, 50.0
    bear(ox + 14, oy + 2, 0.86, 0.7)
    head(ox + 36, oy + 15, 0.92)
    for x in (-22, -44):
        bear(ox + x, oy - 9, 0.42, 1.0, "cub")
        head(ox + x + 11, oy - 1, 0.56)
    for x in (-54, -33, -8, 20, 42):
        for d in (1.1, 1.57, 2.04):
            bar(f, at(ox + x, oy - 26), at(ox + x + 8 * math.cos(d), oy - 26 + 7 * math.sin(d)), 1.8, 2.0, "new grass", 5.0)
    bar(f, at(ox - 58, oy - 28), at(ox + 50, oy - 28), 3.4, 9.0, "ground", 7.0)
    # summer
    ox, oy = 68.0, 52.0
    bear(ox - 18, oy + 4, 0.95)
    head(ox + 7, oy + 18, 0.95, True)
    shape(f, ((-13, 2), (-6, 7), (6, 4), (13, -4), (20, -4), (15, -12), (8, -14), (8, -8), (0, -4), (-8, -3)), ox + 40, oy + 22, 1.05, "leaping salmon", 4.0, 2.8)
    for k in range(6):
        for j in range(4):
            f.plate(at(ox + 28 + 9 * k * 0.9, oy - 12 - 9.4 * j - 1.5 * (k % 2)), NEAR, UP, (3.0, 4.0, 7.6), "waterfall")
    for k in range(9):
        f.plate(at(ox - 50 + 9.0 * k, oy - 20 + 1.3 * (-1) ** k), NEAR, RIGHT, (3.0, 12.0, 8.0), "river")
    # autumn
    ox, oy = -56.0, -74.0
    n = 18
    shape(f, [(24 * math.cos(TAU * i / n), 25 * math.sin(TAU * i / n)) for i in range(n)], ox - 6, oy - 4, 1.0, "fat bear", 9.0, 3.8)
    head(ox + 4, oy + 25, 1.1)
    chain(f, ((ox + 4, oy + 6, 11), (ox + 16, oy + 2, 11), (ox + 25, oy + 12, 8)), 6.4, 5.4, "arm", 5.0, step=5.0)
    for s in (0, 1):
        chain(f, ((ox + 4 - 12 * s, oy - 26, 6), (ox + 20 - 12 * s, oy - 30, 8)), 7.0, 6.4, "leg", 6.0, step=5.2)
    for x0, L in ((42, 50), (-46, 44)):
        chain(f, ((ox + x0, oy - 32, 0), (ox + x0 - 2, oy - 32 + 0.6 * L, 0), (ox + x0 - 8, oy - 32 + L, 0)), 3.0, 2.4, "bush", 3.0, step=5.4)
        for k in range(5):
            s = 1 if k % 2 else -1
            y = oy - 24 + k * L / 6
            bar(f, at(ox + x0, y), at(ox + x0 + 11 * s, y + 7), 2.2, 2.4, "twig", 4.8)
            orb(f, ox + x0 + 13 * s, y + 8, 0.0, 3.4, "berry")
    bar(f, at(ox - 56, oy - 36), at(ox + 54, oy - 36), 3.4, 9.0, "ground", 7.0)
    # winter
    ox, oy = 62.0, -80.0
    for j in range(2):
        for s in (-1.0, 1.0):
            chain(f, ((ox + s * 54, oy + 14 + 8 * j, 0), (ox + s * 34, oy + 22 + 8 * j, 0), (ox + s * 5, oy + 26 + 8 * j, 0)), 6.4, 6.4, "snow", 11.0, step=6.6)
    n = 20
    rim(f, [(ox + 41 * math.cos(TAU * i / n), oy - 6 + 25 * math.sin(TAU * i / n)) for i in range(n)], "den", 4.6, 10.0)
    n = 16
    shape(f, [(28 * math.cos(TAU * i / n) - 4, 14 * math.sin(TAU * i / n)) for i in range(n)], ox, oy - 8, 1.0, "sleeping bear", 6.0, 3.7)
    shape(f, ((-9, -6), (-9, 6), (-2, 10), (6, 7), (15, 0), (14, -6)), ox + 14, oy - 14, 1.0, "head", 14.0, 3.0)
    bar(f, at(ox + 8, oy - 4, 13), at(ox + 7, oy + 2, 13), 5.4, 4.0, "ear", 4.4)
    chain(f, ((ox - 14, oy + 36, 0), (ox - 16, oy + 56, 0), (ox - 14, oy + 76, 0)), 6.4, 4.4, "bare tree", 6.0, step=5.6)
    for (a, b), (c, d) in (((-16, 54), (-32, 70)), ((-15, 60), (2, 74)), ((-15, 68), (-26, 84))):
        bar(f, at(ox + a, oy + b), at(ox + c, oy + d), 3.0, 3.4, "bare branch", 5.2)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourTimesABear": (four_times_a_bear, "One bear's year: out with two cubs in spring, fishing in summer, fat among the berries in autumn and asleep in winter.", "It is the same bear. Ask the salmon. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
