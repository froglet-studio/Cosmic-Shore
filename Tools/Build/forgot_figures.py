#!/usr/bin/env python3
"""A squirrel burying an acorn, the winter, and the oak it forgot about."""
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


def one_it_forgot():
    """How a squirrel plants an oak, in three pictures from left to right on one strip of ground, cut open: at the left a squirrel with a great curled tail, leaning down with both paws at a small hole that has an acorn in it; in the middle winter, a thick cap of snow over the ground, a few flakes above, and the acorn still lying below; at the right the same acorn split, a root going down and a young oak standing over it with lobed leaves."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.86 * p + RIGHT * 10.0 + UP * 8.0, n, a, tuple(0.86 * v for v in s), part)
    # squirrel, side on, facing right, bent over the hole
    shape(f, ((-58, -24), (-54, -14), (-50, -4), (-52, 6), (-46, 12), (-43, 20), (-39, 12), (-34, 8), (-29, 0), (-30, -5), (-38, -8), (-40, -16), (-33, -24), (-40, -26), (-48, -28), (-66, -30), (-74, -26), (-72, -14), (-66, -4), (-58, 2)), -10.0, 8.0, 1.12, "squirrel", 13.0, 3.8, holes=((-39.5, 2.0, 2.6),))
    shape(f, ((-84, -24), (-98, -16), (-108, 2), (-109, 24), (-101, 42), (-88, 50), (-75, 46), (-68, 35), (-70, 26), (-78, 30), (-85, 28), (-88, 16), (-86, 4), (-80, -8)), 0.0, 0.0, 1.0, "squirrel tail", 11.0, 4.2)
    for z in (-3.5, 3.5):
        chain(f, ((-57.0, -4.0, z), (-54.0, -18.0, z), (-57.0, -32.0, z)), 5.0, 3.6, "paw", 4.4, step=5.0)
    def acorn(x, y, u=UP):
        s = W.unit(np.cross(u, NEAR))
        p = at(x, y)
        for m, w in enumerate((9.0, 11.0)):
            f.plate(p + u * (4.0 + 3.4 * m), NEAR, u, (12.4 - 4.0 * m, 11.0, 3.2), "acorn cup")
        for m, w in enumerate((9.4, 8.4, 5.0)):
            f.plate(p - u * (0.4 + 3.6 * m), NEAR, u, (w, 9.0, 3.4), "acorn")
    for x in (-60.0, 2.0):
        acorn(x, -46.0, W.unit(at(0.3, 1.0)))
    acorn(62.0, -46.0, W.unit(at(0.9, 0.5)))
    # the ground: strips, open round each acorn; the first hole is open to the sky
    for m in range(30):
        x = -101.0 + 202.0 * (m + 0.5) / 30
        gap = [h for h in (-60.0, 2.0, 62.0) if abs(x - h) < 11.0]
        if not gap:
            f.plate(at(x, -49.0), NEAR, UP, (6.2, 15.0, 40.0), "soil")
        else:
            f.plate(at(x, -65.0 if gap[0] < 60.0 else -72.0), NEAR, UP, (6.2, 15.0, 8.0), "soil")
            if gap[0] > -50.0:
                f.plate(at(x, -31.4), NEAR, UP, (6.2, 15.0, 5.0), "turf")
    # winter
    for m in range(8):
        x = -21.0 + 46.0 * (m + 0.5) / 8
        h = 13.0 + 3.0 * math.sin(m * 1.1)
        f.plate(at(x, -28.6 + 0.5 * h), NEAR, UP, (5.4, 19.0, h), "snow")
    for x, y in ((-20.0, 8.0), (-4.0, 26.0), (18.0, 8.0), (14.0, 32.0), (-20.0, 38.0), (2.0, 48.0), (-30.0, 58.0), (22.0, 60.0)):
        for a in (0.0, math.pi / 3, 2 * math.pi / 3):
            for g in (-1.0, 1.0):
                d = at(math.cos(a), math.sin(a)) * g
                f.plate(at(x, y) + d * 3.4, NEAR, d, (1.8, 2.2, 4.4), "flake")
    # the young oak
    chain(f, ((62.0, -38.0), (63.0, -10.0), (61.0, 20.0), (64.0, 50.0)), 6.0, 4.0, "stem", 5.0, step=6.0)
    chain(f, ((64.0, -54.0), (61.0, -68.0), (64.0, -86.0)), 4.6, 2.4, "root", 4.0, step=5.0)
    for x0, y0, a, k in ((62.0, -4.0, 0.35, 1.0), (62.0, 6.0, 2.75, 1.0), (62.0, 26.0, 0.55, 1.1), (62.0, 34.0, 2.55, 1.05), (64.0, 50.0, 1.55, 1.15)):
        u = W.unit(at(math.cos(a), math.sin(a)))
        for m, w in enumerate((3.0, 10.0, 6.0, 14.0, 8.0, 14.0, 7.0)):   # lobes: wide and narrow by turns
            f.plate(at(x0, y0) + u * (k * (4.0 + 4.2 * m)), NEAR, u, (k * w, 3.0, k * 4.0), "oak leaf")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneItForgot": (one_it_forgot, "A squirrel burying an acorn, the winter, and the oak it forgot about.", "It hid a hundred and remembered ninety-nine. That is how you plant a wood. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
