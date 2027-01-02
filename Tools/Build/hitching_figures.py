#!/usr/bin/env python3
"""A shark with its passengers."""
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


def a_free_ride():
    """A shark with its passengers: the shark side on with its tall back fin, five gill slits and a tail longer above than below, three remoras hanging by the tops of their heads under its belly, and two small striped pilot fish swimming above its back."""
    f = Figure()
    shark = ((-88, 14), (-74, 24), (-52, 33), (-28, 38), (-16, 38), (-2, 64), (6, 62), (6, 37), (28, 31), (50, 23), (64, 17), (78, 38), (92, 56), (86, 30), (80, 12), (84, -6), (72, 2), (60, 8), (40, 6), (14, 2), (-14, 0), (-40, 1), (-60, 5), (-74, 8), (-64, 14))
    Y = 0.0
    shape(f, shark, 0.0, Y, 1.0, "shark", 14.0, 5.2, ((-66.0, 21.5, 3.0),), 1.0)
    for g in (-1.0, 1.0):
        chain(f, ((-30.0, 8.0, 14.0 * g), (-20.0, -8.0, 24.0 * g), (-6.0, -22.0, 32.0 * g)), 16.0, 7.0, "fin", 4.0, 6.0)
        for i in range(5):
            bar(f, at(-51.0 + 4.6 * i, 12.0, 18.4 * g), at(-49.0 + 4.6 * i, 27.0, 18.4 * g), 1.8, 2.0, "gill", 8.0)
    rem = ((-22, 6), (-6, 6), (4, 4), (16, 2), (26, 7), (24, 0), (26, -7), (16, -3), (2, -7), (-12, -7), (-20, -4), (-24, 1))
    for x, y in ((16.0, -9.6), (59.0, -5.0), (-48.0, -8.4)):
        shape(f, rem, x, y, 0.95, "remora", 4.0, 3.6, (), 1.0)
        for i in range(4):
            f.plate(at(x - 14.0 + 4.0 * i, y + 7.4, 0.0), UP, RIGHT, (8.0, 2.4, 2.6), "disc")
    pil = ((-12, 1), (-5, 6), (6, 5), (13, 1), (20, 7), (18, 0), (20, -7), (13, -1), (6, -5), (-5, -5))
    for x, y in ((-60.0, 57.0), (36.0, 56.0)):
        for q in range(len(pil)):
            (x0, y0), (x1, y1) = pil[q], pil[(q + 1) % len(pil)]
            bar(f, at(x + x0, y + y0), at(x + x1, y + y1), 2.6, 6.0, "pilot", 6.4)
        for i in range(3):
            f.plate(at(x - 4.0 + 5.4 * i, y + 0.4, 0.0), NEAR, UP, (2.6, 5.0, 7.0), "stripe")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AFreeRide": (a_free_ride, "A shark with three remoras hanging on below and two striped pilot fish above its back.", "Fare paid in good manners. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
