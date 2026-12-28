#!/usr/bin/env python3
"""Four birds' heads and what they wear: a cockatoo, a hoopoe, a cassowary and a crowned crane."""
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




def hats_on(seed=0):
    """Four birds' heads side on, facing right, two over two, each known by what it wears: a cockatoo with a fan of curling
    feathers and a hooked bill, a hoopoe with a spread fan tipped with dots and a long thin bill, a cassowary with a tall
    helmet and a wattle, and a crowned crane with a round spray of stiff bristles."""
    f = Figure()

    def curve(pts, w0, w1, part, step=4.8):
        chain(f, pts, w0, w1, part, 3.4, step=step)
    # cockatoo
    ox, oy = -52.0, 46.0
    P = lambda *p: [(ox + x, oy + y, 0) for x, y in p]
    shape(f, ((-22, -34), (-26, -14), (-20, 8), (-8, 18), (8, 16), (16, 8), (14, -6), (4, -16), (2, -34)), ox, oy, 1.0, "cockatoo", 3.0, 3.3, holes=((3, 3, 4.0),))
    f.plate(at(ox + 3, oy + 3, 2), NEAR, UP, (2.6, 2.6, 2.6), "eye")
    curve(P((18, 8), (28, 2), (29, -10), (22, -18)), 9.0, 3.0, "hooked bill")
    curve(P((14, -10), (20, -16)), 6.0, 4.0, "lower bill")
    for i in range(6):
        a = math.radians(98 + 13 * i)
        b = a - 0.55
        x, y = 4 - 4.2 * i, 19 - 1.2 * i
        L = 31.0 - 2.4 * i
        curve(P((x, y), (x + L * 0.6 * math.cos(a), y + L * 0.6 * math.sin(a)), (x + L * 0.6 * math.cos(a) + L * 0.5 * math.cos(b), y + L * 0.6 * math.sin(a) + L * 0.5 * math.sin(b))), 4.6, 3.0, "crest feather")
    # hoopoe
    ox, oy = 38.0, 46.0
    shape(f, ((-20, -34), (-22, -14), (-16, 4), (-4, 12), (8, 8), (13, 0), (8, -10), (0, -18), (-2, -34)), ox, oy, 1.0, "hoopoe", 3.0, 3.2, holes=((1, 0, 3.6),))
    f.plate(at(ox + 1, oy, 2), NEAR, UP, (2.4, 2.6, 2.4), "eye")
    curve(P((15, 0), (34, -5), (52, -16)), 4.6, 1.8, "long bill")
    for i in range(8):
        a = math.radians(66 + 16 * i)
        x, y = -5 + 9 * math.cos(a), 3 + 9 * math.sin(a)
        c = (math.cos(a), math.sin(a))
        curve(P((x + 3 * c[0], y + 3 * c[1]), (x + 30 * c[0], y + 30 * c[1])), 3.4, 5.6, "crest feather")
        f.plate(at(ox + x + 38 * c[0], oy + y + 38 * c[1]), NEAR, at(*c), (6.6, 3.4, 6.4), "dark tip")
    # cassowary
    ox, oy = -52.0, -66.0
    shape(f, ((-24, -44), (-20, -20), (-16, 2), (-6, 12), (10, 9), (16, 1), (8, -8), (-2, -16), (-4, -44)), ox, oy, 1.0, "cassowary", 3.0, 3.3, holes=((3, 1, 3.8),))
    f.plate(at(ox + 3, oy + 1, 2), NEAR, UP, (2.4, 2.6, 2.4), "eye")
    shape(f, ((-13, 8), (-17, 24), (-10, 40), (2, 45), (11, 34), (12, 10), (0, 12)), ox, oy, 1.0, "helmet", 4.0, 3.4)
    curve(P((18, 3), (32, 0), (42, -5)), 6.6, 2.4, "bill")
    curve(P((14, -4), (28, -7), (37, -8)), 4.0, 2.2, "bill")
    for x in (2, 9):
        curve(P((x, -18), (x + 2, -34), (x, -46)), 4.0, 5.6, "wattle")
    # crowned crane
    ox, oy = 38.0, -66.0
    shape(f, ((-16, -44), (-14, -20), (-14, 0), (-6, 9), (8, 7), (14, 0), (6, -9), (-2, -18), (-4, -44)), ox, oy, 1.0, "crowned crane", 3.0, 3.2, holes=((2, 0, 3.4),))
    f.plate(at(ox + 2, oy, 2), NEAR, UP, (2.4, 2.6, 2.4), "eye")
    curve(P((15, 1), (28, -2), (40, -6)), 5.0, 2.2, "bill")
    curve(P((2, -16), (4, -28)), 4.4, 3.4, "wattle")
    for i in range(15):
        a = math.radians(38 + 10.4 * i)
        for z in (-3.0, 4.0):
            r = 40.0 if z > 0 else 34.0
            c = (math.cos(a + 0.03 * z), math.sin(a + 0.03 * z))
            bar(f, at(ox - 5 + 13 * c[0], oy + 1 + 13 * c[1], z), at(ox - 5 + r * c[0], oy + 1 + r * c[1], 2.4 * z), 1.7, 1.9, "bristle", 5.4)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HatsOn": (hats_on, "Four birds' heads and what they wear: a cockatoo, a hoopoe, a cassowary and a crowned crane.", "Feathers, feathers, a helmet, a firework. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
