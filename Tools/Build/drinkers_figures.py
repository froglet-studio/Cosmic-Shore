#!/usr/bin/env python3
"""Four ways to drink: a giraffe doing the splits, a zebra, a hen with her head back and a hummingbird at a flower."""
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




def thirsty_work(seed=0):
    """Four at the water, two above two: a giraffe with its front legs spread wide to get its head down; a zebra with its
    neck straight down; a hen with her head thrown back to let it run in; and a hummingbird at a flower."""
    f = Figure()

    def pool(ox, y, a, b):
        n = round((b - a) / 9.6)
        for k in range(n):
            f.plate(at(ox + a + (b - a) * (k + 0.5) / n, y + 1.0 * (-1) ** k), NEAR, RIGHT, (3.0, 14.0, 8.2), "water")
    # giraffe
    ox, oy = -60.0, 50.0
    shape(f, ((-36, 14), (-38, 26), (-24, 31), (-6, 29), (6, 22), (2, 12), (-14, 10)), ox, oy, 1.0, "giraffe", 9.0, 3.2)
    chain(f, ((ox + 4, oy + 18, 0), (ox + 18, oy + 6, 0), (ox + 32, oy - 10, 0)), 9.0, 5.4, "long neck", 6.4, step=4.8)
    shape(f, ((-7, 6), (2, 8), (8, 0), (10, -11), (4, -12), (-5, -2)), ox + 34, oy - 13, 1.0, "head", 7.0, 2.6, holes=((1, 1, 2.0),))
    for d in (0.9, 1.4):
        bar(f, at(ox + 36, oy - 6), at(ox + 36 + 10 * math.cos(d), oy - 6 + 10 * math.sin(d)), 2.2, 2.4, "knobbed horn", 4.4)
    for tx, z in ((-14, 6), (24, -6)):
        chain(f, ((ox + 1, oy + 12, 0.5 * z), (ox + 0.6 * tx, oy - 8, z), (ox + tx, oy - 29, z)), 4.2, 3.4, "front leg spread", 4.0, step=5.0)
    for x in (-35, -28):
        chain(f, ((ox + x, oy + 13, 0), (ox + x - 2, oy - 8, 0), (ox + x, oy - 29, 0)), 4.2, 3.4, "hind leg", 4.0, step=5.0)
    chain(f, ((ox - 38, oy + 25, 0), (ox - 44, oy + 12, 0), (ox - 44, oy + 2, 0)), 2.0, 2.8, "tail", 2.4, step=4.8)
    bar(f, at(ox - 50, oy - 33), at(ox + 28, oy - 33), 3.6, 10.0, "bank", 7.0)
    pool(ox, oy - 31, 28, 56)
    # zebra
    ox, oy = 58.0, 50.0
    for k in range(6):
        x = -30 + 9.0 * k
        h = (18, 22, 20, 19, 21, 18)[k]
        y = (6, 5, 4, 4, 5, 8)[k]
        bar(f, at(ox + x, oy + y - 0.5 * h), at(ox + x + 1.5, oy + y + 0.5 * h), 4.6, 9.0, "stripe of a zebra", 5.0)
    bar(f, at(ox - 30, oy + 15), at(ox + 16, oy + 15), 2.6, 5.0, "back", 5.0)
    bar(f, at(ox - 28, oy - 6), at(ox + 14, oy - 6), 2.6, 5.0, "belly", 5.0)
    chain(f, ((ox + 19, oy + 10, 0), (ox + 27, oy - 2, 0), (ox + 32, oy - 13, 0)), 13.0, 8.0, "striped neck", 3.6, step=8.0)
    shape(f, ((-6, 7), (3, 9), (8, 0), (9, -11), (3, -13), (-4, -3)), ox + 33, oy - 18, 1.0, "head", 7.0, 2.6, holes=((1, 2, 2.0),))
    for d in (0.9, 1.5):
        bar(f, at(ox + 34, oy - 10), at(ox + 34 + 11 * math.cos(d), oy - 10 + 11 * math.sin(d)), 3.4, 2.6, "ear", 4.6)
    for k in range(4):
        bar(f, at(ox + 20 + 3.6 * k, oy + 16 - 5.4 * k), at(ox + 25 + 3.6 * k, oy + 22 - 5.0 * k), 3.6, 3.0, "stiff mane", 4.6)
    for x in (-29, -22, 5, 12):
        chain(f, ((ox + x, oy - 6, 0), (ox + x, oy - 30, 0)), 4.4, 3.6, "leg", 4.4, step=5.0)
    chain(f, ((ox - 32, oy + 12, 0), (ox - 39, oy + 0, 0), (ox - 39, oy - 10, 0)), 2.0, 3.0, "tail", 2.6, step=4.8)
    bar(f, at(ox - 48, oy - 34), at(ox + 22, oy - 34), 3.6, 10.0, "bank", 7.0)
    pool(ox, oy - 33, 22, 54)
    # hen
    ox, oy = -58.0, -74.0
    shape(f, ((-30, 14), (-34, 24), (-26, 22), (-18, 8), (-4, 6), (6, 14), (14, 24), (20, 16), (20, -2), (10, -16), (-8, -20), (-24, -10)), ox, oy, 1.0, "hen", 11.0, 3.4)
    shape(f, ((-7, -6), (-8, 4), (-2, 10), (6, 8), (8, 0), (4, -7)), ox + 18, oy + 29, 1.0, "head thrown back", 9.0, 2.6, holes=((1, 3, 2.1),))
    bar(f, at(ox + 21, oy + 37), at(ox + 25, oy + 47), 4.0, 4.0, "beak to the sky", 4.8)
    for k in range(3):
        f.plate(at(ox + 14 - 4.0 * k, oy + 41 - 4.4 * k), NEAR, at(-0.7, 0.7), (4.0, 4.0, 4.6), "comb")
    bar(f, at(ox + 27, oy + 30), at(ox + 31, oy + 23), 3.4, 3.4, "wattle", 4.4)
    for d in (1.6, 1.0):
        f.plate(at(ox + 27 + 7 * math.cos(d), oy + 49 + 7 * math.sin(d)), NEAR, UP, (3.0, 3.0, 4.6), "drop")
    for x in (-6, 6):
        bar(f, at(ox + x, oy - 19), at(ox + x + 1, oy - 30), 2.8, 3.2, "leg", 4.6)
        bar(f, at(ox + x - 3, oy - 31), at(ox + x + 10, oy - 31), 2.6, 5.0, "toes", 4.8)
    bar(f, at(ox - 44, oy - 35), at(ox + 16, oy - 35), 3.6, 10.0, "bank", 7.0)
    pool(ox, oy - 34, 16, 48)
    # hummingbird
    ox, oy = 52.0, -56.0
    shape(f, ((-14, -14), (-10, 0), (0, 12), (8, 12), (10, 4), (2, -8), (-8, -18)), ox - 14, oy + 4, 1.0, "hummingbird", 8.0, 2.8)
    orb(f, ox - 5, oy + 22, 0.0, 5.4, "head")
    bar(f, at(ox + 1, oy + 22), at(ox + 29, oy + 19), 2.2, 2.6, "long bill", 5.0)
    for d in (4.1, 4.4):
        bar(f, at(ox - 26, oy - 12), at(ox - 26 + 17 * math.cos(d), oy - 12 + 17 * math.sin(d)), 4.0, 2.6, "tail", 5.0)
    for k in range(4):
        d = 2.0 + 0.24 * k
        o = at(ox - 16, oy + 11, 3)
        bar(f, o, o + at(math.cos(d), math.sin(d)) * (36 - 4 * k), 4.4, 2.2, "wing", 5.2)
    for k, (a, b) in enumerate(((0.55, 0), (0.0, 0), (-0.55, 0))):
        o = at(ox + 27, oy + 19)
        bar(f, o + at(math.cos(a), math.sin(a)) * 3, o + at(math.cos(a), math.sin(a)) * 25, 6.0, 3.0, "trumpet of a flower", 5.0)
    for d in (2.4, 1.8, 3.9, 4.5):
        o = at(ox + 30, oy + 19)
        bar(f, o + at(math.cos(d), math.sin(d)) * 8, o + at(math.cos(d), math.sin(d)) * 20, 7.0, 2.6, "petal", 5.0)
    chain(f, ((ox + 51, oy + 18, 0), (ox + 56, oy + 2, 0), (ox + 44, oy - 18, 0), (ox + 42, oy - 38, 0)), 3.0, 3.4, "flower stem", 3.4, step=5.4)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ThirstyWork": (thirsty_work, "Four ways to drink: a giraffe doing the splits, a zebra, a hen with her head back and a hummingbird at a flower.", "Only one of them asked for nectar. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
