#!/usr/bin/env python3
"""A little bat asleep in the jug of a pitcher plant."""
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


def room_for_one(seed=0):
    """A woolly bat at home in a pitcher plant: a tall jug hung from the end of a leaf by its own cord, lid open over it, the
    front cut away; the bat tucked in the neck of it with its big-eared face over the rim and its wings folded, and far
    below, the pool at the bottom that would have been for flies."""
    f = Figure()
    def rad(y):
        q = (62.0 - y) / 158.0                                            # from the rim to the foot
        return 37.0 + 6.0 * math.sin(math.pi * min(1.0, q * 1.15)) - 34.0 * max(0.0, q - 0.66) ** 1.5 / 0.2
    ys = [58.0 - 9.0 * i for i in range(18)]
    for i, y in enumerate(ys):
        r = max(5.0, rad(y))
        n = max(8, round(TAU * r / 9.0))
        for k in range(n):
            a = TAU * (k + 0.5 * (i % 2)) / n
            o = RIGHT * math.cos(a) + NEAR * math.sin(a)
            if abs(math.cos(a)) < 0.8 and -72.0 < y:                   # the window
                continue
            f.plate(at(0.0, y) + o * r, o, UP, (TAU * r / n * 0.93, 3.0, 8.4), "jug")
    for i in range(14):                                                   # the lips of the window, two wings down the front
        y = 46.0 - 8.6 * i
        r = rad(y)
        for g in (-1.0, 1.0):
            f.plate(at(g * r * 0.97, y, r * 0.42), W.unit(at(g * 0.6, 0.0, 1.0)), UP, (7.0, 4.0, 8.0), "jug wing")
    for k in range(26):                                                   # the ribbed rim, tipped up at the back
        a = TAU * k / 26
        o = RIGHT * math.cos(a) + NEAR * math.sin(a)
        if math.sin(a) > 0.1 and abs(math.cos(a)) < 0.72:                  # open where the bat looks out
            continue
        f.plate(at(0.0, 64.0 - 7.0 * math.sin(a)) + o * 40.0, W.unit(UP + o * 0.3), o, (6.4, 4.0, 11.0), "rim")
    for i in range(7):                                                    # the lid, a leaf held over the mouth
        for j in range(-3, 4):
            x, q = 6.8 * j, (i + 0.5) / 7
            if abs(x) > 26.0 * math.sin(math.pi * (0.12 + 0.82 * q)) ** 0.7:
                continue
            f.plate(at(x, 84.0 + 34.0 * q, -27.0 + 16.0 * q), W.unit(at(0.0, 0.6, 1.0)), UP, (6.4, 3.0, 5.6), "lid")
    # its cord and leaf
    chain(f, ((0, -98, 0), (10, -110, 0), (32, -112, 0), (54, -98, 0), (70, -72, 0), (78, -42, 0)), 5.0, 4.4, "cord", 5.0, step=6.0)
    blade = ((78, -44), (68, -24), (62, 4), (64, 34), (74, 62), (88, 84), (98, 58), (102, 30), (100, 0), (90, -26))
    shape(f, blade, 0.0, 0.0, 1.0, "leaf", 2.0, 5.2)
    chain(f, ((79, -40, 6), (82, 10, 7), (87, 74, 6)), 4.0, 2.4, "midrib", 3.0, step=6.0)
    # the pool
    for r in (4.0, 11.0, 18.0, 25.0):
        n = max(4, round(TAU * r / 6.6))
        for k in range(n):
            a = TAU * k / n
            o = RIGHT * math.cos(a) + NEAR * math.sin(a)
            f.plate(at(0.0, -66.0) + o * r, UP, W.unit(np.cross(o, UP)), (6.4, 3.0, TAU * r / n * 0.92), "pool")
    # the bat: face over the rim, wings shut round it like an umbrella
    face = ((0, 0), (8, 1), (13, 6), (14, 13), (18, 22), (21, 34), (12, 30), (6, 22), (0, 20), (-6, 22), (-12, 30), (-21, 34), (-18, 22), (-14, 13), (-13, 6), (-8, 1))
    shape(f, face, 0.0, 34.0, 1.62, "bat", 7.0, 3.6, holes=((-6.4, 12, 5.0), (6.4, 12, 5.0)))
    f.plate(at(0.0, 45.0, 14.0), NEAR, UP, (7.0, 5.0, 5.0), "snout")
    body = ((-15, 0), (-22, -8), (-16, -26), (-11, -42), (-4, -56), (0, -61), (4, -56), (11, -42), (16, -26), (22, -8), (15, 0))
    shape(f, body, 0.0, 30.0, 1.0, "bat", 5.0, 4.0)
    for g in (-1.0, 1.0):                                                 # the folded wings: long finger bones down its front
        for x0, x1, y1 in ((20.0, 3.0, -8.0), (12.0, 2.0, 2.0), (6.0, 1.6, 12.0)):
            chain(f, ((g * x0, 28.0, 11.0), (g * x0 * 0.95, 12.0, 12.5), (g * x1, y1 - 15.0, 10.0)), 2.6, 1.8, "folded wing", 3.0, step=6.0)
        f.plate(at(g * 18.0, 33.0, 12.0), NEAR, W.unit(at(g * 0.5, 1.0)), (3.0, 4.0, 9.0), "thumb")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "RoomForOne": (room_for_one, "A little bat asleep in the jug of a pitcher plant.", "The jug was made for drowning flies. This one takes a lodger instead, and is paid in droppings. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
