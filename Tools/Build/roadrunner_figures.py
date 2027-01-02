#!/usr/bin/env python3
"""A roadrunner with its crest up facing a coiled rattlesnake."""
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


def too_quick_for_a_snake(seed=0):
    """A roadrunner and a rattlesnake: the bird side on at the left, leaning in, shaggy crest up, long straight bill
    open, wings half spread, a very long tail cocked up behind, long strong legs in a stride; at the right the snake
    in a coil with its neck drawn back in an S, wide head, mouth open, rattle standing up; a cactus behind."""
    f = Figure()
    bird = ((-47, 22), (-38, 13), (-24, 6), (-8, 0), (6, 1), (15, 8), (20, 20), (25, 28), (33, 30), (56, 33), (33, 36), (56, 39), (34, 41), (28, 45), (20, 52), (10, 57), (12, 49), (3, 53), (7, 45), (-1, 46), (6, 38), (5, 28), (-4, 23), (-18, 22), (-32, 28), (-50, 48), (-68, 72), (-75, 68), (-60, 42))
    shape(f, bird, -26.0, -2.0, 0.92, "roadrunner", 7.0, 3.8, holes=((23, 38, 4.4),))
    f.plate(at(-26.0 + 0.92 * 23.0, -2.0 + 0.92 * 38.0, 4.0), NEAR, UP, (3.0, 3.0, 3.0), "eye")
    for z in (8.0, -8.0):
        for j in range(4):
            a, b = at(-24.0 - 3 * j, 16.0 - 3 * j, z), at(-42.0 - 8 * j, 34.0 - 9 * j, 2.6 * z)
            bar(f, a, b, 6.0, 5.0, "wing", 5.6)
    for pts in (((-28, -2, 5), (-20, -18, 6), (-32, -32, 6), (-26, -48, 6)), ((-34, 0, -5), (-46, -14, -6), (-60, -20, -6), (-70, -32, -6))):
        chain(f, pts, 5.4, 4.0, "leg", 5.0, step=4.8)
        x, y, z = pts[-1]
        for d in ((10.0, -1.0), (-8.0, -1.0), (9.0, 3.0)):
            f.plate(at(x + 0.5 * d[0], y + 0.5 * d[1], z + 0.8 * d[1]), NEAR, W.unit(at(*d)), (2.6, 3.0, 9.0), "foot")
    for j, (r, y) in enumerate(((27.0, -44.0), (21.0, -35.0), (14.0, -27.0))):   # the coil
        n = round(TAU * r / 6.0)
        for i in range(n):
            a = TAU * i / n
            f.plate(at(52.0 + r * math.cos(a), y + 2.0 * a / TAU, 0.8 * r * math.sin(a)), W.unit(at(math.cos(a), 0.0, math.sin(a))), W.unit(at(-math.sin(a), 0.0, 0.8 * math.cos(a))), (8.6, 7.0, 5.4), "coil")
    chain(f, ((60, -24, 6), (72, -14, 6), (73, 2, 6), (63, 9, 6), (56, 8, 6)), 9.0, 7.0, "snake neck", 8.0, step=4.4)
    for h in (1.0, -1.0):
        jaw = ((12, 0), (12, 6 * h), (4, 10 * h), (-10, 13 * h), (-15, 11 * h), (-6, 4 * h))
        shape(f, jaw, 46.0, 9.0, 0.95, "snake head", 8.0, 3.0)
    for g in (0.0, 1.0):
        chain(f, ((34 + 4 * g, 19, 6), (33 + 4 * g, 12, 6)), 1.8, 1.6, "fang", 1.8, step=4.0)
    chain(f, ((78, -40, 4), (86, -30, 4), (87, -18, 4), (87, -2, 4)), 4.6, 6.6, "rattle", 5.0, step=4.4)
    for m in range(25):
        f.plate(at(-94.0 + 7.6 * m, -53.0 + 1.4 * math.sin(1.7 * m)), UP, RIGHT, (60.0, 5.0, 7.0), "ground")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TooQuickForASnake": (too_quick_for_a_snake, "A roadrunner with its crest up facing a coiled rattlesnake.", "The snake is fast. That is not the same as fast enough. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
