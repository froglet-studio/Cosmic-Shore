#!/usr/bin/env python3
"""Four ways to keep warm: a fox under its own brush, a bird puffed into a ball, a macaque in a hot spring and three penguins."""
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




def cold_outside(seed=0):
    """Four ways to keep warm, two above two: a fox curled round with its brush over its nose while it snows; a small bird
    fluffed up into a ball on a twig; a macaque up to its chin in a hot spring, steam rising; and three penguins pressed
    together."""
    f = Figure()

    def snow(x, y):
        for k in range(3):
            a = math.pi * k / 3 + 0.5
            u = at(math.cos(a), math.sin(a))
            bar(f, at(x, y) - u * 4.4, at(x, y) + u * 4.4, 1.6, 2.0, "snowflake", 4.4)
    # fox
    ox, oy = -58.0, 42.0
    n = 20
    for i in range(n):
        a = 0.35 + 3.6 * i / (n - 1)
        w = 15 + 17 * math.sin(math.pi * (i + 1.0) / (n + 1)) ** 0.5
        u = at(math.cos(a), 0.72 * math.sin(a))
        bar(f, at(ox, oy) + u * (32 - w), at(ox, oy) + u * 32, 5.6, 10.0, "curled fox", 5.4)
    shape(f, ((-13, 5), (-15, 21), (-6, 12), (6, 12), (15, 21), (13, 5), (6, -5), (0, -14), (-6, -5)), ox + 20, oy + 2, 1.0, "fox's face", 8.0, 2.8)
    for s in (-1.0, 1.0):
        chain(f, ((ox + 20 + s * 9, oy + 4, 10), (ox + 20 + s * 4, oy + 2, 10)), 1.8, 1.8, "shut eye", 2.0, step=3.6)
    shape(f, ((-32, 2), (-24, -8), (-4, -14), (14, -14), (28, -8), (36, 2), (22, 0), (6, -3), (-14, -1)), ox - 2, oy - 14, 1.0, "brush over the nose", 16.0, 3.2)
    for x, y in ((-40, 34), (-14, 42), (14, 36), (40, 40), (48, 14)):
        snow(ox + x, oy + y)
    bar(f, at(ox - 48, oy - 32), at(ox + 50, oy - 32), 5.0, 14.0, "snow", 7.0)
    # fluffed-up bird
    ox, oy = 58.0, 50.0
    n = 18
    shape(f, [(25 * math.cos(TAU * i / n), 24 * math.sin(TAU * i / n)) for i in range(n)], ox, oy, 1.0, "bird fluffed into a ball", 1.0, 3.4, holes=((12, 9, 4.0),))
    for i in range(11):
        a = 1.0 + 3.3 * i / 10
        u = at(math.cos(a), math.sin(a))
        bar(f, at(ox, oy) + u * 27, at(ox, oy) + u * 34, 2.6, 2.4, "fluffed feather", 4.6)
    bar(f, at(ox + 25, oy + 9), at(ox + 38, oy + 7), 5.0, 5.0, "short beak", 4.8)
    for d in (3.35, 3.55):
        bar(f, at(ox - 24, oy - 7), at(ox - 24 + 29 * math.cos(d), oy - 7 + 29 * math.sin(d)), 4.4, 3.0, "tail", 5.0)
    for x in (-7, 7):
        bar(f, at(ox + x, oy - 24, 3), at(ox + x, oy - 30, 3), 2.6, 3.0, "foot", 4.4)
    chain(f, ((ox - 52, oy - 37, 0), (ox, oy - 33, 0), (ox + 52, oy - 35, 0)), 5.0, 4.0, "twig", 5.0, step=6.0)
    # macaque in a hot spring
    ox, oy = -58.0, -72.0
    shape(f, ((-22, -18), (-24, -2), (-15, 9), (15, 9), (24, -2), (22, -18)), ox, oy, 1.0, "macaque's shoulders", 11.0, 3.4)
    n = 14
    shape(f, [(19 * math.cos(TAU * i / n), 18 * math.sin(TAU * i / n)) for i in range(n)], ox, oy + 20, 1.0, "furry head", 0.6, 2.6, holes=((-6.5, 3, 3.8), (6.5, 3, 3.8), (-3.4, -8.6, 2.3), (0, -9, 2.3), (3.4, -8.6, 2.3)))
    for s in (-1.0, 1.0):
        orb(f, ox + s * 21, oy + 20, 0.0, 3.4, "ear")
    for i in range(9):                                                    # tufts all round the head
        a = -0.25 + (math.pi + 0.5) * i / 8
        u = at(math.cos(a), math.sin(a))
        bar(f, at(ox, oy + 20) + u * 21, at(ox, oy + 20) + u * 27, 4.0, 3.0, "tuft", 4.6)
    for r in range(3):
        for k in range(10):
            f.plate(at(ox - 48 + 10.6 * k + 3 * (r % 2), oy - 14 - 7.4 * r, 8 - 3 * r), NEAR, RIGHT, (3.0, 9.0, 9.0), "hot water")
    for x in (-42, 38):
        chain(f, ((ox + x, oy - 2, 0), (ox + x + 5, oy + 9, 0), (ox + x - 2, oy + 21, 0), (ox + x + 4, oy + 34, 0)), 2.4, 2.4, "steam", 2.6, step=4.8)
    # penguins
    ox, oy = 58.0, -74.0
    for x, z, k in ((-23, 0, 1.0), (23, 0, 1.0), (0, 7, 1.08)):
        shape(f, ((-10, -28), (-14, -10), (-12, 8), (-5, 18), (5, 18), (12, 8), (14, -10), (10, -28)), ox + x, oy, k, "penguin", 9.0, 3.2)
        shape(f, ((-7, -5), (-8, 4), (-3, 9), (4, 9), (8, 4), (7, -5)), ox + x, oy + 23 * k + 1, k, "bowed head", 9.0, 2.6)
        bar(f, at(ox + x, oy + 21 * k + 1, z + 8), at(ox + x + 1, oy + 12 * k, z + 9), 3.0, 3.4, "bill tucked down", 4.6)
        for s in (-1.0, 1.0):
            bar(f, at(ox + x + s * 5, oy - 31 * k, z + 4), at(ox + x + s * 5 + 0.1, oy - 31 * k - 1, z + 4), 7.0, 8.0, "foot", 5.0)
    bar(f, at(ox - 48, oy - 37), at(ox + 48, oy - 37), 4.6, 14.0, "ice", 7.0)
    for x, y in ((-44, 26), (-26, 42), (25, 43), (46, 22)):
        snow(ox + x, oy + y)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ColdOutside": (cold_outside, "Four ways to keep warm: a fox under its own brush, a bird puffed into a ball, a macaque in a hot spring and three penguins.", "Close the door. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
