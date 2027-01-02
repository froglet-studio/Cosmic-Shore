#!/usr/bin/env python3
"""A fishing spider standing on the water with a fish in its jaws."""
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


def holds_the_roof_down(seed=0):
    """A fishing spider with a fish, seen from above: the spider on the water, its eight long legs spread, a ring of
    ripples round the tip of each, its long oval belly behind, and in its jaws at the front a small fish."""
    f = Figure()
    def oval(cx, cy, a, b, part, z, step=5.4):
        for j in range(int(-b / step), int(b / step) + 1):
            w = a * math.sqrt(max(0.0, 1.0 - (j * step / b) ** 2))
            for i in range(int(-w / step), int(w / step) + 1):
                q = 1.0 - (i * step / a) ** 2 - (j * step / b) ** 2
                f.plate(at(cx + i * step, cy + j * step, z + 7.0 * math.sqrt(max(0.0, q))), NEAR, UP, (step * 0.92, 5.0, step * 0.92), part)
    oval(0.0, -42.0, 17.0, 27.0, "belly", 8.0, 4.4)
    oval(0.0, 4.0, 14.0, 15.0, "body", 8.0, 4.4)
    for g in (-1.0, 1.0):
        chain(f, ((g * 4.0, 20.0, 12.0), (g * 7.0, 34.0, 10.0)), 6.0, 4.0, "jaw", 6.0, step=4.6)
        for k, (kx, ky, tx, ty) in enumerate(((30, 30, 50, 78), (42, 20, 84, 34), (40, -6, 84, -20), (26, -30, 52, -76))):
            y0 = 14.0 - 6.6 * k
            chain(f, ((g * 12.0, y0, 9.0), (g * kx, ky, 22.0), (g * 0.5 * (kx + tx) * 1.06, 0.5 * (ky + ty) + 3.0, 13.0), (g * tx, ty, 1.0)), 6.4, 3.0, "leg", 5.0, step=5.8)
            for r, m in ((9.0, 9), (16.0, 14)):
                for i in range(m):
                    a = TAU * i / m
                    f.plate(at(g * tx + r * math.cos(a), ty + r * 0.96 * math.sin(a), -3.0), NEAR, at(-math.sin(a), math.cos(a)), (2.4, 2.4, TAU * r / m * 0.8), "ripple")
    fish = ((-26, 1), (-18, 7), (-6, 9), (8, 6), (17, 2.4), (28, 11), (25, 0), (28, -10), (17, -2.4), (6, -7), (-8, -8), (-19, -5))
    shape(f, fish, 0.0, 46.0, 1.3, "fish", 4.0, 3.4, holes=((-17, 1.6, 3.4),))
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HoldsTheRoofDown": (holds_the_roof_down, "A fishing spider standing on the water with a fish in its jaws.", "It feels for footsteps on the far side of the ceiling. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
