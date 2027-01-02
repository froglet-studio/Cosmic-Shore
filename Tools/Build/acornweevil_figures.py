#!/usr/bin/env python3
"""An acorn weevil with its long snout sunk in an acorn."""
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


def drills_a_nursery(seed=0):
    """An acorn weevil at work: a fat acorn hanging from its cup on an oak twig with two lobed leaves; on its side a
    small round beetle with six bent legs and a thin curved snout longer than itself, the end of it sunk in the nut."""
    f = Figure()
    cx, cy = 42.0, -12.0
    for j in range(17):                                                   # the nut
        q = (j + 0.5) / 17
        y = cy + 40.0 - 92.0 * q
        r = 36.0 * (1.0 - max(0.0, q - 0.35) ** 2 * 2.1) ** 0.5 if q < 0.98 else 4.0
        n = max(6, round(TAU * r / 8.0))
        for i in range(n):
            a = TAU * (i + 0.5 * (j % 2)) / n
            o = at(math.cos(a), 0.0, math.sin(a))
            f.plate(at(cx, y) + o * r, W.unit(o - UP * 0.5 * max(0.0, q - 0.35)), UP, (TAU * r / n * 0.92, 3.6, 5.2), "acorn")
    f.plate(at(cx, cy - 57.0), NEAR, UP, (4.0, 4.0, 9.0), "acorn")
    for j in range(6):                                                    # the scaly cup
        r, y = 41.0 * math.cos(0.24 * j) , cy + 40.0 + 40.0 * math.sin(0.24 * j) * 0.7
        n = max(6, round(TAU * r / 9.4))
        for i in range(n):
            a = TAU * (i + 0.5 * (j % 2)) / n
            o = at(math.cos(a), 0.0, math.sin(a))
            f.plate(at(cx, y) + o * r, W.unit(o + UP * 0.25 * j - UP * 0.2), UP, (7.6, 5.0, 8.0), "cup")
    chain(f, ((cx, cy + 68, 0), (cx + 2, cy + 82, 0), (cx - 20, cy + 94, 0), (-60, cy + 104, 0), (-94, cy + 98, 0)), 7.0, 6.0, "twig", 7.0, step=6.0)
    leaf = ((0, 0), (8, 8), (6, 17), (15, 16), (18, 27), (27, 23), (32, 33), (39, 26), (48, 28), (56, 16), (48, 8), (46, -3), (36, -3), (32, -14), (22, -9), (12, -13), (10, -4))
    for X, Y, a, k in ((-34.0, 88.0, 3.75, 0.95), (62.0, 78.0, 0.35, 0.6)):
        c, s = math.cos(a), math.sin(a)
        shape(f, tuple((x * c - y * s, x * s + y * c) for x, y in leaf), X, Y, k, "oak leaf", 1.5, 4.0)
    a = -0.15                                                             # the weevil, side on, heading right on the nut's left side
    c, s = math.cos(a), math.sin(a)
    X, Y = -54.0, -34.0
    def q(x, y):
        return (X + x * c - y * s, Y + x * s + y * c)
    body = ((-34, -6), (-32, 8), (-22, 19), (-6, 22), (6, 18), (12, 14), (22, 13), (28, 6), (27, -2), (18, -8), (4, -13), (-18, -14))
    shape(f, tuple(q(x, y) for x, y in body), 0.0, 0.0, 1.0, "weevil", 9.0, 3.8, holes=((*q(22, 5), 3.4),))
    P = [q(28, 1), q(38, 5), q(50, 5), q(62, 0), q(70, -8)]
    chain(f, tuple((x, y, 0.0) for x, y in P), 4.4, 3.2, "snout", 4.0, step=4.0)
    m = P[1]
    for g in (-1.0, 1.0):
        chain(f, ((m[0], m[1], 2 * g), (m[0] - 2, m[1] + 14, 5 * g), (m[0] + 12, m[1] + 20, 7 * g)), 2.4, 2.4, "feeler", 2.4, step=4.0)
        for (x0, y0), (x1, y1), (x2, y2) in (((14, -6), (26, -20), (38, -34)), ((2, -11), (6, -27), (18, -42)), ((-12, -12), (-24, -28), (-16, -46))):
            u, v, w = q(x0, y0), q(x1, y1), q(x2, y2)
            chain(f, ((*u, 5 * g), (*v, 14 * g), (*w, 13 * g)), 4.4, 3.0, "leg", 3.6, step=4.6)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "DrillsANursery": (drills_a_nursery, "An acorn weevil with its long snout sunk in an acorn.", "One hole, one egg, and the larder is all round it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
