#!/usr/bin/env python3
"""Four elephants and four jobs for a trunk: picking leaves, drinking, showering and breathing while it swims."""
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




def one_nose(seed=0):
    """Four elephants side on, facing right, two above two, each with its trunk at a different job: pulling leaves off
    a branch overhead; down in water to drink; curled back over its head throwing a shower; and held up out of deep water to
    breathe while all the rest is under."""
    f = Figure()

    def elephant(ox, oy, feet=True):
        shape(f, ((-36, -12), (-40, 6), (-32, 20), (-10, 26), (4, 20), (6, 2), (4, -12)), ox, oy, 1.0, "body", 9.0, 3.8)
        shape(f, ((-9, 12), (-1, 17), (9, 12), (14, 0), (9, -9), (-3, -10), (-9, -2)), ox + 21, oy + 12, 1.0, "head", 7.0, 3.2, holes=((4, 5, 2.3),))
        shape(f, ((0, 11), (-13, 12), (-18, 0), (-12, -14), (-3, -11)), ox + 13, oy + 12, 1.0, "ear", 14.0, 3.4)
        for x in (-32, -21, -6, 2):
            chain(f, ((ox + x, oy - 13, 0), (ox + x, oy - 34, 0)), 7.4, 6.6, "leg", 7.0, step=5.2)
        chain(f, ((ox - 41, oy + 8, 0), (ox - 47, oy - 4, 0), (ox - 47, oy - 16, 0)), 2.4, 2.4, "tail", 3.0, step=4.8)

    def trunk(ox, oy, *p):
        chain(f, [(ox + 34, oy + 12, 0)] + [(ox + a, oy + b, 0) for a, b in p], 8.0, 4.4, "trunk", 7.0, step=4.6)

    def tusk(ox, oy):
        bar(f, at(ox + 28, oy + 1, 4), at(ox + 41, oy - 4, 4), 3.0, 3.4, "tusk", 4.8)

    def ground(ox, y, half):
        bar(f, at(ox - half, y), at(ox + half, y), 3.6, 10.0, "ground", 7.0)
    # leaves
    ox, oy = -62.0, 50.0
    elephant(ox, oy)
    ground(ox, oy - 37, 46)
    trunk(ox, oy, (44, 18), (48, 32), (44, 46), (36, 54))
    tusk(ox, oy)
    bar(f, at(ox - 14, oy + 62), at(ox + 58, oy + 57), 3.6, 5.0, "branch", 6.0)
    for i in range(7):
        o = at(ox - 9 + 10 * i, oy + 61.7 - 0.7 * i)
        for s in (-1.0, 1.0):
            f.plate(o + at(3, s * 7), NEAR, W.unit(at(3, s * 7)), (6.4, 2.6, 9.0), "leaf")
    # drinking
    ox, oy = 50.0, 50.0
    elephant(ox, oy)
    ground(ox - 14, oy - 37, 32)
    trunk(ox, oy, (43, 6), (46, -10), (45, -30))
    tusk(ox, oy)
    for k in range(5):
        for r in range(2):
            f.plate(at(ox + 27 + 9.2 * k + 4 * r, oy - 35 - 7 * r + 1.2 * (-1) ** k), NEAR, RIGHT, (3.0, 11.0, 7.8), "water")
    # shower
    ox, oy = -62.0, -74.0
    elephant(ox, oy)
    ground(ox, oy - 37, 46)
    trunk(ox, oy, (45, 18), (46, 34), (36, 44), (24, 42))
    tusk(ox, oy)
    for d in (2.55, 2.85, 3.15, 3.45, 3.75):
        for r in (8, 17, 26, 35):
            f.plate(at(ox + 20 + r * math.cos(d), oy + 43 + 0.8 * r * math.sin(d) - 0.006 * r * r), NEAR, at(math.cos(d), math.sin(d) - 0.02 * r), (2.6, 3.0, 5.4), "shower")
    # swimming, trunk up
    ox, oy = 52.0, -78.0
    elephant(ox, oy)
    trunk(ox, oy, (44, 20), (47, 36), (46, 50), (51, 57))
    for k in range(12):
        x = -56 + 10.0 * k
        if 36 < x < 58:
            continue
        for r in range(2):
            f.plate(at(ox + x + 4 * r, oy + 35 + 7 * r + 1.4 * (-1) ** k), NEAR, RIGHT, (3.0, 12.0, 8.4), "water")
    for x, y in ((-54, 14), (-58, -10), (20, -20), (36, -14), (52, 2), (22, -34), (-52, -34), (44, -32)):
        f.plate(at(ox + x, oy + y), NEAR, RIGHT, (2.4, 6.0, 8.0), "water")
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneNoseFourJobs": (one_nose, "Four elephants and four jobs for a trunk: picking leaves, drinking, showering and breathing while it swims.", "It can also smell with it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
