#!/usr/bin/env python3
"""Two Komodo dragons reared up on their tails, wrestling."""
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


def stand_up_for_it(seed=0):
    """Two Komodo dragons wrestling: both side on, breast to breast, reared up on bent hind legs and propped on thick
    tails, forelegs clamped round each other's shoulders, long flat heads nose to nose at the top."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.78 * p + UP * 4.0, n, a, tuple(0.78 * v for v in s), part)
    body = ((-72, -64), (-85, -52), (-87, -32), (-80, -8), (-69, 18), (-62, 38), (-61, 56), (-52, 68), (-38, 71), (-20, 67), (-5, 61), (-3, 56), (-10, 52), (-30, 51), (-41, 44), (-45, 30), (-46, 10), (-49, -12), (-53, -34), (-57, -54), (-62, -66))
    for g in (1.0, -1.0):
        shape(f, body, 0.0, 0.0, 1.0, "dragon", 10.0, 4.2, ((-39, 62, 5.0),), g)
        chain(f, tuple((g * x, y, 0.0) for x, y in ((-78, -52), (-90, -72), (-101, -68), (-105, -50), (-101, -30), (-94, -16))), 17.0, 4.0, "tail", 9.0, step=4.4)
        for z in (12.0, -12.0):
            s = 0.0 if z > 0 else 7.0
            chain(f, tuple((g * x, y + s, z) for x, y in ((-70, -46), (-50, -58), (-63, -78))), 17.0, 9.0, "hind leg", 9.0, step=4.8)
            chain(f, tuple((g * x, y, z) for x, y in ((-65, -81), (-48, -82))), 7.0, 6.0, "foot", 9.0, step=5.0)
        z = 13.0 * g
        for q in (0.0, -13.0):
            chain(f, ((-54 * g, 34 + q, z), (-26 * g, 17 + q, z * 1.2), (6 * g, 28 + q, z * 1.3), (42 * g, 36 + q, z * 1.2)), 10.0, 7.0, "foreleg", 7.0, step=4.6)
            for e in (-1.0, 0.0, 1.0):
                f.plate(at(49.0 * g, 38.0 + q + 3.4 * e, z * 1.1), NEAR, W.unit(at(g, 0.4 * e)), (2.6, 3.0, 9.0), "claw")
    for m in range(29):
        f.plate(at(-106.0 + 7.4 * m, -89.0 + 1.6 * math.sin(1.7 * m)), UP, RIGHT, (40.0, 5.0, 6.8), "ground")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "StandUpForIt": (stand_up_for_it, "Two Komodo dragons reared up on their tails, wrestling.", "First one with his back on the ground goes home. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
