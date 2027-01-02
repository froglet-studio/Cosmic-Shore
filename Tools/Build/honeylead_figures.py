#!/usr/bin/env python3
"""A honeyguide leading a honey badger to a wild bees' nest in a tree."""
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




def follow_me(seed=0):
    """A honeyguide leading a honey badger to a wild bees' nest: at the right a thick tree with a hole in the trunk and
    slabs of comb hanging in it, bees about; between, a small bird flying to it with its tail spread, looking back; at
    the left the honey badger trotting after, low and long, pale along the back and dark below, with great claws."""
    f = Figure()
    X, Y = -52.0, -34.0
    back = ((-36, 6), (-30, 16), (-14, 21), (6, 21), (20, 20), (30, 21), (40, 17), (47, 11), (38, 9), (24, 8), (6, 7), (-14, 6), (-28, 2))
    under = ((-36, 0), (-28, -3), (-14, 1), (6, 2), (24, 3), (38, 4), (50, 6), (54, 2), (50, -4), (38, -6), (26, -8), (16, -14), (-4, -15), (-20, -15), (-34, -12))
    shape(f, back, X, Y, 1.0, "pale back", 10.0, 4.0)
    dark = tuple((x, -4.0 - 5.0 * (i % 2), 4.4) for i, x in enumerate(range(-30, 34, 5)))
    shape(f, under, X, Y, 1.0, "dark side", 4.0, 4.4, holes=((41, 0, 4.4),) + dark)
    f.plate(at(X + 41.0, Y + 0.4, 6.0), NEAR, UP, (3.4, 4.0, 3.4), "eye")
    for pts, w in ((((28, -8, 7), (34, -20, 9), (32, -30, 9)), 8.0), (((18, -10, -7), (14, -20, -9), (18, -30, -9)), 7.4), (((-24, -10, 7), (-32, -20, 9), (-28, -30, 9)), 8.4), (((-14, -12, -7), (-10, -22, -9), (-14, -30, -9)), 7.4)):
        P = [(X + x, Y + y, z) for x, y, z in pts]
        chain(f, P, w, 0.8 * w, "leg", 6.0, step=4.8)
        x, y, z = P[-1]
        for i in range(3):
            chain(f, ((x + 2, y + 2 - 2.4 * i, z), (x + 9, y + 1 - 2.4 * i, z), (x + 14, y - 2 - 2.0 * i, z)), 2.6, 1.6, "claw", 2.6, step=3.6)
    chain(f, ((X - 35, Y + 4, 0), (X - 46, Y + 14, 0), (X - 48, Y + 24, 0)), 6.0, 3.4, "tail", 5.0, step=4.6)
    # the bird
    bx, by, k = 2.0, 40.0, 1.0
    shape(f, ((-20, 0), (-10, 7), (6, 10), (15, 12), (22, 8), (22, 2), (14, -4), (0, -8), (-12, -5)), bx, by, k, "bird", 6.0, 3.4, holes=((16, 7, 3.4),))
    f.plate(at(bx + 16.0, by + 7.0, 5.0), NEAR, UP, (2.8, 3.4, 2.8), "eye")
    bar(f, at(bx + 22.0, by + 5.0), at(bx + 30.0, by + 3.0), 3.0, 3.0, "bill", 4.0)
    for s, z in ((1.0, 5.0), (0.0, -6.0)):
        shape(f, ((8, 6), (2, 26), (-10, 42), (-22, 46), (-18, 30), (-12, 14), (-8, 4)), bx + 7.0 * (1 - s), by + 2.0, 0.9, "wing", 1.5, 4.0)
    for i in range(5):
        a = math.pi + 0.34 * (i - 2)
        bar(f, at(bx - 17.0, by), at(bx - 17.0, by) + 20.0 * at(math.cos(a), math.sin(a)), 4.2, 2.6, "tail feather", 4.8)
    # the tree and the nest in it
    trunk = ((40, -72), (46, -40), (46, 0), (42, 40), (36, 78), (52, 82), (62, 58), (72, 82), (88, 84), (80, 44), (82, 0), (82, -40), (92, -72))
    shape(f, trunk, 4.0, 0.0, 1.0, "trunk", 12.0, 4.8, holes=((64, 22, 15.0), (64, 6, 16.0), (64, -8, 14.0)))
    for i, L in enumerate((6, 4)):
        for j in range(L):
            f.plate(at(63.0 + 10.0 * i, 26.0 - 5.6 * j, 5.0), NEAR, UP, (6.4, 5.0, 5.0), "comb")
    for x, y in ((40, 24), (34, 6), (43, -10), (100, 26), (98, 2), (40, 58), (30, -14)):
        f.plate(at(x, y, 12.0), NEAR, RIGHT, (4.0, 4.0, 6.0), "bee")
        for s in (-1.0, 1.0):
            f.plate(at(x + 1.4 * s, y + 4.6, 12.0), NEAR, W.unit(at(0.6 * s, 1.0)), (2.6, 1.8, 4.6), "bee wing")
    for i in range(25):
        f.plate(at(-98.0 + 8.2 * i, -72.0, 4.0), UP, RIGHT, (30.0, 2.6, 7.6), "ground")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FollowMe": (follow_me, "A honeyguide leading a honey badger to a wild bees' nest in a tree.", "One finds it, one breaks it open, both eat. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
