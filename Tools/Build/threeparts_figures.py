#!/usr/bin/env python3
"""An ant pulled apart into the three pieces of every insect: head, middle and hind part."""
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




def in_three_pieces(seed=0):
    """An insect, an ant, pulled apart into its three pieces from left to right: the head with its jaws, eyes and bent
    feelers; the middle with all six legs; and the round ringed hind part."""
    f = Figure()
    # head
    ox, oy = -70.0, 0.0
    shape(f, ((-24, -12), (-26, 4), (-16, 20), (0, 25), (14, 20), (20, 4), (16, -14), (0, -21), (-14, -20)), ox, oy, 1.0, "head", 1.0, 3.6, holes=((-8, 6, 5.0),))
    f.plate(at(ox - 8, oy + 6, 2), NEAR, UP, (4.4, 4.0, 4.4), "eye")
    for y0, y1, y2 in ((-6, -10, -2), (-16, -26, -20)):
        chain(f, ((ox - 24, oy + y0, 0), (ox - 34, oy + y1 - 4, 0), (ox - 36, oy + y2 - 10, 0)), 5.0, 3.0, "jaw", 4.4, step=5.0)
    for s in (0.0, 1.0):
        chain(f, ((ox - 12 + 8 * s, oy + 25, 0), (ox - 14 + 14 * s, oy + 62, 0), (ox - 32 + 14 * s, oy + 86 + 8 * s, 0)), 2.6, 4.0, "bent feeler", 2.8, step=5.4)
    # middle
    ox, oy = 0.0, 0.0
    shape(f, ((-36, 10), (-32, 24), (-18, 29), (-6, 25), (4, 28), (16, 24), (30, 23), (36, 13), (28, 5), (6, 7), (-10, 4), (-28, 2)), ox, oy, 1.0, "middle part", 8.0, 3.3)
    for x, fx in ((-24, -44), (2, -4), (24, 42)):
        for z, k in ((9.0, 1.0), (-9.0, 0.86)):
            sx = fx * (1.0 if z > 0 else 0.62)
            chain(f, ((ox + x, oy + 3, z), (ox + x + 0.42 * sx, oy - 12, z), (ox + x + 0.7 * sx, oy - 48, z), (ox + x + 1.05 * sx, oy - 80 + 7 * (z < 0), z), (ox + x + 1.05 * sx - 9, oy - 83 + 7 * (z < 0), z)), 4.4, 2.8, "one of six legs", 3.6, step=5.4)
    # hind part
    ox, oy = 80.0, 6.0
    n = 18
    pts = [(33 * math.cos(TAU * i / n), 25 * math.sin(TAU * i / n)) for i in range(n)]
    rim(f, [(ox + x, oy + y) for x, y in pts], "hind part", 5.0, 8.0, step=5.4)
    for x in (-22, -11, 0, 11, 22):
        h = 25 * math.sqrt(1 - (x / 33.0) ** 2) - 5
        bar(f, at(ox + x, oy - h, 2), at(ox + x, oy + h, 2), 7.4, 7.0, "ring", 5.4)
    f.plate(at(ox - 41, oy - 4), NEAR, UP, (6.0, 6.0, 9.0), "narrow waist")
    for x0, x1 in ((-47, -44), (40, 46)):
        for x in (x0,):
            f.plate(at(x, 0), NEAR, RIGHT, (2.0, 2.0, 5.0), "dotted line")
    lit(f, clear=12.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "InThreePieces": (in_three_pieces, "An ant pulled apart into the three pieces of every insect: head, middle and hind part.", "All the legs are in the middle box. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
