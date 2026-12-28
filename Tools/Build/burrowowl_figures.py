#!/usr/bin/env python3
"""A burrowing owl at the door of its burrow, with dung laid out to bring the beetles."""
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


def meant_to_smell(seed=0):
    """A burrowing owl at home, the ground cut open: the owl stands on its mound at the burrow's mouth on very long bare
    legs, round flat face with two big round eyes; round the door lie lumps of dung, and beetles come walking to it;
    the tunnel goes down and bends to a round room with a heap of eggs."""
    f = Figure()                                                          # the crystal is in the tunnel
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.92 * p - RIGHT * 27.0 + UP * 4.0, n, a, tuple(0.92 * v for v in s), part)
    owl = ((-14, -18), (-20, 0), (-21, 18), (-17, 32), (-10, 39), (0, 41), (10, 39), (17, 32), (21, 18), (20, 0), (14, -18), (0, -22))
    X, Y = -18.0, 62.0
    shape(f, owl, X, Y, 1.0, "owl", 11.0, 3.6, holes=((-8, 27, 6.4), (8, 27, 6.4)))
    for g in (-1.0, 1.0):
        f.plate(at(X + 8.0 * g, Y + 27.0, 5.0), NEAR, UP, (5.4, 5.4, 5.4), "eye")
        bar(f, at(X + 1.0 * g, Y + 31.0, 8.0), at(X + 15.0 * g, Y + 37.0, 8.0), 3.4, 3.0, "brow", 4.6)
        chain(f, ((X + 20 * g, Y + 16, 4), (X + 23 * g, Y, 4), (X + 18 * g, Y - 18, 4)), 5.4, 4.0, "wing", 5.0, step=5.0)
        chain(f, ((X + 7 * g, Y - 22, 0), (X + 7 * g, Y - 40, 0)), 4.0, 3.6, "leg", 4.0, step=4.4)
        for k in (-0.6, 0.0, 0.6):
            f.plate(at(X + (7.0 + 4.0 * k) * g, Y - 42.0, 6.0), UP, W.unit(at(k * g, 0.0, 1.0)), (2.4, 2.4, 9.0), "foot")
    f.plate(at(X, Y + 21.0, 9.0), NEAR, UP, (4.0, 5.0, 7.0), "bill")
    for r in (0, 1, 2):
        for i in range(4 - r % 2):
            f.plate(at(X - 9.0 + 6.0 * i + 3.0 * (r % 2), Y + 8.0 - 9.0 * r, 8.0), NEAR, W.unit(at(0.25 * (-1) ** i, 1.0)), (3.0, 3.0, 5.0), "spot")
    path = ((12.0, 26.0), (28.0, -2.0), (30.0, -18.0), (16.0, -38.0), (-8.0, -48.0))
    def near(x, y):
        best = 1e9
        p = np.array((x, y))
        for a, b in zip(path, path[1:]):
            a, b = np.array(a), np.array(b)
            q = np.clip(np.dot(p - a, b - a) / np.dot(b - a, b - a), 0, 1)
            best = min(best, float(np.linalg.norm(p - a - q * (b - a))))
        return best
    top = lambda x: 9.0 + 9.0 * math.exp(-((x + 18.0) / 26.0) ** 2)
    for i in range(23):
        x = -62.0 + 7.8 * i
        y = top(x)
        while y > -76.0:
            if near(x, y) > 12.0 and math.hypot((x + 24.0) / 1.25, y + 50.0) > 21.0:
                f.plate(at(x, y), NEAR, RIGHT, (7.2, 20.0, 7.0), "ground")
            y -= 8.0
    for x, y in ((-34.0, -59.0), (-24.0, -60.0), (-14.0, -59.0), (-29.0, -51.0), (-19.0, -51.0)):
        orb(f, x, y, 0.0, 4.6, "egg", 2.8)
    for x in (48.0, 60.0):
        for r in (0, 1):
            for i in range(6 - 2 * r):
                a = TAU * i / (6 - 2 * r)
                f.plate(at(x + (6.0 - 2.6 * r) * math.cos(a), 17.0 + 5.0 * r, (6.0 - 2.6 * r) * math.sin(a)), W.unit(at(math.cos(a), 0.6 + r, math.sin(a))), at(-math.sin(a), 0.0, math.cos(a)), (5.4, 4.0, 5.4), "dung")
    for x in (76.0, 91.0):                                                # the beetles
        for i, w in enumerate((3.4, 5.4, 6.4, 6.0, 4.0)):
            f.plate(at(x - 4.6 + 2.6 * i, 19.0 + 0.3 * w, 0.0), NEAR, UP, (2.3, 7.0, w), "beetle")
        for h in (-1.0, 0.0, 1.0):
            bar(f, at(x + 2.4 * h, 18.0, 4.0), at(x + 5.4 * h, 13.0, 6.0), 1.6, 1.6, "beetle leg", 5.0)
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ItIsMeantToSmell": (meant_to_smell, "A burrowing owl at the door of its burrow, with dung laid out to bring the beetles.", "Supper walks in by itself. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
