#!/usr/bin/env python3
"""A mesa, a butte and a spire on one strip of sand, all as tall as the plain that is gone."""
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




def last_of_the_plain(seed=0):
    """What a dry plain comes to, from left to right on one strip of sand: a mesa, broad and flat-topped, with cliffs over
    a skirt of rubble; a butte, the same but taller than it is wide; and a spire, one thin finger of rock. All three
    tops at one height, with the same hard cap."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.76 * p - RIGHT * 6.0 + UP * 24.0, n, a, tuple(0.76 * v for v in s), part)
    top = 40.0
    def rock(x0, x1, part, deep):
        w = x1 - x0
        n = max(1, round(w / 7.0))
        for r in range(11):
            y = top - 9.0 * r
            jut = 2.6 if r in (0, 1, 5) else (0.0 if r % 2 else -1.2)
            m = n
            for i in range(m):
                x = x0 - jut + (w + 2 * jut) * (i + 0.5) / m
                for g in (-1.0, 1.0):
                    f.plate(at(x, y, g * (deep + jut)), NEAR * g, UP, ((w + 2 * jut) / m * 0.93, 3.4, 8.4), part)
            for s in (-1.0, 1.0):
                for z in np.arange(-deep + 3.5, deep, 7.0):
                    f.plate(at((x0 + x1) / 2 + s * (w / 2 + jut + 0.5), y, z), RIGHT * s, UP, (6.4, 3.4, 8.4), part)
        for i in range(n):
            for z in np.arange(-deep + 3.5, deep, 7.0):
                f.plate(at(x0 + w * (i + 0.5) / n, top + 4.6, z), UP, NEAR, (w / n * 0.93, 3.0, 6.6), part)
        for r in range(5):                                                # the skirt of rubble
            y, e = top - 100.0 - 6.6 * r, 4.0 + 5.4 * r
            m = max(2, round((w + 2 * e) / 7.4))
            for i in range(m):
                x = x0 - e + (w + 2 * e) * (i + 0.5) / m
                f.plate(at(x, y, deep + e * 0.7), W.unit(NEAR + UP * 0.7), RIGHT, (6.0, 3.0, 6.4), "rubble")
    rock(-72.0, -20.0, "mesa", 17.0)
    rock(16.0, 36.0, "butte", 11.0)
    rock(62.0, 70.0, "spire", 4.5)
    for i in range(23):                                                   # the sand
        for j in range(3):
            f.plate(at(-92.0 + 8.0 * i, -96.0, 30.0 - 14.0 * j), UP, RIGHT, (12.6, 2.6, 7.4), "sand")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LastOfThePlain": (last_of_the_plain, "A mesa, a butte and a spire on one strip of sand, all as tall as the plain that is gone.", "The tops are where the ground used to be. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
