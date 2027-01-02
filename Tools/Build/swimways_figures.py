#!/usr/bin/env python3
"""Four ways to swim: an eel ripples from side to side, a dolphin beats up and down, a turtle rows and an octopus goes by jet."""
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




def four_ways_through(seed=0):
    """Four ways to swim, two above two: an eel seen from above, its whole long body one wave from side to side; a dolphin that beats its
    tail up and down; a sea turtle rowing with its front flippers; and an octopus shooting backwards on a jet of water."""
    f = Figure()

    def way(x, y, d, L=16.0):
        a, b = at(x, y), at(x + L * math.cos(d), y + L * math.sin(d))
        bar(f, a, b, 2.8, 3.0, "which way it pushes", 4.8)
        for s in (-1.0, 1.0):
            e = d + math.pi + s * 0.6
            bar(f, b, b + at(math.cos(e), math.sin(e)) * 9, 2.8, 3.0, "which way it pushes", 4.6)
    # eel
    ox, oy = -58.0, 56.0
    pts = [(ox - 50 + 9.0 * i, oy + (15 - 0.6 * i) * math.sin(0.82 * i + 0.4), 0) for i in range(11)]
    chain(f, pts, 6.0, 13.0, "eel", 9.0, step=4.8)
    x, y = pts[-1][0], pts[-1][1]
    shape(f, ((-8, -8), (-8, 8), (4, 9), (14, 5), (18, 0), (14, -5), (4, -9)), x + 4, y, 1.0, "eel's head", 11.0, 2.9, holes=((5, 4, 1.9), (5, -4, 1.9)))
    bar(f, at(pts[0][0] - 2, pts[0][1]), at(pts[0][0] - 12, pts[0][1] - 3), 4.0, 6.0, "tail", 4.6)
    for k in (2, 6):
        way(pts[k][0], pts[k][1] + (13 if pts[k][1] > oy else -13), 1.57 if pts[k][1] > oy else -1.57, 13.0)
    # dolphin
    ox, oy = 58.0, 56.0
    shape(f, ((-36, -10), (-24, 2), (-8, 12), (12, 14), (26, 9), (40, 3), (40, -2), (26, -3), (14, -9), (-4, -8), (-22, -10), (-34, -16)), ox, oy, 1.0, "dolphin", 8.0, 3.5, holes=((22, 4, 2.2),))
    shape(f, ((-7, 0), (-12, 14), (-3, 12), (6, 0)), ox - 1, oy + 12, 1.0, "back fin", 4.0, 2.9)
    bar(f, at(ox + 12, oy - 9), at(ox + 3, oy - 22), 6.0, 3.0, "flipper", 5.0)
    for z in (9.0, -9.0):
        bar(f, at(ox - 34, oy - 13, 0), at(ox - 47, oy - 16, z * 1.3), 6.0, 3.4, "tail fluke, lying flat", 5.0)
    way(ox - 42, oy + 2, 1.5)
    way(ox - 42, oy - 28, -1.5)
    # turtle from above
    ox, oy = -58.0, -72.0
    n = 18
    shape(f, [(24 * math.cos(TAU * i / n), (19 + 1.5 * math.cos(TAU * i / n)) * math.sin(TAU * i / n)) for i in range(n)], ox, oy, 1.0, "sea turtle", 9.0, 3.8)
    shape(f, ((-6, -5), (-6, 5), (4, 6), (11, 0), (4, -6)), ox + 33, oy, 1.0, "head", 7.0, 2.8)
    for s in (-1.0, 1.0):
        shape(f, ((16, 12), (24, 14), (22, 32), (8, 46), (-4, 48), (4, 32)), ox, oy, 1.0, "rowing flipper", 4.0, 3.4) if s > 0 else shape(f, ((16, -12), (24, -14), (22, -32), (8, -46), (-4, -48), (4, -32)), ox, oy, 1.0, "rowing flipper", 4.0, 3.4)
        bar(f, at(ox - 20, oy + s * 12), at(ox - 34, oy + s * 21), 7.0, 3.6, "hind flipper", 5.0)
    way(ox + 38, oy + 34, 2.75, 15.0)
    way(ox + 38, oy - 34, -2.75, 15.0)
    # octopus
    ox, oy = 62.0, -70.0
    shape(f, ((-4, -13), (-4, 13), (10, 20), (28, 18), (40, 8), (43, 0), (40, -8), (28, -18), (10, -20)), ox, oy, 1.0, "octopus", 9.0, 3.8, holes=((4, 8, 2.8), (4, -8, 2.8)))
    for k in range(8):
        y = -12 + 24.0 * k / 7
        pts = [(ox - 5 - 9.6 * i, oy + y * (1 - 0.12 * i) + 2.4 * math.sin(1.1 * i + k), 6.0 * math.cos(k * 2.4)) for i in range(6)]
        chain(f, pts, 3.4, 1.9, "trailing arm", 3.4, step=5.0)
    for s in (-1.0, 0.0, 1.0):
        for k in range(3):
            r = 10 + 9 * k
            d = -2.2 + 0.28 * s
            f.plate(at(ox + 0 + r * math.cos(d), oy - 18 + r * math.sin(d)), NEAR, at(math.cos(d), math.sin(d)), (2.8, 3.2, 5.6), "jet of water")
    way(ox + 6, oy + 32, 0.0, 26.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourWaysThrough": (four_ways_through, "Four ways to swim: an eel ripples from side to side, a dolphin beats up and down, a turtle rows and an octopus goes by jet.", "None of them had lessons. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
