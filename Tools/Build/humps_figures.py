#!/usr/bin/env python3
"""Four with a hump: a camel, a bison, a zebu and a humpback whale."""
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




def over_the_hump(seed=0):
    """Four with a hump, side on, two above two: a camel; a bison, all shoulder; a zebu, with its hump just behind a horned
    head; and a humpback whale, its small hump far back and one very long flipper down."""
    f = Figure()
    # camel
    ox, oy = -58.0, 50.0
    shape(f, ((-32, -6), (-36, 6), (-24, 14), (-14, 28), (-4, 32), (4, 26), (10, 12), (20, 8), (20, -2), (8, -9), (-16, -9)), ox, oy, 1.0, "camel", 9.0, 3.5)
    chain(f, ((ox + 19, oy + 1, 0), (ox + 30, oy - 5, 0), (ox + 38, oy + 6, 0), (ox + 39, oy + 24, 0)), 8.4, 6.4, "neck that dips", 6.0, step=4.8)
    shape(f, ((-7, -4), (-7, 6), (2, 8), (15, 2), (14, -5), (4, -5)), ox + 41, oy + 30, 1.0, "head", 1.0, 2.6, holes=((1, 2, 2.6),))
    bar(f, at(ox + 35, oy + 37), at(ox + 30, oy + 42), 3.6, 3.0, "ear", 4.4)
    for x in (-29, -21, 8, 16):
        bar(f, at(ox + x, oy - 9), at(ox + x, oy - 34), 4.0, 4.4, "long leg", 5.0)
        bar(f, at(ox + x - 2, oy - 36), at(ox + x + 5, oy - 36), 3.4, 7.0, "pad", 4.6)
    chain(f, ((ox - 37, oy + 4, 0), (ox - 43, oy - 8, 0), (ox - 42, oy - 18, 0)), 2.2, 3.4, "tail", 2.6, step=4.8)
    # bison
    ox, oy = 56.0, 50.0
    shape(f, ((-42, -4), (-44, 10), (-34, 17), (-12, 22), (4, 36), (20, 35), (30, 20), (30, 0), (22, -14), (4, -16), (-14, -9), (-30, -9)), ox, oy, 1.0, "bison", 9.0, 3.8)
    shape(f, ((-9, 10), (0, 14), (10, 8), (14, -6), (11, -18), (3, -22), (-4, -14), (-11, -4)), ox + 35, oy + 0, 1.0, "low heavy head", 1.0, 2.9, holes=((5, 1, 2.7),))
    chain(f, ((ox + 34, oy + 14, 5), (ox + 41, oy + 17, 6), (ox + 42, oy + 26, 6)), 4.4, 2.8, "horn", 4.0, step=4.6)
    for x, y in ((29, -24), (34, -29), (39, -24)):
        bar(f, at(ox + x, oy + y + 5), at(ox + x + 1, oy + y - 4), 4.4, 4.0, "beard", 4.6)
    for x in (-39, -31, 6, 15):
        bar(f, at(ox + x, oy - 10), at(ox + x, oy - 33), 5.0, 5.0, "leg", 5.0)
    chain(f, ((ox - 44, oy + 8, 0), (ox - 51, oy - 4, 0), (ox - 50, oy - 14, 0)), 2.2, 3.6, "tail", 2.6, step=4.8)
    # zebu
    ox, oy = -64.0, -72.0
    shape(f, ((-40, -4), (-42, 12), (-30, 16), (-2, 14), (4, 28), (14, 33), (20, 26), (22, 15), (28, 6), (24, -8), (10, -11), (-24, -10)), ox, oy, 1.0, "zebu", 9.0, 3.6)
    shape(f, ((-9, -4), (-8, 8), (2, 11), (12, 4), (20, -8), (15, -13), (4, -9)), ox + 33, oy + 14, 1.0, "head", 1.0, 2.8, holes=((3, 3, 2.7),))
    for dx, z in ((0, 5), (5, -5)):
        chain(f, ((ox + 30 + dx, oy + 25, z), (ox + 27 + dx, oy + 37, z), (ox + 34 + dx, oy + 48, z)), 4.0, 2.4, "tall horn", 3.6, step=4.8)
    chain(f, ((ox + 34, oy + 5, 0), (ox + 30, oy - 8, 0), (ox + 20, oy - 15, 0)), 5.0, 5.0, "loose fold under the throat", 3.4, step=4.8)
    for x in (-37, -29, 8, 16):
        bar(f, at(ox + x, oy - 11), at(ox + x, oy - 35), 4.4, 4.6, "leg", 5.0)
    chain(f, ((ox - 42, oy + 10, 0), (ox - 48, oy - 8, 0), (ox - 47, oy - 24, 0)), 2.2, 3.8, "tail", 2.6, step=5.0)
    # humpback, leaping
    ox, oy = 68.0, -74.0
    shape(f, ((-50, 6), (-34, 10), (-23, 13), (-17, 20), (-10, 15), (12, 15), (34, 9), (48, -2), (46, -10), (30, -18), (8, -18), (-16, -9), (-36, 0)), ox, oy, 1.0, "humpback whale", 3.0, 3.6, holes=((27, -4, 3.4),))
    for dy in (1.0, -1.0):
        chain(f, ((ox - 48, oy + 7, 0), (ox - 54, oy + 9 + 9 * dy, 0), (ox - 59, oy + 11 + 18 * dy, 0)), 7.0, 5.4, "fluke", 4.4, step=4.8)
    chain(f, ((ox + 14, oy - 14, 7), (ox + 6, oy - 30, 9), (ox - 8, oy - 43, 10)), 9.0, 6.0, "very long flipper", 4.4, step=4.8)
    chain(f, ((ox + 47, oy - 7, 6), (ox + 34, oy - 9, 7), (ox + 24, oy - 12, 7)), 2.2, 2.0, "line of the mouth", 2.4, step=4.8)
    for x, y in ((31, 14), (38, 10), (44, 5), (24, 17)):
        orb(f, ox + x, oy + y, 0.0, 2.0, "knob on its head")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OverTheHump": (over_the_hump, "Four with a hump: a camel, a bison, a zebu and a humpback whale.", "Only one of them keeps lunch in it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
