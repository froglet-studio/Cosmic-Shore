#!/usr/bin/env python3
"""Four owls: a barn owl's heart of a face, a horned owl's tufts, a snowy owl like a snowball and a burrowing owl on long legs."""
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



def who_who_who_who(seed=0):
    """Four owls sitting face on, two over two: a barn owl with a heart for a face; a great horned owl with
    two tall tufts; a snowy owl, round and smooth and thickly feathered to the toes, on a heap of snow; and a burrowing owl, small, on long bare legs on
    a mound."""
    f = Figure()

    def eye(x, y, r=3.4):
        f.plate(at(x, y, 3), NEAR, UP, (r, 5.0, r), "eye")

    def beak(x, y):
        chain(f, ((x, y + 3, 4), (x, y - 6, 5)), 4.4, 2.4, "beak", 4.0, step=4.4)

    def toes(x, y, w):
        for s in (-1.0, 1.0):
            for d in (-3, 0, 3):
                f.plate(at(x + s * w + d, y, 5), NEAR, UP, (2.4, 4.0, 6.0), "toe")

    def bough(ox, y):
        chain(f, ((ox - 40, y - 2, 0), (ox, y + 1, 0), (ox + 40, y - 1, 0)), 7.0, 6.0, "bough", 8.0, step=7.0)
    # barn owl
    ox, oy = -56.0, 26.0
    bough(ox, oy)
    shape(f, ((-9, 0), (-17, 14), (-20, 32), (-19, 44), (-6, 41), (6, 41), (19, 44), (20, 32), (17, 14), (9, 0), (5, -14), (-5, -14)), ox, oy + 6, 1.0, "slim body", 5.0, 3.6)
    heart = [(0, 84), (-8, 89), (-18, 86), (-22, 74), (-18, 61), (0, 49), (18, 61), (22, 74), (18, 86), (8, 89)]
    rim(f, [(ox + x, oy + y) for x, y in heart], "heart-shaped face", 5.4, 8.0)
    for s in (-1.0, 1.0):
        eye(ox + s * 9, oy + 72, 5.4)
    beak(ox, oy + 63)
    toes(ox, oy + 6, 6)
    # great horned
    ox, oy = 56.0, 26.0
    bough(ox, oy)
    shape(f, ((-13, 2), (-24, 20), (-26, 40), (-23, 58), (-24, 70), (-27, 90), (-13, 79), (0, 77), (13, 79), (27, 90), (24, 70), (23, 58), (26, 40), (24, 20), (13, 2)), ox, oy + 4, 1.0, "big tufted owl", 1.0, 3.7, holes=((-10, 65, 6.8), (10, 65, 6.8)))
    for s in (-1.0, 1.0):
        eye(ox + s * 10, oy + 69, 5.4)
    beak(ox, oy + 61)
    toes(ox, oy + 5, 9)
    # snowy
    ox, oy = -56.0, -92.0
    for y, w in ((-9, 40), (-2, 30), (3, 17)):
        chain(f, ((ox - w, oy + y - 3, 0), (ox, oy + y, 0), (ox + w, oy + y - 3, 0)), 7.0, 7.0, "heap of snow", 14.0, step=6.4)
    body = [(27 * math.cos(a) * (1.0 if math.sin(a) < 0.3 else 0.86), 34 + 34 * math.sin(a)) for a in [TAU * (i + 0.5) / 18 for i in range(18)]]
    shape(f, body, ox, oy + 6, 1.0, "round smooth owl", 1.0, 3.7, holes=((-10, 50, 7.4), (10, 50, 7.4)))
    for s in (-1.0, 1.0):
        eye(ox + s * 10, oy + 56, 5.4)
        shape(f, ((-7, 0), (-8, 9), (8, 9), (7, 0)), ox + s * 10, oy + 1, 1.0, "feathered foot", 6.0, 2.8)
    beak(ox, oy + 48)
    # burrowing
    ox, oy = 56.0, -92.0
    chain(f, ((ox - 42, oy - 4, 0), (ox - 22, oy + 5, 0), (ox, oy + 9, 0), (ox + 22, oy + 5, 0), (ox + 42, oy - 4, 0)), 7.0, 7.0, "mound", 11.0, step=6.4)
    for s in (-1.0, 1.0):
        chain(f, ((ox + s * 6, oy + 14, 2), (ox + s * 7, oy + 36, 2)), 3.8, 4.4, "long bare leg", 4.0, step=5.0)
    toes(ox, oy + 13, 6)
    shape(f, ((-11, 36), (-17, 46), (-17, 56), (-18, 66), (-13, 75), (13, 75), (18, 66), (17, 56), (17, 46), (11, 36)), ox, oy, 1.0, "small flat-headed owl", 1.0, 3.3, holes=((-9, 64, 6.4), (9, 64, 6.4)))
    for s in (-1.0, 1.0):
        eye(ox + s * 9, oy + 64, 5.0)
    beak(ox, oy + 58)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WhoWhoWhoWho": (who_who_who_who, "Four owls: a barn owl's heart of a face, a horned owl's tufts, a snowy owl like a snowball and a burrowing owl on long legs.", "The answer is always who. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
