#!/usr/bin/env python3
"""A jewel wasp and a cockroach."""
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


def led_by_the_feeler():
    """A jewel wasp taking a cockroach home: the wasp, small and slim with a thread of a waist and folded wings, walks backwards to the right holding the end of one of the cockroach's feelers in its jaws; the cockroach follows on its own six legs, three times her size, flat and broad with a shield over its head, long spiny legs and one feeler cut short; at the right is the hole in the ground it is being led to, with a few pebbles ready beside it."""
    f = Figure()
    G = -62.0
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.9 * p, n, a, tuple(0.9 * v for v in s), part)
    for m in range(18):                                                  # the ground, with a hole in it at the right
        x = -93.0 + 11.0 * m
        if x < 74.0 or x > 92.0:
            f.plate(at(x, G - 6.0), NEAR, RIGHT, (9.0, 46.0, 10.4), "ground")
    for m in range(5):                                                   # the shaft under it, and its chamber
        for x in (69.0, 97.0):
            f.plate(at(x, G - 15.0 - 6.4 * m), NEAR, UP, (5.0, 30.0, 6.0), "shaft")
    f.plate(at(83.0, G - 46.0), NEAR, RIGHT, (6.0, 30.0, 26.0), "shaft")
    for x, y in ((102.0, 3.0), (96.0, 11.0), (107.0, 10.0)):
        f.plate(at(x - 3.0, G + y, 4.0), NEAR, UP, (9.0, 9.0, 7.4), "pebble")
    d = W.unit(at(1.0, 0.05))                                            # the cockroach, nose right
    o = at(-84.0, G + 27.0)
    for m, w in enumerate((9.0, 14.0, 17.0, 19.0, 20.0, 21.0, 21.0, 21.0, 20.0, 19.0)):
        f.plate(o + d * (6.8 * m), NEAR, d, (w, 1.7 * w, 6.4), "roach")
    for m in range(9):                                                   # wings laid over its back
        f.plate(o + d * (7.0 * m - 7.0) + UP * (12.6 - 0.12 * (m - 6) ** 2), NEAR, W.unit(d + UP * 0.04), (3.4, 30.0, 6.6), "roach wing")
    for m, w in enumerate((25.0, 24.0, 17.0)):                           # the shield
        f.plate(o + d * (70.0 + 6.2 * m) + UP * 1.0, NEAR, d, (w, 34.0 - 5.0 * m, 5.8), "shield")
    f.plate(o + d * 90.5 - UP * 3.0, NEAR, d, (12.0, 14.0, 7.6), "head")
    f.plate(o + d * 90.5 - UP * 1.0 + NEAR * 9.0, NEAR, UP, (6.0, 4.0, 6.0), "eye")
    for a, b, c in ((14.0, -10.0, -20.0), (38.0, 26.0, 18.0), (60.0, 72.0, 78.0)):
        for z, q in ((17.0, 0.0), (-17.0, 6.0)):
            p = o + d * (a + q)
            x0, y0 = float(p @ RIGHT), float(p @ UP)
            chain(f, ((x0, y0 - 8.0, 0.8 * z), (x0 + b - a, y0 - 14.0, 1.3 * z), (x0 + c - a, G + 1.0, 1.3 * z)), 5.4, 3.4, "leg", 4.6, step=5.6)
            for j in range(2):
                f.plate(at(x0 + b - a + (c - b) * (0.3 + 0.35 * j) + 3.4, y0 - 17.0 - 6.0 * j, 1.3 * z), NEAR, W.unit(at(1.0, -0.6)), (2.0, 2.0, 5.0), "spine")
    X = at(48.0, G + 24.0)                                               # the wasp, facing left
    A = o + d * 95.0 - UP * 1.0
    ax, ay = float(A @ RIGHT), float(A @ UP)
    chain(f, ((ax, ay), (ax + 6.0, ay + 13.0), (ax + 16.0, ay + 14.0), (float(X @ RIGHT) - 19.0, float(X @ UP) + 5.0)), 3.0, 2.6, "feeler", 3.0, step=5.0)
    chain(f, ((ax, ay + 3.0, -9.0), (ax - 1.0, ay + 14.0, -9.0)), 3.0, 3.0, "feeler", 3.0, step=5.0)
    for m, w in enumerate((8.0, 10.0, 0.0, 10.0, 12.0, 10.0, 3.0, 3.0, 8.0, 11.0, 11.0, 9.0, 6.0, 3.0)):
        if w:
            f.plate(X + RIGHT * (4.4 * m - 14.0) + UP * (4.0 - 0.09 * (m - 5) ** 2), NEAR, RIGHT, (w, w, 4.1), "wasp")
    for m, w in enumerate((5.0, 8.0, 10.0, 10.0, 7.0)):
        f.plate(X + at(6.0 + 6.0 * m, 13.0 + 2.6 * m, 2.0), NEAR, W.unit(at(1.0, 0.42)), (w, 2.6, 6.0), "wing")
    for a, b in ((-1.0, -9.0), (4.0, 4.0), (9.0, 19.0)):
        x0, y0 = float(X @ RIGHT), float(X @ UP)
        for z in (6.0, -6.0):
            chain(f, ((x0 + a, y0 - 2.0, z), (x0 + b, y0 - 6.0, 1.5 * z), (x0 + 1.3 * b, G + 1.0, 1.5 * z)), 2.8, 2.4, "wasp leg", 2.8, step=5.0)
    chain(f, ((26.0, G + 34.0), (20.0, G + 46.0), (10.0, G + 48.0)), 2.6, 2.2, "wasp feeler", 2.6, step=5.0)
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LedByTheFeeler": (led_by_the_feeler, "A jewel wasp leading a cockroach to her burrow by one feeler.", "It could walk away. It has simply stopped wanting to. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
