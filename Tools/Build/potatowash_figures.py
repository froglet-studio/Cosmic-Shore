#!/usr/bin/env python3
"""A macaque washing a sweet potato in the sea while a young one watches."""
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


def salted_by_accident():
    """A macaque washing a sweet potato in the sea: the monkey sitting on a rock at the left, side on, round furry back, a bare face with a heavy brow and a short tail, one long arm reaching down with a lumpy pointed root held in the water, small waves round it; at the right a young one sitting on another rock, watching, a root of its own in its hands."""
    f = Figure()
    def monkey(ox, oy, k, g):
        shape(f, ((-30, -36), (-36, -16), (-34, 8), (-24, 24), (-14, 30), (-14, 42), (-6, 52), (8, 55), (18, 50), (20, 42), (26, 36), (25, 29), (16, 27), (12, 20), (14, 6), (18, -6), (32, -8), (36, -18), (28, -26), (16, -26), (12, -36)), ox, oy, k, "macaque", 10.0, 4.0, holes=((ox + g * k * 13.0, oy + k * 43.0, 2.8),), flip=g)
        f.plate(at(ox - g * k * 2.0, oy + k * 41.0, 7.4), NEAR, UP, (6.0 * k, 3.0, 7.0 * k), "ear")
        chain(f, ((ox - g * k * 32.0, oy - k * 28.0), (ox - g * k * 46.0, oy - k * 24.0)), 6.0 * k, 4.0 * k, "tail", 5.0, step=4.4)
    monkey(-50.0, 18.0, 1.0, 1.0)
    chain(f, ((-40.0, 34.0, 8.0), (-22.0, 14.0, 10.0), (-4.0, -20.0, 10.0), (4.0, -40.0, 8.0)), 11.0, 7.0, "arm", 7.0, step=4.8)
    chain(f, ((-28.0, 6.0, 9.0), (-22.0, -14.0, 11.0), (-6.0, -40.0, 11.0)), 8.0, 6.0, "arm", 6.0, step=4.8)
    monkey(76.0, -8.0, 0.66, -1.0)
    chain(f, ((68.0, 0.0, 7.0), (54.0, -8.0, 8.0)), 6.0, 5.0, "arm", 5.0, step=4.4)
    def root(x, y, a, k):
        d = at(math.cos(a), math.sin(a))
        for m, w in enumerate((3.0, 7.0, 11.0, 13.0, 13.0, 10.0, 6.0, 3.0)):
            f.plate(at(x, y, 6.0) + d * (k * 4.4 * (m - 3.5)), NEAR, d, (w * k, 0.8 * w * k, 4.2 * k), "sweet potato")
    root(6.0, -49.0, -0.25, 1.15)
    root(48.0, -8.0, 0.9, 0.7)
    shape(f, ((-104, -86), (-102, -40), (-88, -22), (-58, -20), (-32, -22), (-26, -40), (-22, -86)), 0.0, 0.0, 1.0, "rock", 18.0, 5.0)
    shape(f, ((52, -86), (56, -46), (66, -36), (92, -36), (102, -50), (104, -86)), 0.0, 0.0, 1.0, "rock", 18.0, 5.0)
    for y, z, w in ((-58.0, 8.0, 0.0), (-68.0, 14.0, 1.6), (-79.0, 18.0, 0.7)):   # the sea between the rocks
        for m in range(17):
            x = -22.0 + 74.0 * (m + 0.5) / 17
            f.plate(at(x, y + 3.6 * math.sin(0.34 * x + w), z), NEAR, W.unit(at(1.0, 1.1 * math.cos(0.34 * x + w))), (3.6, 8.0, 5.6), "wave")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SaltedByAccident": (salted_by_accident, "A macaque washing a sweet potato in the sea while a young one watches.", "One washed the sand off. Another liked the salt. Now it is how things are done. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
