#!/usr/bin/env python3
"""The two rounds of the blood: heart to lungs and back, heart to body and back."""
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




def lungs_then_everywhere(seed=0):
    """The two rounds the blood makes, as on a classroom wall: a heart in the middle; above it one loop of pipe up to a
    pair of lungs and back; below it a bigger loop down through a net of the finest pipes and back up; arrowheads
    along both loops, all going the same way round."""
    f = Figure()
    heart = ((0, 13), (-7, 20), (-17, 20), (-23, 12), (-22, 1), (-14, -11), (2, -24), (15, -11), (22, 1), (23, 12), (17, 20), (7, 20))
    shape(f, heart, 0.0, 0.0, 1.0, "heart", 9.0, 4.2, holes=tuple((0.6 * y * 0.2, y, 3.6) for y in range(-14, 9, 4)))
    for s in (-1.0, 1.0):                                                 # the lungs
        lung = ((5, 2), (7, 20), (10, 34), (17, 41), (27, 34), (38, 18), (46, -2), (47, -18), (38, -16), (24, -9), (10, -8))
        shape(f, [(s * x, y) for x, y in lung], 6.0 * s, 62.0, 1.0, "lung", 7.0, 4.6)
        chain(f, ((0, 116, 0), (0, 98, 0), (9 * s, 86, 6)), 6.0, 5.0, "windpipe", 5.0, step=4.6)
    def pipe(pts, way):
        chain(f, pts, 7.0, 7.0, "pipe", 6.0, step=6.0, z=0.0)
        for (x0, y0), (x1, y1) in way:
            d = W.unit(at(x1 - x0, y1 - y0))
            e = W.unit(np.cross(d, NEAR))
            for g in (-1.0, 1.0):
                f.plate(at((x0 + x1) / 2, (y0 + y1) / 2, 7.0) + e * 5.0 * g, NEAR, W.unit(d - e * g), (4.4, 3.6, 14.0), "arrowhead")
    pipe(((22, 14), (56, 20), (66, 40), (66, 58), (54, 62)), (((66, 44), (65, 34)),))
    pipe(((-54, 62), (-66, 58), (-66, 40), (-56, 20), (-22, 14)), (((-65, 34), (-66, 44)),))
    pipe(((-20, -2), (-52, -8), (-66, -28), (-66, -60), (-50, -74)), (((-66, -48), (-66, -38)),))
    pipe(((50, -74), (66, -60), (66, -28), (52, -8), (20, -2)), (((66, -38), (66, -48)),))
    for r in range(5):                                                    # the net in the body: it splits and joins again
        y = 15.0 * (r - 2)
        pts = [(-50.0, -74.0), (-30.0, -74.0 + y)] + [(-30.0 + 12.0 * i, -74.0 + y + 3.4 * (-1) ** (i + r)) for i in range(1, 5)] + [(30.0, -74.0 + y), (50.0, -74.0)]
        chain(f, pts, 3.4, 3.4, "finest pipes", 3.0, step=5.6)
    for x in (-24.0, 0.0, 24.0):
        for r in range(4):
            y = -74.0 + 15.0 * (r - 1.5)
            chain(f, ((x + 6 * (-1) ** r, y - 6, 0), (x, y + 6, 0)), 2.8, 2.8, "finest pipes", 2.6, step=5.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LungsThenEverywhere": (lungs_then_everywhere, "The two rounds of the blood: heart to lungs and back, heart to body and back.", "Once round takes about a minute. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
