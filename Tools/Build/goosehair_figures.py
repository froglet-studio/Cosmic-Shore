#!/usr/bin/env python3
"""A hair in its skin, twice: leaning at ease in the sun, and hauled upright by its little muscle in the cold."""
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




def strip(f, ox, y, part="ground", w=44.0):
    chain(f, ((ox - w, y - 1, 0), (ox, y + 1, 0), (ox + w, y - 1, 0)), 5.0, 5.0, part, 10.0, step=7.0)


def legs(f, ox, oy, xs, top, w, part="leg"):
    """Legs from the height top down to the ground, near ones in front and far ones behind."""
    for k, x in enumerate(xs):
        z = 7 if k % 2 else -7
        chain(f, ((ox + x, oy + top, z), (ox + x - 1, oy + 0.5 * top, z), (ox + x + 1, oy + 5, z)), w, 0.8 * w, part, 0.8 * w, step=5.2)


def beast(f, ox, oy, pts, part, eye=None, r=4.4, step=3.6, deep=1.0):
    """A whole outline filled in, with a hole for an eye and a lone tile in it."""
    shape(f, pts, ox, oy, 1.0, part, deep, step, holes=((eye[0], eye[1], r),) if eye else ())
    if eye:
        f.plate(at(ox + eye[0], oy + eye[1], 3), NEAR, UP, (3.3, 4.0, 3.3), "eye")


def ringof(f, cx, cy, R, part, w=4.4, th=12.0, step=6.2):
    n = round(TAU * R / step)
    for i in range(n):
        a = TAU * i / n
        d = RIGHT * math.cos(a) + UP * math.sin(a)
        f.plate(at(cx, cy) + d * R, NEAR, np.cross(d, NEAR), (w, th, TAU * R / n * 0.93), part)



def puffs_up_against_the_cold():
    """Why hair stands on end when it is cold, one block of skin twice side by side: at the left a hair leaning over in its pit, its small muscle long and slack, a sun above; at the right the same hair bolt upright, the muscle short and thick and pulling at its foot, the skin risen in a bump beside it, and a snow star above."""
    f = Figure()
    for s, warm in ((-1, True), (1, False)):
        ox = 46 * s + (2 if s < 0 else 0)
        g = lambda x, y, z=0.0: (ox + x, y, z)
        foot = (-6, -56)
        if warm:
            hair = [(-6, -52), (4, -30), (16, -2), (30, 24), (41, 36)]
            mus = [(-1, -46), (14, -36), (28, -22), (38, -10)]
            top = [(-34, 0), (-16, 0), (2, 0), (36, 0)]
        else:
            hair = [(-6, -52), (-5, -30), (-5, 0), (-5, 30), (-5, 62)]
            mus = [(0, -44), (11, -32), (24, -14)]
            top = [(-34, 0), (-24, 1), (-12, 8), (4, 8), (16, 1), (24, -5), (36, 0)]
        chain(f, [g(x, y, 2) for x, y in hair], 6.0, 2.6, "hair", 6.0, step=5.2)
        ringof(f, ox - 6, -58, 8.5, "root of the hair", 4.0, 9.0, 4.8)
        chain(f, [g(x, y) for x, y in mus], 3.0 if warm else 9.0, 3.0 if warm else 9.0, "muscle", 6.0, step=4.6)
        hx = 17 if warm else -5
        for (x0, y0), (x1, y1) in zip(top, top[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 5.4))
            for i in range(n):
                q = (i + 0.5) / n
                x, y = x0 + (x1 - x0) * q, y0 + (y1 - y0) * q
                if abs(x - hx) > 5.5:
                    f.plate(at(ox + x, y, 0), NEAR, RIGHT, (6.4, 11.0, 5.2), "skin")
        rim(f, [(ox + x, y) for x, y in ((-34, -4), (-34, -30), (-34, -58), (-34, -78), (-14, -78), (14, -78), (36, -78), (36, -58), (36, -30), (36, -4))], "block of skin", 3.4, 9.0, step=5.4, closed=False)
    ringof(f, -54, 56, 9, "sun", 4.0, 7.0, 4.8)
    for k in range(8):
        a = TAU * k / 8
        chain(f, ((-54 + 14 * math.cos(a), 56 + 14 * math.sin(a), 0), (-54 + 21 * math.cos(a), 56 + 21 * math.sin(a), 0)), 3.0, 2.6, "ray", 4.0, step=4.6)
    for k in range(6):
        a = TAU * k / 6 + math.pi / 6
        chain(f, ((76 + 3 * math.cos(a), 66 + 3 * math.sin(a), 0), (76 + 20 * math.cos(a), 66 + 20 * math.sin(a), 0)), 2.8, 2.8, "snow star", 4.0, step=4.6)
        for q in (-0.6, 0.6):
            chain(f, ((76 + 12 * math.cos(a), 66 + 12 * math.sin(a), 0), (76 + 12 * math.cos(a) + 7 * math.cos(a + q), 66 + 12 * math.sin(a) + 7 * math.sin(a + q), 0)), 2.2, 2.0, "snow star", 3.0, step=4.2)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "PuffsUpAgainstTheCold": (puffs_up_against_the_cold, "A hair in its skin, twice: leaning at ease in the sun, and hauled upright by its little muscle in the cold.", "A coat we no longer have. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
