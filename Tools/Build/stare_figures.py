#!/usr/bin/env python3
"""A sheepdog and its flock."""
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


def all_in_the_stare():
    """A sheepdog working its flock, side on: at the right a dog crouched low on a slope, front down, haunches up, head level and staring left, ears half up, a long low tail; at the left two fat woolly sheep with bare narrow faces and thin legs, one behind the other, turned away and trotting left."""
    f = Figure()
    def sheep(x, y, z, k, back=False):
        p = lambda a, b, c=0.0: at(x + k * a, y + k * b, z + k * c)
        for m, (lo, hi) in enumerate(((4.0, 23.0), (0.0, 28.0), (-2.0, 30.0), (-2.0, 30.0), (0.0, 28.0), (4.0, 24.0))):
            f.plate(p(-16.0 + 6.4 * m, (lo + hi) / 2), NEAR, UP, (6.0 * k, 24.0 * k, (hi - lo) * k), "wool")
        g = 1.0 if back else -1.0
        hx = -18.0
        for m, (w, h) in enumerate(((8.0, 16.0), (7.0, 13.0), (6.0, 10.0))):
            f.plate(p(hx - 4.0 + g * 5.4 * m + (2.0 if back else 0.0), 29.0 - 2.4 * m, 13.0 if back else 0.0), NEAR, UP, (5.2 * k, 10.0 * k, h * k), "face")
        for c in (-6.0, 6.0):
            f.plate(p(hx + 2.0 if not back else hx - 6.0, 33.0, 13.0 + c), NEAR, W.unit(at(0.9, 0.25)), (4.6 * k, 4.0 * k, 9.0 * k), "ear")
        for a, t, c in ((-12.0, -17.0, 6.0), (-8.0, -4.0, -6.0), (10.0, 15.0, 6.0), (14.0, 9.0, -6.0)):
            for m in range(2):
                f.plate(p(a + (t - a) * (0.25 + 0.5 * m), -3.0 - 8.0 * m, c), NEAR, W.unit(at(t - a, -16.0)), (4.4 * k, 4.4 * k, 7.6 * k), "leg")
    G = -58.0
    sheep(-78.0, G + 16.0, 0.0, 1.0)
    sheep(-16.0, G + 16.0, 0.0, 1.0)
    D = at(78.0, G)
    p = lambda a, b, c=0.0: D + RIGHT * a + UP * b + NEAR * c
    for a, lo, hi in ((-20.0, 5.0, 19.0), (-13.0, 5.0, 23.0), (-6.0, 6.0, 25.0), (1.0, 8.0, 27.0), (8.0, 9.0, 29.0), (15.0, 10.0, 31.0), (22.0, 12.0, 30.0)):
        f.plate(p(a, (lo + hi) / 2), NEAR, UP, (6.6, 16.0, hi - lo), "dog")
    for a, b, h in ((-26.0, 19.0, 14.0), (-32.0, 20.0, 17.0), (-38.0, 20.0, 16.0), (-43.6, 18.0, 10.0), (-48.8, 17.0, 8.0), (-54.0, 16.4, 7.0)):
        f.plate(p(a, b), NEAR, UP, (5.0, 14.0 if a > -40 else 8.0, h), "head")
    f.plate(p(-38.0, 22.0, 8.0), NEAR, UP, (4.4, 3.0, 4.4), "eye")
    for c in (-5.0, 5.0):
        f.plate(p(-30.0, 32.0, c), NEAR, W.unit(at(0.5, 1.0)), (7.0, 4.0, 9.0), "ear")
    for pts, z in ((((-15.0, 8.0), (-10.0, -1.0), (-26.0, -4.0)), 6.0), (((-12.0, 8.0), (-4.0, 0.0), (-16.0, -5.0)), -6.0), (((20.0, 16.0), (12.0, 4.0), (26.0, -4.0)), 6.0), (((22.0, 16.0), (22.0, 5.0), (36.0, -4.0)), -6.0)):
        chain(f, [(78.0 + a, G + b) for a, b in pts], 6.0, 5.0, "dogleg", 6.0, step=7.0, z=z)
    chain(f, ((78.0 + 25.0, G + 25.0), (78.0 + 34.0, G + 13.0), (78.0 + 46.0, G + 9.0)), 6.0, 7.0, "tail", 6.0, step=7.0)
    for m in range(10):
        f.plate(at(-104.0 + 24.0 * m, G - 9.0 - (m % 2), -4.0), UP, NEAR, (23.0, 5.0, 64.0), "grass")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ItIsAllInTheStare": (all_in_the_stare, "A sheepdog moving two sheep along.", "Nobody has been bitten. They have only been looked at. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
