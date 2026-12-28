#!/usr/bin/env python3
"""Four carrying something home: a leafcutter ant and a leaf, a dung beetle and its ball, a squirrel and a nut, a stork and a stick."""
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




def hands_full(seed=0):
    """Four on their way home with something, two above two: a leafcutter ant holding a piece of leaf over its head like a
    sail; a dung beetle pushing its ball with its back feet; a squirrel with a nut in its mouth; and a stork flying with a
    stick for its nest."""
    f = Figure()
    # leafcutter ant, side on
    ox, oy = -58.0, 46.0
    orb(f, ox - 24, oy - 6, 0.0, 10.0, "ant", 5.0)
    orb(f, ox - 6, oy - 4, 0.0, 5.6, "ant")
    shape(f, ((-8, -6), (-9, 5), (0, 10), (9, 5), (10, -5), (2, -8)), ox + 14, oy + 0, 1.0, "ant's head", 9.0, 2.8, holes=((3, 2, 2.1),))
    for x, dx in ((-11, -11), (-6, 0), (-1, 11)):
        chain(f, ((ox + x, oy - 8, 4), (ox + x + dx, oy - 1, 6), (ox + x + 1.7 * dx, oy - 25, 5)), 2.2, 1.8, "leg", 2.6, step=5.0)
    chain(f, ((ox + 20, oy + 7, 3), (ox + 32, oy + 14, 3), (ox + 42, oy + 5, 3)), 1.9, 1.7, "bent feeler", 2.2, step=4.8)
    for d in (0.35, -0.1):
        bar(f, at(ox + 24, oy - 1, 3), at(ox + 24 + 9 * math.cos(d), oy - 1 + 9 * math.sin(d), 3), 2.6, 3.0, "jaw", 4.6)
    bar(f, at(ox + 14, oy + 9, 2), at(ox + 8, oy + 19, 2), 3.0, 3.0, "stalk of the leaf", 4.8)
    shape(f, ((6, 0), (24, 10), (28, 28), (14, 42), (-8, 44), (-28, 34), (-34, 18), (-24, 16), (-20, 8), (-8, 8)), ox + 2, oy + 18, 1.0, "piece of leaf", 4.0, 4.0)
    bar(f, at(ox - 54, oy - 29), at(ox + 54, oy - 29), 3.4, 10.0, "ground", 7.0)
    # dung beetle
    ox, oy = 60.0, 44.0
    n = 18
    shape(f, [(24 * math.cos(TAU * i / n), 24 * math.sin(TAU * i / n)) for i in range(n)], ox - 26, oy + 0, 1.0, "ball", 20.0, 4.4)
    shape(f, ((-16, 14), (-6, 18), (10, 4), (15, -10), (8, -16), (-8, -6), (-18, 4)), ox + 22, oy - 1, 1.0, "beetle", 11.0, 3.1)
    shape(f, ((-6, 4), (4, 7), (9, -1), (3, -8), (-6, -5)), ox + 38, oy - 17, 1.0, "head like a rake", 8.0, 2.6)
    for x, y, p, q in ((8, 8, (0, 20), (-8, 14)), (12, 0, (2, 6), (-4, -2))):
        chain(f, ((ox + x, oy + y, 6), (ox + p[0] + 2, oy + p[1], 7), (ox + q[0], oy + q[1], 8)), 2.8, 2.4, "back leg on the ball", 3.0, step=4.6)
    for x, y, tx in ((30, -12, 48), (26, -14, 26)):
        chain(f, ((ox + x, oy + y, 5), (ox + tx, oy + y - 1, 6), (ox + tx + 4, oy - 25, 5)), 2.8, 2.4, "front leg", 3.0, step=4.6)
    bar(f, at(ox - 54, oy - 27), at(ox + 54, oy - 27), 3.4, 10.0, "ground", 7.0)
    # squirrel
    ox, oy = -56.0, -74.0
    shape(f, ((-22, -12), (-20, 4), (-6, 13), (12, 13), (20, 6), (16, -8), (0, -14)), ox, oy, 1.0, "squirrel", 9.0, 3.2)
    shape(f, ((-8, -5), (-9, 6), (0, 12), (10, 6), (16, -1), (10, -7)), ox + 25, oy + 15, 1.0, "head", 9.0, 2.7, holes=((4, 3, 2.2),))
    bar(f, at(ox + 21, oy + 25), at(ox + 18, oy + 37), 4.4, 3.0, "tufted ear", 5.0)
    orb(f, ox + 47, oy + 11, 0.0, 6.4, "nut in its mouth")
    bar(f, at(ox + 49, oy + 17), at(ox + 50, oy + 22), 5.6, 5.0, "cup", 4.4)
    shape(f, ((-20, -9), (-34, -8), (-46, 4), (-50, 22), (-44, 36), (-30, 42), (-18, 36), (-20, 28), (-28, 28), (-32, 18), (-26, 6), (-19, 2)), ox, oy, 1.0, "big tail", 9.0, 3.3)
    for x, tx in ((14, 26), (8, 12), (-12, -4), (-17, -20)):
        chain(f, ((ox + x, oy - 7, 3), (ox + tx, oy - 25, 3)), 4.4, 3.4, "leg", 4.0, step=4.8)
        bar(f, at(ox + tx, oy - 27, 3), at(ox + tx + 7, oy - 27, 3), 3.0, 4.4, "foot", 4.6)
    chain(f, ((ox - 52, oy - 33, 0), (ox + 54, oy - 31, 0)), 6.0, 5.0, "bough", 8.0, step=7.0)
    # stork flying with a stick
    ox, oy = 58.0, -70.0
    shape(f, ((-24, -2), (-10, 7), (8, 7), (20, 3), (12, -6), (-8, -7)), ox - 2, oy, 1.0, "stork", 9.0, 3.1)
    chain(f, ((ox + 18, oy + 3, 0), (ox + 30, oy + 5, 0), (ox + 38, oy + 6, 0)), 5.0, 5.0, "neck", 5.0, step=4.6)
    orb(f, ox + 44, oy + 6, 0.0, 4.8, "head")
    bar(f, at(ox + 49, oy + 5), at(ox + 68, oy + 2), 3.2, 3.4, "long bill", 5.0)
    chain(f, ((ox + 56, oy - 24, 3), (ox + 63, oy + 3, 4), (ox + 66, oy + 28, 3)), 3.2, 2.4, "stick for the nest", 3.2, step=5.0)
    bar(f, at(ox + 65, oy + 14, 3), at(ox + 74, oy + 23, 3), 2.2, 2.4, "twig on it", 5.0)
    chain(f, ((ox - 24, oy - 2, 0), (ox - 58, oy - 6, 0)), 2.8, 2.4, "legs trailing", 3.4, step=5.4)
    shape(f, ((-8, 2), (-20, 24), (-26, 40), (-10, 40), (2, 28), (10, 4)), ox, oy + 4, 1.0, "wing up", 4.0, 3.4)
    for k in range(4):
        d = 2.35 - 0.2 * k
        o = at(ox - 26 + 5.0 * k, oy + 44)
        bar(f, o, o + at(math.cos(d), math.sin(d)) * 13, 3.0, 2.4, "wing finger", 5.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HandsFull": (hands_full, "Four carrying something home: a leafcutter ant and a leaf, a dung beetle and its ball, a squirrel and a nut, a stork and a stick.", "Somebody else could get the door. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
