#!/usr/bin/env python3
"""The three bees of a hive: a queen with a long hind body, a worker with loaded legs and a blunt drone, all eyes."""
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



def one_of_her(seed=0):
    """The three bees of one hive seen from above, heads up: the queen above, her hind body long and pointed and far
    past her short wings; the worker below on the left, small, with full baskets of pollen on her hind legs; the drone
    below on the right, broad and blunt, with huge eyes that meet on top of his head."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + RIGHT * 26.0, *a, **k)

    def bands(ox, y0, y1, width, n, part):
        """A striped hind body: broad bars with dark gaps between them."""
        for i in range(n):
            q = (i + 0.5) / n
            y, w = y0 + (y1 - y0) * q, width(q)
            m = max(1, round(2 * w / 6.0))
            for j in range(m):
                x = -w + 2 * w * (j + 0.5) / m
                h = 6.0 * math.sqrt(max(0.0, 1 - (x / (w + 1)) ** 2))
                f.plate(at(ox + x, y - 0.05 * x * x / max(6, w), h), W.unit(NEAR + RIGHT * 0.5 * x / w), UP, (2 * w / m * 0.94, 4.0, abs(y1 - y0) / n * 0.66), part)

    def legs(ox, oy, w, L):
        for s in (-1.0, 1.0):
            for y, dy in ((9, 13), (0, -5), (-8, -20)):
                chain(f, ((ox + s * w, oy + y, 0), (ox + s * (w + 0.55 * L), oy + y + 0.45 * dy, 0), (ox + s * (w + 0.9 * L), oy + y + 1.3 * dy, 0)), 3.2, 2.6, "leg", 3.0, step=4.8)

    def wings(ox, oy, k):
        for s in (-1.0, 1.0):
            shape(f, ((8, 4), (30, 8), (46, 0), (50, -10), (42, -17), (24, -12), (9, -3)), ox, oy, k, "fore wing", 1.0, 4.6, flip=s)
            shape(f, ((9, -7), (24, -16), (34, -25), (30, -33), (18, -28), (9, -14)), ox, oy, k, "hind wing", 1.0, 4.6, flip=s)

    def front(ox, oy, r, eye):
        disc = [(r * math.cos(TAU * i / 12), r * math.sin(TAU * i / 12)) for i in range(12)]
        shape(f, disc, ox, oy, 1.0, "furry shoulders", 8.0, 3.6)
        for s in (-1.0, 1.0):
            chain(f, ((ox + s * 4, oy + r + 17, 0), (ox + s * 8, oy + r + 25, 0), (ox + s * 17, oy + r + 31, 0)), 2.6, 2.6, "elbowed feeler", 2.8, step=4.6)
            if eye:
                shape(f, ((0.6, 1), (8, 0), (15, 6), (15, 14), (9, 20), (0.6, 19)), ox, oy + r + 1, 1.0, "huge eye", 7.0, 3.0, flip=s)
        if not eye:
            shape(f, ((-10, 2), (-11, 9), (-6, 15), (6, 15), (11, 9), (10, 2)), ox, oy + r, 1.0, "head", 6.0, 2.9)
    # queen
    front(0, 64, 15, False)
    wings(0, 62, 0.92)
    legs(0, 62, 15, 26)
    bands(0, 45, -44, lambda q: 15.0 * math.sin(math.pi * (0.24 + 0.72 * q)) ** 0.8 + 1.6, 9, "long hind body")
    # worker
    front(-68, -44, 12, False)
    wings(-68, -46, 0.78)
    legs(-68, -46, 12, 20)
    bands(-68, -59, -98, lambda q: 13.0 * math.sin(math.pi * (0.26 + 0.68 * q)) ** 0.8 + 1.6, 5, "hind body")
    for s in (-1.0, 1.0):
        shape(f, ((-5, -7), (-7, 0), (-3, 7), (4, 6), (7, -1), (4, -7)), -68 + s * 32, -73, 1.0, "basket of pollen", 6.0, 2.8)
    # drone
    front(62, -44, 16, True)
    wings(62, -46, 1.04)
    legs(62, -46, 16, 22)
    bands(62, -62, -106, lambda q: 20.0 - 3.0 * q, 5, "blunt hind body")
    lit(f, clear=9.0, far=170.0)
    del f.plate
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneOfHer": (one_of_her, "The three bees of a hive: a queen with a long hind body, a worker with loaded legs and a blunt drone, all eyes.", "One lays, one works, one waits. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
