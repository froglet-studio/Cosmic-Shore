#!/usr/bin/env python3
"""An armadillo above her four pups, all exactly alike."""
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


def four_of_the_same(seed=0):
    """A nine-banded armadillo and her four pups: the mother side on along the top, a domed shell in two plates with nine
    bands between, long ears, a pointed snout, a ringed tail; under her in one row four small armadillos exactly alike."""
    f = Figure()
    dome = ((-40, -10), (-42, 2), (-36, 16), (-22, 26), (0, 30), (22, 25), (36, 12), (41, -4), (40, -12), (10, -14), (-20, -14))
    head = ((-34, 10), (-42, 16), (-54, 13), (-68, -1), (-82, -13), (-81, -20), (-66, -20), (-50, -17), (-36, -12))
    def one(cx, cy, k, step, bands, thick, way=1.0):
        def p(x, y, z=0.0):
            return (cx + way * k * x, cy + k * y, k * z)
        shape(f, head, cx, cy, k, "head", 4.0, 2.8 if k > 0.7 else 2.6, holes=((-54, 3, 2.8),) if k > 0.7 else (), flip=way)
        n = bands + 6
        for i in range(n):                                                 # hoops over the back: fore plate, bands, hind plate
            x = -40.0 + 80.0 * (i + 0.5) / n
            top = 30.0 * max(0.0, 1.0 - abs(x / 45.0) ** 2.6) ** 0.5
            band = 3 <= i < 3 + bands
            r = top + (1.6 if band and i % 2 else 0.0)
            m = 15 if k > 0.7 else 7
            for j in range(m):
                a = math.radians(-32.0 + 244.0 * (j + 0.5) / m)
                o = UP * math.sin(a) + NEAR * math.cos(a) * 0.62
                f.plate(at(*p(x, 0.0)) + o * (k * r), W.unit(UP * math.sin(a) * 0.62 + NEAR * math.cos(a)), RIGHT, (1.9 * k * r / m * 1.7, thick, 80.0 * k / n * (0.7 if band else 0.94)), "shell")
        for z in (6.0, -6.0):                                              # ears, up like a hare's
            chain(f, (p(-42, 11, z), p(-41, 24, 1.4 * z), p(-37, 35, 1.6 * z)), 7.0 * k, 4.0 * k, "ear", 3.0, step=max(4.0, 6.0 * k))
        for x, d in ((-27.0, -4.0), (24.0, 5.0)):
            for z in (10.0, -10.0):
                sx = x + (5.0 if z < 0 else -3.0)
                chain(f, (p(sx, -10, z), p(sx + d * 0.4, -20, z), p(sx + d - 5.0, -29, z)), 9.0 * k, 6.0 * k, "leg", 7.0 * k, step=max(4.0, 6.0 * k))
        chain(f, (p(40, -4), p(54, -14), p(68, -22), p(92 if k > 0.7 else 76, -25)), 9.0 * k, 2.4 * k, "tail", 8.0 * k, step=max(3.6, 5.4 * k))
    one(2.0, 46.0, 0.9, 4.4, 9, 4.0)
    for i in range(4):
        one((-66.0, -23.0, 25.0, 68.0)[i], -45.0, 0.28, 2.7, 5, 2.6, way=(-1.0, 1.0)[i % 2])
    for y, n in ((18.0, 27), (-55.0, 27)):
        for m in range(n):
            f.plate(at(-84.0 + 6.5 * m, y, 0.0), UP, RIGHT, (30.0, 4.0, 6.1), "ground")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourOfTheSame": (four_of_the_same, "An armadillo above her four pups, all exactly alike.", "She lays by one egg and has four of whoever is in it, every single time. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
