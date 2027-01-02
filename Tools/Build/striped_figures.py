#!/usr/bin/env python3
"""Four in stripes: a zebra, a tiger, a wasp and a clownfish."""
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




def wearing_stripes(seed=0):
    """Four in stripes, two above two, each a line round an animal with its bands filled in and dark between: a zebra, a
    tiger, a wasp and a clownfish."""
    f = Figure()

    def bands(side, ox, oy, xs, w, part, slant=0.0, deep=9.0):
        P = [(x, y) for x, y in side]
        for x in xs:
            ys = []
            for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
                if (x0 > x) != (x1 > x):
                    ys.append(y0 + (y1 - y0) * (x - x0) / (x1 - x0))
            if len(ys) >= 2 and max(ys) - min(ys) > 8:
                lo, hi = min(ys) + 3.0, max(ys) - 3.0
                bar(f, at(ox + x - slant * (hi - lo) / 2, oy + lo), at(ox + x + slant * (hi - lo) / 2, oy + hi), w, deep, part, 4.6)
        rim(f, [(ox + x, oy + y) for x, y in P], part, 2.6, 5.0, step=5.4)
    # zebra
    ox, oy = -64.0, 48.0
    bands(((-38, -4), (-40, 14), (-28, 19), (-6, 16), (14, 20), (18, 4), (12, -7), (-20, -7)), ox, oy, (-34, -25, -16, -7, 2, 11), 4.4, "zebra", 0.12)
    for k in range(4):
        bar(f, at(ox + 13 + 4.0 * k, oy + 19 + 6 * k), at(ox + 25 + 3.0 * k, oy + 9 + 7 * k), 3.4, 6.0, "striped neck", 4.8)
        bar(f, at(ox + 10 + 4.0 * k, oy + 21 + 6 * k), at(ox + 4 + 4.0 * k, oy + 28 + 6 * k), 3.6, 3.4, "stiff mane", 4.8)
    shape(f, ((-9, -4), (-8, 7), (2, 9), (20, -3), (19, -10), (6, -8)), ox + 31, oy + 41, 1.0, "head", 1.0, 2.8, holes=((1, 2, 2.6),))
    bar(f, at(ox + 25, oy + 49), at(ox + 21, oy + 60), 4.6, 3.4, "ear", 4.8)
    for x in (-35, -26, 5, 13):
        for y in (-12, -20, -28, -35):
            f.plate(at(ox + x, oy + y), NEAR, UP, (6.4, 5.0, 4.6), "ringed leg")
    chain(f, ((ox - 40, oy + 12, 0), (ox - 47, oy - 2, 0), (ox - 46, oy - 14, 0)), 2.4, 3.6, "tail", 3.0, step=4.8)
    # tiger
    ox, oy = 64.0, 40.0
    bands(((-36, -4), (-38, 12), (-24, 17), (0, 14), (18, 18), (22, 4), (14, -8), (-20, -8)), ox, oy, (-32, -23, -14, -5, 4, 13), 4.0, "tiger", -0.10)
    shape(f, ((-12, 6), (-13, 16), (-6, 13), (6, 13), (13, 16), (12, 6), (11, -6), (5, -13), (-5, -13), (-11, -6)), ox + 31, oy + 15, 1.0, "tiger's head", 1.0, 2.6, holes=((-5, 3, 2.4), (5, 3, 2.4), (0, 9.5, 1.6), (-10, -2, 1.8), (10, -2, 1.8)))
    for x, d in ((-33, -3), (-24, 4), (8, -3), (17, 4)):
        chain(f, ((ox + x, oy - 9, 0), (ox + x + d, oy - 26, 0)), 7.0, 6.0, "leg", 6.0, step=5.0)
        bar(f, at(ox + x + d - 2, oy - 30), at(ox + x + d + 7, oy - 30), 4.4, 7.0, "paw", 4.8)
    for k in range(6):
        a = 2.9 - 0.33 * k
        f.plate(at(ox - 41 - 3.0 * k + 0.62 * k * k, oy + 12 + 6.6 * k), NEAR, at(-0.35 + 0.16 * k, 1.0), (6.0, 5.0, 4.0), "ringed tail")
    # wasp
    ox, oy = -58.0, -72.0
    bands(((-42, 0), (-34, 10), (-18, 14), (-6, 8), (-2, 0), (-8, -8), (-20, -13), (-34, -9)), ox, oy, (-33, -23, -13), 5.0, "wasp")
    bar(f, at(ox - 43, oy), at(ox - 53, oy - 1), 2.6, 3.0, "sting", 4.8)
    shape(f, ((-9, -8), (-10, 4), (-2, 11), (9, 8), (11, -4), (2, -10)), ox + 13, oy + 3, 1.0, "wasp's chest", 5.0, 2.9)
    shape(f, ((-6, -8), (-6, 6), (1, 10), (8, 3), (7, -7), (1, -11)), ox + 32, oy + 2, 1.0, "head", 1.0, 2.6, holes=((2, 2, 2.6),))
    for d in (0.9, 0.35):
        chain(f, ((ox + 36, oy + 9, 2), (ox + 36 + 12 * math.cos(d), oy + 9 + 12 * math.sin(d) + 3, 2), (ox + 36 + 21 * math.cos(d), oy + 8 + 16 * math.sin(d), 2)), 2.2, 2.0, "feeler", 2.4, step=4.6)
    for (a, b), (c, d) in (((0, 26), (-22, 38)), ((-8, 20), (-34, 26))):
        rim(f, [(ox + 11, oy + 12), (ox + a, oy + b + 6), (ox + c, oy + d + 5), (ox + c - 3, oy + d - 2), (ox + a - 2, oy + b - 4)], "clear wing", 2.2, 2.6, z=3.0, step=5.2)
    for x, tx in ((8, -4), (13, 14), (19, 31)):
        chain(f, ((ox + x, oy - 7, 3), (ox + 0.5 * (x + tx) + 4, oy - 17, 4), (ox + tx, oy - 32, 3)), 2.6, 2.0, "leg", 2.8, step=4.8)
    # clownfish
    ox, oy = 56.0, -72.0
    side = ((-24, -4), (-24, 5), (-8, 19), (14, 20), (32, 8), (38, -1), (30, -11), (12, -19), (-8, -16))
    rim(f, [(ox + x, oy + y) for x, y in side], "clownfish", 2.8, 6.0, step=5.4)
    bands(side, ox, oy, (-17, -12, 2, 7, 12), 4.8, "clownfish")
    shape(f, ((21, 13), (30, 7), (35, -1), (29, -9), (21, -13)), ox, oy, 1.0, "clownfish's face", 1.0, 2.8, holes=((28, 3, 2.8),))
    for y, d in ((1, 2.75), (1, 3.14), (1, 3.53)):
        bar(f, at(ox - 26, oy + y), at(ox - 26 + 20 * math.cos(d), oy + y + 20 * math.sin(d)), 6.0, 4.0, "tail", 5.0)
    chain(f, ((ox - 10, oy + 23, 0), (ox + 2, oy + 29, 0), (ox + 18, oy + 26, 0)), 6.0, 5.0, "back fin", 3.4, step=4.8)
    chain(f, ((ox + 0, oy - 23, 0), (ox - 8, oy - 31, 0)), 6.4, 5.0, "fin", 3.4, step=4.8)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WearingStripes": (wearing_stripes, "Four in stripes: a zebra, a tiger, a wasp and a clownfish.", "They did not telephone first. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
