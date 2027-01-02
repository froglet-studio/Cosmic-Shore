#!/usr/bin/env python3
"""Four flowers to count: a trillium with three petals, a poppy with four, a wild rose with five and a lily with six."""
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



def loves_me_loves_me_not(seed=0):
    """Four flowers told by counting their petals, faces to you, two over two, each on a stalk: a trillium with three
    broad ones and three narrow sepals between; a poppy with four overlapping; a wild rose with five notched ones; and a
    lily with six long pointed ones and six long stamens."""
    f = Figure()

    def petal(ox, oy, a, side, part="petal", deep=3.0, z=0.0, step=3.6):
        c, s = math.cos(a - math.pi / 2), math.sin(a - math.pi / 2)
        if z:
            pts = [(ox + p * c - q * s, oy + p * s + q * c) for p, q in side]
            rim(f, pts, part, 3.4, 4.0, z=z, step=5.4)
            return
        shape(f, [(p * c - q * s, p * s + q * c) for p, q in side], ox, oy, 1.0, part, deep, step)

    def stalk(ox, oy, L, leaves=((0.6, 1), (0.75, -1))):
        chain(f, ((ox, oy, -4), (ox + 2, oy - 0.5 * L, -4), (ox, oy - L, -4)), 4.6, 4.6, "stalk", 4.0, step=5.6)
        for q, s in leaves:
            y = oy - q * L
            chain(f, ((ox + s * 2, y, -4), (ox + s * 13, y + 9, -4), (ox + s * 24, y + 8, -4)), 7.0, 3.0, "leaf", 3.4, step=5.4)
    # three
    ox, oy = -56.0, 70.0
    stalk(ox, oy - 8, 58, ((0.55, 1), (0.55, -1)))
    for i in range(3):
        a = math.pi / 2 + TAU * i / 3
        petal(ox, oy, a, ((0, 7), (-12, 16), (-15, 26), (-9, 36), (0, 43), (9, 36), (15, 26), (12, 16)))
        b = a + math.pi / 3
        chain(f, ((ox + 9 * math.cos(b), oy + 9 * math.sin(b), -5), (ox + 33 * math.cos(b), oy + 33 * math.sin(b), -5)), 6.4, 2.6, "narrow sepal", 3.0, step=5.2)
    for i in range(6):
        a = TAU * i / 6
        f.plate(at(ox + 4.6 * math.cos(a), oy + 4.6 * math.sin(a), 5), NEAR, at(math.cos(a), math.sin(a)), (2.8, 6.0, 5.6), "heart of the flower")
    # four
    ox, oy = 56.0, 74.0
    stalk(ox, oy - 12, 50, ((0.7, 1),))
    for i in range(4):
        a = math.pi / 4 + TAU * i / 4
        petal(ox, oy, a, ((-5, 9), (-19, 18), (-23, 30), (-13, 38), (0, 40), (13, 38), (23, 30), (19, 18), (5, 9)), step=3.9)
    f.plate(at(ox, oy, 6), NEAR, UP, (9.0, 8.0, 9.0), "poppy's button")
    for i in range(14):
        a = TAU * i / 14
        f.plate(at(ox + 10 * math.cos(a), oy + 10 * math.sin(a), 7), NEAR, at(math.cos(a), math.sin(a)), (1.8, 2.4, 5.0), "stamen")
    # five
    ox, oy = -56.0, -46.0
    stalk(ox, oy - 12, 52, ((0.7, 1), (0.8, -1)))
    for i in range(5):
        a = math.pi / 2 + TAU * i / 5
        petal(ox, oy, a, ((0, 9), (-10, 17), (-15, 28), (-10, 36), (-3, 37), (0, 32), (3, 37), (10, 36), (15, 28), (10, 17)))
    for i in range(12):
        a = TAU * i / 12
        f.plate(at(ox + 6 * math.cos(a), oy + 6 * math.sin(a), 5), NEAR, at(math.cos(a), math.sin(a)), (2.0, 3.0, 6.0), "stamen")
    # six
    ox, oy = 56.0, -52.0
    stalk(ox, oy - 8, 56, ((0.75, -1),))
    for i in range(6):
        a = math.pi / 2 + TAU * i / 6
        petal(ox, oy, a, ((0, 8), (-7, 16), (-9, 26), (-6, 36), (0, 46), (6, 36), (9, 26), (7, 16)), deep=1.0, step=3.3)
        b = a + math.pi / 6
        chain(f, ((ox + 3 * math.cos(b), oy + 3 * math.sin(b), 4), (ox + 19 * math.cos(b), oy + 19 * math.sin(b), 12)), 1.8, 1.6, "long stamen", 1.8, step=5.4)
        f.plate(at(ox + 21 * math.cos(b), oy + 21 * math.sin(b), 13), NEAR, at(-math.sin(b), math.cos(b)), (3.0, 3.0, 8.0), "anther")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LovesMeLovesMeNot": (loves_me_loves_me_not, "Four flowers to count: a trillium with three petals, a poppy with four, a wild rose with five and a lily with six.", "Check before you start. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
