#!/usr/bin/env python3
"""Four up on their hind legs: a bear, a meerkat on guard, a basilisk lizard running and two hares boxing."""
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




def only_two_today(seed=0):
    """Four animals up on their hind legs, two above two: a bear, standing to its full height with its arms hanging; a
    meerkat, bolt upright on guard; a basilisk lizard, running with its tail stretched out behind; and two hares boxing."""
    f = Figure()
    # bear
    ox, oy = -60.0, 50.0
    shape(f, ((-14, -34), (-20, -14), (-18, 12), (-11, 24), (11, 24), (18, 12), (20, -14), (14, -34), (4, -34), (0, -26), (-4, -34)), ox, oy, 1.0, "bear", 10.0, 3.8)
    shape(f, ((-12, -2), (-13, 8), (-7, 15), (7, 15), (13, 8), (12, -2), (6, -9), (-6, -9)), ox, oy + 32, 1.0, "head", 12.0, 2.9, holes=((-5, 6, 2.0), (5, 6, 2.0)))
    f.plate(at(ox, oy + 31, 9), NEAR, RIGHT, (6.0, 6.0, 8.0), "snout")
    for s in (-1.0, 1.0):
        orb(f, ox + s * 12, oy + 47, 0.0, 3.8, "round ear")
        chain(f, ((ox + s * 17, oy + 18, 3), (ox + s * 26, oy + 4, 5), (ox + s * 23, oy - 12, 7)), 7.4, 6.4, "arm", 7.0, step=5.0)
        for d in (-0.35, 0.0, 0.35):
            bar(f, at(ox + s * 23 + 5 * d, oy - 15, 7), at(ox + s * 23 + 14 * d, oy - 23, 7), 1.6, 2.0, "claw", 4.6)
        bar(f, at(ox + s * 5, oy - 37, 4), at(ox + s * 18, oy - 37, 4), 4.6, 9.0, "foot", 5.4)
    # meerkat
    ox, oy = 58.0, 50.0
    shape(f, ((-6, -32), (-9, -16), (-8, 6), (-6, 18), (6, 18), (8, 6), (9, -16), (6, -32)), ox, oy, 1.0, "meerkat", 8.0, 3.2)
    shape(f, ((-8, -2), (-9, 6), (-4, 12), (6, 11), (12, 5), (22, 1), (21, -3), (8, -5)), ox - 1, oy + 25, 1.0, "head", 8.0, 2.7, holes=((6, 4, 2.4),))
    orb(f, ox - 8, oy + 31, 3.0, 2.8, "small ear")
    for s, x in ((-1.0, -3), (1.0, 5)):
        chain(f, ((ox + x + 3, oy + 12, 6), (ox + x + 7, oy + 2, 8), (ox + x + 6, oy - 8, 8)), 3.0, 2.6, "folded hand", 3.4, step=4.6)
    for x in (-5, 6):
        bar(f, at(ox + x, oy - 35), at(ox + x + 11, oy - 35), 3.4, 6.0, "foot", 5.0)
    chain(f, ((ox - 8, oy - 26, 0), (ox - 20, oy - 33, 0), (ox - 42, oy - 34, 0)), 3.6, 2.0, "tail for a prop", 3.4, step=5.0)
    shape(f, ((-50, -18), (-26, -2), (0, 2), (30, -2), (50, -18)), ox, oy - 40, 1.0, "mound", 12.0, 5.2)
    # basilisk
    ox, oy = -56.0, -72.0
    shape(f, ((-12, -10), (-10, 0), (6, 16), (14, 26), (22, 24), (18, 8), (6, -8)), ox, oy, 1.0, "lizard", 7.0, 3.1)
    shape(f, ((-8, -4), (-12, 12), (0, 8), (12, 4), (17, 0), (12, -5)), ox + 22, oy + 30, 1.0, "crested head", 7.0, 2.8, holes=((6, 1, 2.0),))
    chain(f, ((ox - 11, oy - 5, 0), (ox - 30, oy + 0, 0), (ox - 50, oy + 14, 0), (ox - 62, oy + 32, 0)), 5.0, 2.0, "long tail", 4.6, step=5.2)
    for k in range(5):
        x, y = -8 + 5.4 * k, 3 + 5.6 * k
        bar(f, at(ox + x - 2, oy + y + 3), at(ox + x - 7, oy + y + 12), 2.6, 2.2, "crest", 4.8)
    chain(f, ((ox + 2, oy - 6, 4), (ox + 18, oy - 8, 5), (ox + 12, oy - 26, 5), (ox + 26, oy - 26, 5)), 4.4, 3.2, "leg in front", 4.0, step=4.8)
    chain(f, ((ox - 6, oy - 8, -3), (ox - 14, oy - 20, -3), (ox - 32, oy - 20, -3), (ox - 36, oy - 32, -3)), 4.0, 3.0, "leg behind", 3.6, step=4.8)
    for s in (0.0, 7.0):
        chain(f, ((ox + 14, oy + 13, 4 - s), (ox + 26, oy + 9 - 0.6 * s, 5 - s), (ox + 32, oy + 15 - s, 5 - s)), 2.6, 2.2, "small arm", 2.8, step=4.8)
    for k in range(9):
        f.plate(at(ox - 50 + 12.0 * k, oy - 37 + 1.4 * (-1) ** k), NEAR, RIGHT, (3.0, 11.0, 10.0), "water")
    # hares boxing
    ox, oy = 58.0, -74.0
    for s in (-1.0, 1.0):
        shape(f, ((-10, -28), (-20, -22), (-26, -8), (-24, 8), (-17, 18), (-9, 14), (-10, -4), (-8, -18)), ox, oy, 1.0, "hare", 7.0, 3.2, flip=-s)
        shape(f, ((-19, 16), (-18, 26), (-11, 28), (-5, 22), (-6, 16), (-12, 13)), ox, oy, 1.0, "head", 7.0, 2.6, holes=((-11, 22, 1.9),), flip=-s)
        for d, dx in ((1.9, 16), (2.25, 18)):
            bar(f, at(ox + s * dx, oy + 27), at(ox + s * dx + s * -1.0 * 24 * math.cos(d), oy + 27 + 24 * math.sin(d)), 4.0, 3.0, "long ear", 5.0)
        chain(f, ((ox + s * 11, oy + 9, 4 * s), (ox + s * 4, oy + 5 + 4 * s, 5 * s), (ox - s * 3, oy + 10 + 5 * s, 6 * s)), 3.4, 3.4, "fist", 3.6, step=4.6)
        bar(f, at(ox + s * 6, oy - 31), at(ox + s * 22, oy - 31), 3.6, 6.0, "long foot", 5.2)
        orb(f, ox + s * 27, oy - 17, 0.0, 3.4, "scut")
    bar(f, at(ox - 40, oy - 36), at(ox + 40, oy - 36), 3.4, 10.0, "ground", 7.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OnlyTwoToday": (only_two_today, "Four up on their hind legs: a bear, a meerkat on guard, a basilisk lizard running and two hares boxing.", "They have four. They are saving two. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
