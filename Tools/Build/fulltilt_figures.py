#!/usr/bin/env python3
"""A cheetah at full stretch behind a gazelle."""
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


def turns_on_a_tail():
    """A cheetah after a gazelle, from the side: the gazelle springing away to the right, neck up, legs gathered under it and two ringed horns bent back; the cheetah behind stretched to its full length off the ground, front legs reaching far ahead and back legs far behind, spots on its side, its long tail standing out to the side like a rudder; puffs of dust where its feet left."""
    f = Figure()
    cat = ((-42, 6), (-30, 13), (-8, 11), (14, 15), (28, 19), (36, 24), (40, 28), (43, 24), (49, 23), (55, 17), (54, 12), (45, 11), (36, 5), (52, -4), (66, -11), (74, -10), (74, -15), (64, -18), (46, -11), (28, -5), (38, -14), (50, -24), (57, -24), (56, -29), (46, -29), (30, -17), (18, -5), (0, -3), (-18, -3), (-30, -4), (-44, -14), (-58, -18), (-70, -26), (-73, -21), (-62, -12), (-50, -5), (-62, -5), (-77, -11), (-79, -6), (-64, 1))
    spots = tuple((-34.0 + 10.2 * i, 2.6 + 0.09 * (i * 10.2), 2.5) for i in range(7)) + tuple((-29.0 + 10.2 * i, 7.4 + 0.10 * (i * 10.2), 2.5) for i in range(6)) + ((46.0, 18.0, 2.0),)
    shape(f, cat, -20.0, -46.0, 1.0, "cat", 6.0, 3.0, spots, 1.0)
    chain(f, ((-61.0, -36.0, 0.0), (-72.0, -20.0, 8.0), (-74.0, 0.0, 16.0), (-86.0, 10.0, 22.0)), 5.4, 5.4, "tail", 4.6, 6.0)
    buck = ((-28, 4), (-20, 11), (0, 9), (14, 12), (20, 24), (22, 36), (26, 41), (30, 40), (40, 33), (40, 29), (31, 29), (28, 18), (24, 4), (36, 2), (48, -4), (50, -9), (45, -9), (34, -5), (22, -6), (0, -6), (-14, -4), (-30, -10), (-44, -20), (-48, -17), (-36, -5))
    shape(f, buck, 58.0, 9.0, 0.92, "buck", 5.0, 3.7, ((30.0, 35.0, 1.7),), 1.0)
    for g in (-1.0, 1.0):
        chain(f, ((81.0, 47.0, 3.0 * g), (75.0, 57.0, 4.0 * g), (75.0, 68.0, 6.0 * g), (79.0, 74.0, 7.0 * g)), 3.4, 2.4, "horn", 3.4, 4.0)
    f.plate(at(30.0, 18.0), NEAR, W.unit(at(-0.5, 1.0)), (3.4, 4.0, 8.0), "buck")
    for i in range(20):
        f.plate(at(-85.0 + 9.0 * i, -84.0, 0.0), UP, RIGHT, (24.0, 4.0, 8.4), "ground")
    for x, r in ((-88.0, 6.0), (-74.0, 5.0), (30.0, 4.0)):
        for k in range(5):
            a = 0.3 + 0.6 * k
            f.plate(at(x + r * math.cos(a), -78.0 + r * math.sin(a), 4.0), NEAR, at(-math.sin(a), math.cos(a)), (3.4, 4.0, 3.4), "dust")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TurnsOnATail": (turns_on_a_tail, "A cheetah at full stretch behind a leaping gazelle.", "Three seconds more and it must stop. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
