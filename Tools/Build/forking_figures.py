#!/usr/bin/env python3
"""One shape four times: a bare tree, a bolt of lightning, a river and its streams, and a pair of lungs."""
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




def one_idea(seed=0):
    """One shape four times, two above two: a bare tree; a bolt of lightning under its cloud; a river seen from above,
    gathering from many small streams and running out to the sea at the right; and the two sides of a pair of lungs under their pipe."""
    f = Figure()

    def fork(x, y, a, L, w, depth, spread, part, thick=5.0, shrink=0.74, jag=0.0, rng=None):
        b = a + (rng.uniform(-jag, jag) if rng is not None else 0.0)
        X, Y = x + L * math.cos(b), y + L * math.sin(b)
        bar(f, at(x, y), at(X, Y), w, thick if thick < w + 2 else w + 2, part, 5.4)
        if depth:
            for s in (-1.0, 1.0):
                fork(X, Y, a + s * spread, L * shrink, max(1.8, w * 0.66), depth - 1, spread * 0.94, part, thick, shrink, jag, rng)
    # tree
    ox, oy = -58.0, 46.0
    fork(ox, oy - 32, math.pi / 2, 25.0, 9.0, 4, 0.44, "bare tree", 8.0, 0.76)
    for d in (3.6, 4.0, 5.4, 5.8):
        bar(f, at(ox, oy - 31), at(ox + 14 * math.cos(d), oy - 29 + 7 * math.sin(d)), 5.0, 5.0, "root", 4.8)
    bar(f, at(ox - 50, oy - 38), at(ox + 50, oy - 38), 3.4, 10.0, "ground", 7.0)
    # lightning
    ox, oy = 58.0, 46.0
    for x, y, r in ((-32, 36, 9.0), (-18, 43, 12.0), (0, 46, 13.0), (18, 43, 12.0), (32, 36, 9.0)):
        orb(f, ox + x, oy + y, 0.0, r, "cloud", 8.0)
    main = ((2, 30), (-5, 18), (4, 8), (-6, -6), (3, -17), (-3, -34))
    for i in range(5):
        a, b = main[i], main[i + 1]
        bar(f, at(ox + a[0], oy + a[1], 2), at(ox + b[0], oy + b[1], 2), 5.4 - 0.4 * i, 4.6, "bolt", 5.0)
    for pts in (((-5, 18), (-17, 12), (-20, 2), (-31, -5), (-33, -16)), ((-17, 12), (-29, 11), (-36, 4)), ((4, 8), (16, 3), (19, -8), (30, -14), (32, -25)), ((16, 3), (28, 3), (36, -4)), ((-6, -6), (-17, -14), (-18, -25)), ((3, -17), (14, -24), (15, -32))):
        for a, b in zip(pts, pts[1:]):
            bar(f, at(ox + a[0], oy + a[1], 2), at(ox + b[0], oy + b[1], 2), 2.6, 3.0, "side bolt", 5.2)
    bar(f, at(ox - 50, oy - 38), at(ox + 50, oy - 38), 3.4, 10.0, "ground", 7.0)
    # river from above, from its springs at the left to the sea at the right
    ox, oy = -58.0, -72.0
    chain(f, [(ox + 26 - 5.0 * i, oy + 5 * math.sin(0.8 * i), 0) for i in range(8)], 12.0, 8.0, "river", 4.0, step=5.0)
    x0, y0 = ox - 9, oy + 5 * math.sin(5.6)
    for s in (-1.0, 1.0):
        for pts, w in ((((0, 0), (-9, 9), (-20, 14), (-30, 25)), 6.4), (((-13, 11), (-14, 22), (-8, 31), (-12, 42)), 4.4), (((-20, 14), (-30, 10), (-41, 14)), 3.8), (((-30, 25), (-39, 29), (-46, 26)), 3.4), (((-30, 25), (-29, 34), (-34, 42)), 3.4)):
            chain(f, [(x0 + x, y0 + s * y, 0) for x, y in pts], w, 0.62 * w, "stream", 3.4, step=5.0)
    for k in range(3):
        chain(f, [(ox + 33 + 8.0 * k + 3.4 * math.sin(0.9 * i + 0.5 * k), oy + 38 - 7.6 * i, 0) for i in range(11)], 3.6, 3.6, "waves of the sea", 5.0, step=5.4)
    # lungs
    ox, oy = 58.0, -66.0
    for k in range(4):
        f.plate(at(ox, oy + 38 - 6.4 * k), NEAR, UP, (9.0, 7.0, 5.0), "windpipe")
    for s in (-1.0, 1.0):
        rim(f, [(ox + s * x, oy + y) for x, y in ((8, 26), (18, 32), (29, 22), (38, 0), (42, -26), (34, -36), (20, -32), (9, -26), (11, -8), (6, 4))], "lung", 3.6, 6.0, step=5.4)
        bar(f, at(ox, oy + 14), at(ox + s * 12, oy + 7), 6.0, 5.0, "branch of the pipe", 4.8)
        for pts in (((12, 7), (22, 12), (25, 21)), ((22, 12), (31, 8)), ((12, 7), (20, -4), (32, -9)), ((20, -4), (19, -17), (15, -25)), ((19, -17), (29, -21), (33, -29)), ((25, -6.5), (30, -1))):
            chain(f, [(ox + s * x, oy + y, 0) for x, y in pts], 3.8, 2.6, "branch of the pipe", 4.0, step=4.6)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SameIdea": (one_idea, "One shape four times: a bare tree, a bolt of lightning, a river and its streams, and a pair of lungs.", "Nobody copied anybody. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
