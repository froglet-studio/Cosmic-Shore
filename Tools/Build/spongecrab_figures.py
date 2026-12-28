#!/usr/bin/env python3
"""A crab holding a living sponge over its back."""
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


def living_hat():
    """A sponge crab: a wide hairy crab seen from in front, two eyes on short stalks under a toothed brow, two stout claws folded before its mouth and three bent legs on each side; and on its back, held up from behind by its last pair of little legs, a great dome of living sponge that covers it like a hat, bored all over with round holes."""
    f = Figure()
    dome = [(62.0 * math.cos(math.pi * m / 14.0), 20.0 + 66.0 * math.sin(math.pi * m / 14.0)) for m in range(15)] + [(-46.0, 13.0), (46.0, 13.0)]
    pores = ((-38.0, 38.0, 5.6), (-20.0, 58.0, 6.6), (2.0, 40.0, 5.4), (4.0, 72.0, 5.6), (24.0, 56.0, 6.6), (40.0, 36.0, 5.6), (-22.0, 32.0, 4.4), (22.0, 34.0, 4.4), (-42.0, 58.0, 4.4), (42.0, 58.0, 4.4), (-14.0, 76.0, 4.0))
    shape(f, dome, 0.0, 8.0, 1.0, "sponge", 26.0, 4.4, holes=pores)
    # the crab
    shape(f, ((-42, -14), (-50, -24), (-44, -38), (-28, -46), (28, -46), (44, -38), (50, -24), (42, -14)), 0.0, 0.0, 1.0, "crab", 9.0, 4.4, holes=((-13.0, -26.0, 7.0), (13.0, -26.0, 7.0)))
    for g in (-1.0, 1.0):
        f.plate(at(g * 13.0, -26.0, 7.0), NEAR, UP, (6.4, 6.4, 6.4), "eye")
        # the claws, held up in front of the belly, points toward each other
        chain(f, ((g * 40.0, -42.0, 5.0), (g * 52.0, -56.0, 9.0), (g * 44.0, -68.0, 12.0)), 11.0, 12.0, "arm", 11.0, step=6.4)
        shape(f, ((44, -58), (30, -52), (14, -54), (4, -62), (20, -63), (24, -67), (20, -70), (6, -72), (16, -80), (32, -82), (46, -76)), 0.0, 0.0, 1.0, "claw", 8.0, 4.2, flip=g)
        for y0, x1, y1, x2, y2, z in ((-24.0, 72.0, -14.0, 90.0, -52.0, 0.0), (-32.0, 70.0, -30.0, 80.0, -66.0, 6.0), (-18.0, 70.0, 4.0, 98.0, -30.0, -8.0)):
            chain(f, ((g * 48.0, y0, z), (g * x1, y1, z), (g * x2, y2, z)), 10.0, 5.0, "leg", 8.0, step=6.4)
        chain(f, ((g * 44.0, -12.0, -10.0), (g * 58.0, 6.0, -8.0), (g * 58.0, 26.0, -4.0)), 5.0, 4.0, "hat leg", 5.0, step=5.4)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LivingHat": (living_hat, "A crab holding a living sponge over its back.", "It cut the hat to measure. The hat has gone on growing. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
