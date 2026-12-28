#!/usr/bin/env python3
"""Four plants that spread without seeds: a strawberry's runner, a potato's tubers, a daffodil's side bulbs, and a leaf with young plants along its edge."""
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




def no_seeds(seed=0):
    """Four plants that make new ones without a seed, two above two, each on its own strip of ground: a strawberry with a
    long runner and a small plant at its end; a potato plant with a string of tubers under the ground, one of them
    sprouting; a daffodil bulb with two small bulbs at its side; and one thick leaf with a row of tiny plants along its
    edge, some already fallen."""
    f = Figure()

    def ground(ox, y, half):
        for i in range(int(half / 4)):
            f.plate(at(ox - half + 4 + 8 * i, y + 1.2 * (-1) ** i), NEAR, RIGHT, (3.6, 12.0, 7.4), "ground")

    def leaf(o, d, L, w, part="leaf"):
        u = at(math.cos(d), math.sin(d))
        n = max(3, round(L / 5.4))
        for i in range(n):
            q = (i + 0.5) / n
            f.plate(o + u * L * q, NEAR, u, (w * math.sin(math.pi * (0.14 + 0.80 * q)), 3.0, L / n * 0.92), part)
    # strawberry
    ox, y = -58.0, 34.0
    ground(ox, y, 48)
    for x, k in ((-26, 1.0), (36, 0.60)):
        for d, r in ((0.50, 20), (1.57, 27), (2.64, 20)):
            o = at(ox + x, y + 5)
            u = at(math.cos(d), math.sin(d))
            bar(f, o, o + u * r * k, 2.4, 3.0, "stalk", 5.0)
            for e in (-1.25, 0.0, 1.25):
                leaf(o + u * (r + 1.0) * k, d + e, 19 * k, 14 * k)
    chain(f, ((ox - 25, y + 8, 5), (ox - 6, y + 7, 7), (ox + 14, y + 7, 7), (ox + 30, y + 7, 5)), 3.4, 3.4, "runner", 3.0, step=5.0)
    shape(f, ((-6, 5), (0, 7), (6, 5), (5, -3), (0, -10), (-5, -3)), ox + 6, y + 21, 1.0, "strawberry", 3.0, 2.8)
    # potato
    ox, y = 58.0, 52.0
    ground(ox, y, 44)
    bar(f, at(ox, y + 6), at(ox, y + 40), 4.0, 5.0, "stem", 5.4)
    for h, s in ((14, 1), (18, -1), (27, 1), (31, -1)):
        leaf(at(ox + s * 3, y + h), math.pi / 2 - s * 1.05, 26, 12)
    leaf(at(ox, y + 41), math.pi / 2, 17, 12)
    for pts, r in ((((0, -6), (-14, -14), (-24, -26)), 10.0), (((0, -6), (4, -18), (2, -30)), 9.0), (((0, -6), (16, -12), (28, -20)), 9.0)):
        chain(f, [(ox + a, y + b, 0) for a, b in pts], 2.0, 2.0, "underground stem", 3.0, step=4.6)
        orb(f, ox + pts[-1][0], y + pts[-1][1] - r + 2, 0.0, r, "potato")
    # daffodil bulbs
    ox, y = -58.0, -62.0
    ground(ox - 30, y, 17)
    ground(ox + 36, y, 13)
    for r in (1.0, 0.60):
        rim(f, [(ox + r * a, y - 18 + r * b) for a, b in ((-5, 24), (-12, 8), (-18, -6), (-12, -20), (0, -24), (12, -20), (18, -6), (12, 8), (5, 24))], "bulb", 3.4, 8.0, closed=(r == 1.0), step=5.0)
    for s in (-1.0, 1.0):
        shape(f, ((-2, 13), (-7, 2), (-6, -8), (0, -11), (6, -8), (7, 2), (2, 13)), ox + s * 27, y - 26, 1.0, "small bulb", 4.0, 3.2)
        leaf(at(ox + s * 5, y + 8), math.pi / 2 - s * 0.30, 44, 7)
    bar(f, at(ox, y + 8), at(ox, y + 40), 2.6, 4.0, "stem", 5.2)
    for k in range(6):
        leaf(at(ox, y + 48), TAU * k / 6 + 0.5, 15, 8, "petal")
    for x in (-6, 0, 6):
        bar(f, at(ox + x, y - 45), at(ox + 1.5 * x, y - 53), 1.6, 2.4, "root", 4.4)
    # the leaf with young along its edge
    ox, y = 60.0, -98.0
    ground(ox, y, 40)
    shape(f, ((-34, 0), (-28, 16), (-8, 26), (14, 27), (32, 20), (42, 8), (32, -4), (10, -10), (-14, -10)), ox - 4, y + 34, 1.0, "thick leaf", 5.0, 3.8)
    for a, b, d in ((-32, 18, 2.4), (-14, 28, 1.9), (4, 32, 1.6), (22, 29, 1.2), (37, 19, 0.7), (30, -9, -0.9), (8, -15, -1.5), (-16, -15, -1.8)):
        o = at(ox - 4 + a, y + 34 + b)
        for e in (-0.75, 0.0, 0.75):
            leaf(o, d + e, 11, 5.4, "little plant")
    for x in (-24, 6):
        for e in (0.7, 1.57, 2.44):
            leaf(at(ox + x, y + 4), e, 12, 5.4, "little plant")
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NoSeedsNeeded": (no_seeds, "Four plants that spread without seeds: a strawberry's runner, a potato's tubers, a daffodil's side bulbs, and a leaf with young plants along its edge.", "All of the children are the same person. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
