#!/usr/bin/env python3
"""A weasel bounding home with a vole as heavy as itself."""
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




def out_of_all_proportion(seed=0):
    """A weasel carrying home a vole as heavy as itself: the weasel side on, bounding to the left, a long thin body
    arched high, a small flat head held up, round ears, short legs, a short tail; crosswise in its jaws the vole, a
    fat furry barrel with a blunt nose, small feet hanging and a short tail."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.86 * p + RIGHT * 10.0 - UP * 10.0, n, a, tuple(0.86 * v for v in s), part)
    body = ((-52, 34), (-40, 36), (-28, 30), (-14, 26), (0, 32), (14, 42), (30, 46), (46, 42), (60, 30), (70, 14), (78, 4), (88, 0), (88, -12), (76, -18),
            (62, -14), (50, 2), (38, 18), (26, 22), (14, 16), (2, 4), (-10, -6), (-24, -10), (-36, -2), (-46, 14))
    head = ((-88, 25), (-83, 31), (-72, 36), (-58, 38), (-46, 34), (-42, 24), (-50, 15), (-64, 14), (-78, 18), (-87, 20))
    shape(f, head, 0.0, 0.0, 1.0, "weasel head", 9.0, 3.8, holes=((-72, 28, 4.4),))
    f.plate(at(-72.0, 28.4, 7.0), NEAR, UP, (3.6, 4.0, 3.6), "eye")
    for i in range(7):                                                    # a round ear, close against the head
        t = math.pi * i / 6
        f.plate(at(-53.0 + 5.4 * math.cos(t), 36.0 + 5.4 * math.sin(t), 4.0), NEAR, at(-math.sin(t), math.cos(t)), (3.0, 4.0, 3.2), "ear")
    shape(f, body, 0.0, 0.0, 1.0, "weasel", 9.0, 4.2)
    def limb(pts, w):
        chain(f, pts, w, 0.7 * w, "leg", 6.0, step=4.6)
        x, y, z = pts[-1]
        for i in range(3):
            bar(f, at(x, y - 1.0 + 2.6 * (i - 1), z), at(x - 8.0, y - 2.4 + 3.2 * (i - 1), z), 2.4, 3.4, "paw", 4.4)
    limb(((-26, -4, 8), (-34, -16, 9), (-42, -26, 9)), 7.4)
    limb(((-14, -4, -8), (-14, -16, -9), (-22, -26, -9)), 7.0)
    limb(((80, -10, 8), (84, -18, 9), (72, -27, 9)), 8.6)
    limb(((66, -8, -8), (60, -18, -9), (48, -27, -9)), 7.8)
    chain(f, ((88, -4, 0), (100, 2, 0), (110, 12, 0)), 6.4, 3.0, "tail", 5.0, step=4.8)
    vole = ((-21, 2), (-17, 9), (-8, 13), (6, 13), (15, 8), (19, 0), (16, -8), (6, -12), (-8, -11), (-17, -7))
    X, Y = -77.0, 5.0                                                     # crosswise under its chin, tail hanging
    shape(f, vole, X, Y, 1.0, "vole", 9.0, 3.6, holes=((-12, 2, 4.0),))
    f.plate(at(X - 12.0, Y + 2.4, 7.0), NEAR, UP, (3.2, 4.0, 3.2), "eye")
    for x in (-8, -2, 8, 13):
        chain(f, ((X + x, Y - 10, 6), (X + x - 2, Y - 17, 6)), 3.0, 2.2, "vole foot", 3.0, step=3.6)
    chain(f, ((X + 18, Y - 3, 0), (X + 26, Y - 12, 0), (X + 27, Y - 24, 0)), 2.6, 1.6, "vole tail", 2.6, step=3.8)
    for i in range(26):
        f.plate(at(-104.0 + 8.4 * i, -34.0 + 1.4 * math.sin(1.7 * i), 6.0), UP, RIGHT, (30.0, 2.6, 7.8), "ground")
    for i in range(5):
        x = (-100.0, -44.0, 8.0, 56.0, 108.0)[i]
        for s, h in ((-1.0, 84.0), (0.2, 108.0 + 4.0 * i), (1.2, 74.0)):
            chain(f, ((x, -32, -20), (x + 3 * s, 0.4 * h - 32, -20), (x + 12 * s, h - 32, -20)), 4.4, 2.0, "grass", 2.2, step=6.4)
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OutOfAllProportion": (out_of_all_proportion, "A weasel bounding home with a vole as heavy as itself.", "The smallest hunter with fur, and it did not get the message. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
