#!/usr/bin/env python3
"""What is inside a fish, drawn in its outline: the bag of air that keeps it afloat, backbone, gills, heart and gut."""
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



def rim(f, pts, part, w=4.4, thick=6.0, z=0.0, step=5.6, closed=True):
    """Only the edge of a shape, so that what is inside shows."""
    P = list(pts) + ([pts[0]] if closed else [])
    chain(f, [(x, y, z) for x, y in P], w, w, part, thick, step=step)




def neither_up_nor_down(seed=0):
    """What is inside a fish: the fish side on, facing right, drawn only as an edge with its fins, and in it the long pale bag
    of air under the backbone that keeps it afloat, the backbone itself, feathery gills behind the head, a small heart, and
    a looped gut."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.94 * (0.80 * RIGHT * float(p @ RIGHT) + 1.12 * UP * float(p @ UP) + NEAR * float(p @ NEAR)) + UP * 2.0, n, a, tuple(0.90 * v for v in s), part)
    edge = ((94, 4), (82, 20), (60, 34), (30, 42), (-6, 40), (-38, 26), (-60, 12), (-68, 10), (-94, 36), (-88, 2), (-94, -34), (-68, -8), (-60, -10), (-36, -26), (0, -38), (34, -38), (62, -28), (82, -12))
    rim(f, edge, "fish", 5.0, 8.0)
    for i in range(8):                                                    # back fin
        x = 34 - 8.6 * i
        y = 45 - 0.010 * (x + 6) ** 2
        chain(f, ((x, y, 0), (x - 9, y + 25 - 1.4 * i, 0)), 3.0, 2.0, "fin ray", 2.8, step=5.2)
    for i in range(5):
        x = -14 - 6.4 * i
        chain(f, ((x, -37 + 0.52 * (-14 - x), 0), (x - 10, -54 + 0.5 * (-14 - x), 0)), 3.0, 2.0, "fin ray", 2.8, step=5.0)
    for i in range(5):
        chain(f, ((36 - 4 * i, -42, 5), (26 - 8 * i, -60 + i, 8)), 3.0, 2.0, "fin ray", 2.8, step=5.0)
    orb(f, 74, 10, 4, 6.0, "eye")
    f.plate(at(75, 10, 12), NEAR, UP, (4.0, 3.0, 4.0), "pupil")
    for i in range(17):                                                   # backbone
        x = 50 - 6.6 * i
        y = 31.0 - 0.0021 * (x - 30) ** 2 - 0.04 * (30 - x)
        f.plate(at(x, y, 0), NEAR, RIGHT, (5.0, 5.0, 5.4), "backbone")
        if i > 1:
            bar(f, at(x, y + 3, 0), at(x - 4, y + min(9.0, 4 + 0.6 * i), 0), 1.8, 2.0, "spine", 4.6)
    bag = [(-4 + 36.0 * math.cos(TAU * k / 18), 14 + 8.4 * math.sin(TAU * k / 18)) for k in range(18)]
    shape(f, bag, 0.0, 0.0, 1.0, "air bag", 6.0, 3.6)
    for i in range(4):                                                    # gills
        x = 58 - 5.4 * i
        chain(f, ((x + 2, 14, 2), (x - 3, 2, 3), (x + 1, -12, 2)), 3.4, 3.4, "gill", 4.0, step=4.2)
    orb(f, 40, -20, 0, 6.6, "heart")
    chain(f, ((30, -4, 0), (22, -14, 0), (8, -17, 0), (-10, -16, 0), (-24, -15, 0), (-27, -21, 0), (-16, -24, 0), (6, -25, 0), (18, -29, 0), (4, -33, 0), (-10, -32, 0)), 4.4, 3.2, "gut", 4.4, step=4.8)
    del f.plate
    lit(f, clear=12.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HoldsItsBreathForLife": (neither_up_nor_down, "What is inside a fish, drawn in its outline: the bag of air that keeps it afloat, backbone, gills, heart and gut.", "Up a little, down a little, no effort at all. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
