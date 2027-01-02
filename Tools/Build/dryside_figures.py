#!/usr/bin/env python3
"""A cactus before and after rain, and a mountain with rain on one side."""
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


def drinks_for_a_year():
    """What rain does to a cactus, two saguaros side by side, each with a slice cut across it lying above: at the left a sun over a thin one, its ribs drawn deep and sharp and its slice a star with a small middle; at the right a cloud raining over the same one swollen, its ribs nearly smooth and its slice a wide round wheel; both have two arms bent up and thin roots spread flat under the ground."""
    f = Figure()
    def slice_(X, Y, r0, r1):
        P = []
        for k in range(16):
            a = 2.0 * math.pi * k / 16
            r = r1 if k % 2 == 0 else r0
            P.append((r * math.cos(a), r * math.sin(a)))
        shape(f, tuple(P), X, Y, 1.0, "slice", 4.0, 4.0, ((0.0, 0.0, 5.0),), 1.0)
    def trunk(x, y0, y1, r, deep, part):
        n = max(2, round((y1 - y0) / 9.0))
        for i in range(n):
            y = y0 + (y1 - y0) * (i + 0.5) / n
            k = 1.0 if i < n - 1 else 0.72
            for j in range(8):                                           # ribs: near ones stand out, the ones between lie back
                a = 2.0 * math.pi * j / 8 + math.pi / 8
                o = RIGHT * math.cos(a) + NEAR * math.sin(a)
                f.plate(at(x, y) + o * (r * k), o, UP, (r * k * (0.70 if not deep else 0.34), 3.0, (y1 - y0) / n * 0.94), part)
                if deep:
                    b = a + math.pi / 8
                    q = RIGHT * math.cos(b) + NEAR * math.sin(b)
                    f.plate(at(x, y) + q * (r * k * 0.62), q, UP, (r * k * 0.30, 2.4, (y1 - y0) / n * 0.94), part)
    for X, wet in ((-48.0, False), (48.0, True)):
        r = 15.0 if wet else 10.0
        trunk(X, -66.0, 40.0, r, not wet, "trunk")
        for g, y, top in ((-1.0, -26.0, 22.0), (1.0, -14.0, 30.0)):
            x = X + g * (r + (17.0 if wet else 14.0))
            chain(f, ((X + g * r, y, 0.0), (x, y, 0.0)), 9.0 if wet else 6.0, 9.0 if wet else 6.0, "arm", 9.0 if wet else 6.0, 6.0)
            trunk(x, y - 3.0, top, 0.56 * r, not wet, "arm")
        for g in (-1.0, 1.0):                                            # roots: wide and flat
            chain(f, ((X + 5.0 * g, -74.0, 0.0), (X + 20.0 * g, -80.0, 0.0), (X + 43.0 * g, -83.0, 0.0)), 3.6, 1.8, "root", 3.0, 7.0)
            chain(f, ((X + 3.0 * g, -76.0, 0.0), (X + 12.0 * g, -92.0, 0.0), (X + 27.0 * g, -98.0, 0.0)), 3.0, 1.8, "root", 3.0, 7.0)
        for i in range(10):
            f.plate(at(X - 40.5 + 9.0 * i, -70.0, 0.0), UP, RIGHT, (24.0, 4.0, 8.4), "ground")
    slice_(-73.0, 66.0, 9.0, 21.0)
    slice_(24.0, 66.0, 18.0, 20.5)
    shape(f, tuple((11.0 * math.cos(2 * math.pi * k / 14), 11.0 * math.sin(2 * math.pi * k / 14)) for k in range(14)), -26.0, 88.0, 1.0, "sun", 5.0, 4.4, (), 1.0)
    for k in range(12):
        u = at(math.cos(2 * math.pi * k / 12), math.sin(2 * math.pi * k / 12))
        bar(f, at(-26.0, 88.0) + u * 15.0, at(-26.0, 88.0) + u * 21.0, 2.8, 3.0, "ray", 8.0)
    for x, y, q in ((60.0, 92.0, 9.0), (74.0, 97.0, 12.0), (89.0, 92.0, 9.0)):
        puffs(f, x, y, 0.0, q, "cloud", 6.0)
    for i in range(5):
        for j in range(2):
            f.plate(at(59.0 + 7.6 * i - 3.0 * j, 76.0 - 12.0 * j), NEAR, W.unit(at(-0.3, -1.0)), (2.4, 3.0, 7.0), "rain")
    lit(f, clear=12.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def all_on_one_side():
    """Why there is a desert behind a mountain: the sea at the left, a high peak in the middle, heavy cloud and rain on its sea side over a slope thick with fir trees, and on its far side a bare slope with nothing falling, a sun over it and two cactuses standing on the flat."""
    f = Figure()
    S = ((-98.0, -58.0), (-70.0, -56.0), (-44.0, -28.0), (-14.0, 12.0), (4.0, 34.0), (26.0, 2.0), (46.0, -34.0), (62.0, -52.0), (98.0, -56.0))
    def line(x):
        for (a, b), (c, d) in zip(S, S[1:]):
            if a <= x <= c:
                return b + (d - b) * (x - a) / (c - a)
        return -58.0
    side = [p for p in S[1:-1]] + [(62.0, -84.0), (-70.0, -84.0)]
    shape(f, tuple(side), 0.0, 0.0, 1.0, "rock", 7.0, 5.6, ((0.0, 0.0, 14.0),), 1.0)
    for i in range(6):                                                   # the flat behind
        f.plate(at(66.0 + 6.4 * i, -57.0, 0.0), UP, RIGHT, (24.0, 5.0, 6.0), "sand")
    for j in range(3):                                                   # the sea, in waves
        for i in range(5):
            f.plate(at(-98.0 + 6.4 * i, -62.0 - 7.0 * j + 1.8 * (-1) ** (i + j)), NEAR, W.unit(at(1.0, 0.28 * (-1) ** (i + j))), (3.2, 22.0, 6.9), "sea")
    for x in (-62.0, -50.0, -38.0, -27.0, -16.0):                        # firs
        y = line(x) + 3.0
        f.plate(at(x, y + 1.0, 5.0), NEAR, UP, (3.0, 4.0, 6.0), "fir")
        for k, w in enumerate((12.0, 9.0, 5.4)):
            f.plate(at(x, y + 6.5 + 5.6 * k, 5.0), NEAR, UP, (w, 5.0, 5.2), "fir")
    for x, y, q in ((-60.0, 58.0, 11.0), (-43.0, 66.0, 15.0), (-22.0, 70.0, 15.0), (-4.0, 65.0, 10.0)):
        puffs(f, x, y, 0.0, q, "cloud", 6.4)
    for i in range(6):
        for j in range(4):
            x = -52.0 + 8.6 * i - 3.4 * j
            y = 42.0 - 13.0 * j
            if y > line(max(-97.0, x)) + 24.0:
                f.plate(at(x, y), NEAR, W.unit(at(-0.3, -1.0)), (2.6, 3.0, 7.4), "rain")
    shape(f, tuple((11.0 * math.cos(2 * math.pi * k / 14), 11.0 * math.sin(2 * math.pi * k / 14)) for k in range(14)), 60.0, 50.0, 1.0, "sun", 5.0, 4.4, (), 1.0)
    for k in range(12):
        u = at(math.cos(2 * math.pi * k / 12), math.sin(2 * math.pi * k / 12))
        bar(f, at(60.0, 50.0) + u * 15.0, at(60.0, 50.0) + u * 21.0, 2.8, 3.0, "ray", 8.0)
    for x, k in ((74.0, 1.0), (92.0, 0.75)):
        chain(f, ((x, -54.0, 3.0), (x, -54.0 + 32.0 * k, 3.0)), 6.0 * k, 6.0 * k, "cactus", 6.0, 6.0)
        for g, y in ((-1.0, 12.0), (1.0, 16.0)):
            chain(f, ((x + 3.0 * g, -54.0 + y * k, 3.0), (x + 8.4 * g * k, -54.0 + y * k, 3.0), (x + 8.4 * g * k, -54.0 + (y + 11.0) * k, 3.0)), 3.8, 3.8, "cactus", 4.0, 5.0)
    lit(f, clear=12.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "DrinksForAYear": (drinks_for_a_year, "A saguaro in the dry and after rain, with a slice of each above it.", "One wet night, and a year to spend it. Each element is its own plant."),
    "AllOnOneSide": (all_on_one_side, "A mountain by the sea: rain and firs on one side, sun and cactuses on the other.", "The clouds never get over it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
