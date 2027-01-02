#!/usr/bin/env python3
"""Ants between their nest and a slice of melon: a crowd on the short way round a stone, two on the long one."""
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




def shorter_way(seed=0):
    """How ants find the shortest way, seen from above: at the left a nest, a round heap with a hole in it; at the right a
    slice of fruit; between them a stone, and two ways round it, a short one below, thick with ants nose to tail in both
    directions, and a long one above with two lost ants on it."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.88 * p + RIGHT * 7, n, a, tuple(0.88 * v for v in s), part)
    def ant(x, y, a, k=1.0, z=4.0):
        d, o = at(math.cos(a), math.sin(a)), at(-math.sin(a), math.cos(a))
        c = at(x, y, z)
        for s, w, L in ((5.4, 4.6, 4.4), (0.8, 3.0, 4.8), (-5.2, 5.4, 6.6)):
            f.plate(c + d * s * k, NEAR, d, (w * k, 4.4 * k, L * k), "ant")
        for g in (-1.0, 1.0):
            for h, e in ((3.0, 0.8), (0.8, 0.0), (-1.4, -0.8)):
                bar(f, c + d * h * k + o * 1.8 * g * k, c + (d * (h + 3.6 * e) + o * 8.4 * g) * k, 1.5 * k, 1.8, "ant's leg", 9.0)
            bar(f, c + d * 7.6 * k + o * g * k, c + d * 12.4 * k + o * g * 4.4 * k, 1.3 * k, 1.6, "feeler", 9.0)
    for r, n in ((22.0, 20), (17.0, 16), (12.0, 11)):                     # the nest
        for i in range(n):
            a = TAU * i / n
            u = at(math.cos(a), math.sin(a))
            f.plate(at(-82.0, 0.0, 16.0 - 0.72 * r) + u * r, W.unit(NEAR + u * 0.8), at(-math.sin(a), math.cos(a)), (6.0, 3.4, TAU * r / n * 0.86), "nest")
    fruit = [(26 * math.cos(math.pi * i / 12), 26 * math.sin(math.pi * i / 12)) for i in range(13)]
    b = -math.pi / 2 - 0.2
    pts = [(x * math.cos(b) - y * math.sin(b), x * math.sin(b) + y * math.cos(b)) for x, y in fruit]
    shape(f, pts, 78.0, -2.0, 1.0, "melon", 5.0, 4.0, holes=tuple((13 * math.cos(b + t), 13 * math.sin(b + t), 3.4) for t in (0.5, 1.05, 1.57, 2.1, 2.64)))
    stone = ((-40, 4), (-30, 24), (-8, 34), (18, 30), (36, 16), (40, -2), (28, -14), (2, -18), (-26, -14))
    shape(f, stone, 2.0, 24.0, 1.0, "stone", 13.0, 5.0, holes=((-2, -24, 13.0),))
    low = [(-58.0 + 112.0 * i / 6.0, -10.0 - 13.0 * math.sin(math.pi * i / 6.0)) for i in range(7)]
    for i in range(6):
        for g in (-1.0, 1.0):
            x0, y0 = low[i]
            x1, y1 = low[i + 1]
            a = math.atan2(y1 - y0, x1 - x0)
            ant((x0 + x1) / 2 + 4.0 * g, (y0 + y1) / 2 - 10.5 + 10.5 * g, a if g > 0 else a + math.pi, 0.86)
    N = 34
    for i in range(N):                                                    # the long way: dots of a trail, two ants
        t = math.pi * (1.0 - (i + 0.5) / N)
        x, y = 2.0 + 66.0 * math.cos(t), 20.0 + 62.0 * math.sin(t)
        if i in (9, 10, 11, 12, 22, 23, 24, 25):
            continue
        f.plate(at(x, y), NEAR, at(math.sin(t), -math.cos(t)), (2.8, 2.6, 3.4), "old trail")
    for i in (10.5, 23.5):
        t = math.pi * (1.0 - (i + 0.5) / N)
        ant(2.0 + 66.0 * math.cos(t), 20.0 + 62.0 * math.sin(t), t - math.pi / 2, 1.0)
    del f.plate
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TheShorterWay": (shorter_way, "Ants between their nest and a slice of melon: a crowd on the short way round a stone, two on the long one.", "Nobody measured it. The smell on it was simply fresher. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
