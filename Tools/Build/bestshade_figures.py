#!/usr/bin/env python3
"""A calf under its mother."""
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


def elephant(f, x0, y0, k, part, trunk, legs, z0=0.0):
    """An elephant side on, facing right, its feet on y0."""
    back = ((-44.0, 50.0, 78.0), (-37.0, 42.0, 88.0), (-30.0, 40.0, 93.0), (-23.0, 40.0, 95.0), (-16.0, 40.0, 95.0), (-9.0, 40.0, 94.0), (-2.0, 40.0, 93.0), (5.0, 41.0, 92.0), (12.0, 43.0, 92.0), (19.0, 46.0, 93.0), (26.0, 50.0, 90.0))
    for x, lo, hi in back:
        n = 2 if (hi - lo) * k > 30.0 else 1
        for m in range(n):
            h = (hi - lo) / n
            f.plate(at(x0 + k * x, y0 + k * (lo + h * (m + 0.5)), z0), NEAR, UP, (6.8 * k, 42.0 * k, h * k * 0.985), part)
    for x, lo, hi in ((33.0, 62.0, 100.0), (40.0, 58.0, 107.0), (47.0, 57.0, 108.0), (54.0, 60.0, 104.0), (60.5, 64.0, 94.0)):
        f.plate(at(x0 + k * x, y0 + k * (lo + hi) / 2, z0), NEAR, UP, (6.6 * k, 30.0 * k, (hi - lo) * k), "head")
    for m, (lo, hi) in enumerate(((60.0, 98.0), (50.0, 101.0), (46.0, 101.0), (48.0, 98.0), (58.0, 92.0))):   # the ear, a wide flat sheet
        f.plate(at(x0 + k * (14.0 + 6.8 * m), y0 + k * (lo + hi) / 2, z0 + 24.0 * k), NEAR, UP, (6.6 * k, 4.0 * k, (hi - lo) * k), "ear")
    f.plate(at(x0 + k * 54.0, y0 + k * 86.0, z0 + 16.6 * k), NEAR, UP, (4.6 * k, 3.0 * k, 4.6 * k), "eye")
    chain(f, [(x0 + k * a, y0 + k * b) for a, b in trunk], 13.0 * k, 6.0 * k, "trunk", 11.0 * k, step=max(5.6, 8.0 * k), z=z0)
    for x, z, lean in legs:
        n = 3 if k > 0.7 else 2
        for m in range(n):
            q = (m + 0.5) / n
            f.plate(at(x0 + k * (x + lean * (1 - q)), y0 + k * 44.0 * q, z0 + z * k), NEAR, W.unit(at(-lean / 44.0, 1.0)), (14.0 * k, 14.0 * k, 44.0 * k / n * 0.985), "leg")
    chain(f, ((x0 - 47.0 * k, y0 + 76.0 * k), (x0 - 54.0 * k, y0 + 58.0 * k), (x0 - 53.0 * k, y0 + 38.0 * k)), 3.6 * k, 3.0 * k, "tail", 3.6 * k, step=max(5.0, 9.0 * k), z=z0)


def best_shade_there_is():
    """A baby elephant standing under its mother: the mother side on, very large, legs like pillars, a wide ear, her trunk curled down and in to touch the calf's head; the calf between her front and back legs, whole, the same shape small, its little trunk lifted."""
    f = Figure()
    G = -116.0
    for i in range(12):
        f.plate(at(-83.0 + 14.0 * i, G - 6.0 + 1.0 * math.sin(2.0 * i)), NEAR, UP, (13.4, 60.0, 10.0), "ground")
    k = 1.06
    X = -10.0
    elephant(f, X, G, k, "mother", ((65.0, 74.0), (71.0, 54.0), (71.0, 34.0), (64.0, 19.0), (54.0, 16.0)), ((-37.0, 13.0, -4.0), (-37.0, -13.0, 5.0), (23.0, 13.0, 3.0), (23.0, -13.0, -4.0)))
    elephant(f, X - 15.0, G, 0.38, "calf", ((64.0, 74.0), (72.0, 58.0), (80.0, 56.0), (86.0, 66.0)), ((-34.0, 12.0, -7.0), (-34.0, -12.0, 9.0), (20.0, 12.0, 8.0), (20.0, -12.0, -8.0)), 20.0)
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "BestShadeThereIs": (best_shade_there_is, "A baby elephant standing under its mother, her trunk reaching back to it.", "It moves when she does. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
