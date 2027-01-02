#!/usr/bin/env python3
"""A tuatara above the burrow it shares with a petrel."""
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


def shares_the_burrow(seed=0):
    """A tuatara and its lodger: a bank cut open, a burrow going down into it from the left; in the mouth of it the tuatara,
    a stout old lizard with a crest of spines down its back, and in the round room at the end a seabird on its one egg."""
    f = Figure()
    def top(x):
        return 44.0 + 0.1 * x
    path = ((-104, 40), (-84, 30), (-58, 8), (-34, -14), (0, -30), (26, -38))
    room = (46.0, -38.0, 38.0, 29.0)
    def off(x, y):
        best = 1e9
        for (x0, y0), (x1, y1) in zip(path, path[1:]):
            q = min(1.0, max(0.0, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2)))
            best = min(best, math.hypot(x - x0 - q * (x1 - x0), y - y0 - q * (y1 - y0)) - 16.0)
        r = math.hypot((x - room[0]) / room[2], (y - room[1]) / room[3])
        return min(best, (r - 1.0) * room[3], math.hypot(x, y) - 13.0)
    s = 6.6
    for i in range(-14, 15):
        for j in range(-14, 8):
            x, y = s * i, s * j
            if y > top(x) - 5.0 or y < -88.0:
                continue
            d = off(x, y)
            if d < 2.6:
                continue
            if d < 9.0:
                f.plate(at(x, y, 4.0), NEAR, UP, (s * 0.94, 14.0, s * 0.94), "burrow wall")
            elif (i + j) % 2 == 0:
                f.plate(at(x, y, -2.0), NEAR, UP, (s * 0.8, 3.0, s * 0.8), "earth")
    for i in range(29):
        x = -92.4 + 6.6 * i
        if x < -66.0:
            continue
        f.plate(at(x, top(x), 0.0), W.unit(at(-0.1, 1.0)), RIGHT, (30.0, 4.4, 6.3), "turf")
        if i % 3 == 0:
            for a in (-0.3, 0.05, 0.4):
                f.plate(at(x + 5.0 * a, top(x) + 8.0, 6.0 * a), NEAR, W.unit(at(a, 1.0)), (2.0, 2.0, 12.0), "grass")
    # the tuatara, walking out over the bank with its tail still in the burrow, drawn large above it
    tx, ty = 2.0, 82.0
    side = ((-84, 4), (-80, 14), (-68, 19), (-56, 16), (-46, 14), (-28, 18), (0, 19), (24, 14), (46, 6), (70, 0), (90, -8), (88, -12), (66, -8), (44, -6), (24, -8), (0, -11), (-28, -10), (-46, -4), (-58, -2), (-72, -4))
    shape(f, side, tx, ty, 1.0, "tuatara", 9.0, 4.4, holes=((-66, 10, 4.6),))
    for m in range(19):                                                   # the crest of soft spines
        x = -56.0 + 7.2 * m
        y = 15.0 + 4.0 * math.sin(math.pi * min(1.0, max(0.0, (x + 56) / 100.0))) - (0.2 * max(0.0, x - 24.0))
        l = 9.0 if x < 26 else 6.4
        f.plate(at(tx + x, ty + y + 0.5 * l, 0.0), NEAR, W.unit(at(0.45, 1.0)), (4.2, 3.0, l), "spine")
    for x, a in ((-38.0, -1.0), (30.0, 1.0)):
        for z in (9.0, -9.0):
            g = 1.0 if z > 0 else -0.4
            chain(f, ((tx + x, ty - 2, z), (tx + x + 11 * a * g, ty - 12, 1.6 * z), (tx + x + 3 * a * g, ty - 26, 1.6 * z)), 7.6, 5.0, "leg", 6.0, step=5.0)
            for t in (-6.0, 0.0, 6.0):
                f.plate(at(tx + x + 3 * a * g - 5.0 + t * 0.4, ty - 29.0, 1.6 * z + t), UP, RIGHT, (2.4, 3.0, 11.0), "claw")
    # the petrel on its egg
    bird = ((-30, 8), (-27, 14), (-18, 17), (-8, 15), (0, 8), (14, 6), (30, 2), (44, -2), (32, -8), (16, -14), (-2, -15), (-14, -10), (-20, 0), (-24, 6))
    shape(f, bird, 44.0, -40.0, 0.86, "petrel", 9.0, 3.8, holes=((-17, 10, 4.2),))
    for y, z in ((0.0, 13.0), (-5.0, 13.0)):
        f.plate(at(56.0, -40.0 + y, z), NEAR, W.unit(at(1.0, -0.2)), (4.0, 2.4, 26.0), "wing")
    f.plate(at(18.0, -34.0, 0.0), NEAR, W.unit(at(-0.35, -1.0)), (3.0, 3.4, 6.0), "hook")
    orb(f, 40.0, -59.0, 5.0, 7.6, "egg", 2.4)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SharesTheBurrow": (shares_the_burrow, "A tuatara above the burrow it shares with a petrel.", "The bird dug it and the old reptile moved in. One is out all day and the other all night, so they hardly ever meet. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
