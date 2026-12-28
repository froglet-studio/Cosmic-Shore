#!/usr/bin/env python3
"""Jointed legs, told apart by counting: a beetle has six, a spider eight, a crab ten, and a centipede a pair on every ring."""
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




def count_them_twice(seed=0):
    """Animals with jointed legs, told apart by counting, all seen from above: a beetle with six; a spider with eight; a
    crab with ten, two of them claws; and a centipede with a pair on every ring."""
    f = Figure()
    # beetle
    ox, oy = -58.0, 48.0
    for s in (-1.0, 1.0):
        shape(f, ((1, 8), (13, 8), (18, -6), (14, -26), (5, -35), (1, -35)), ox + s * 0.8, oy, 1.0, "wing case", 8.0, 3.2, flip=s)
        for y, dy in ((13, 14), (-3, -2), (-18, -16)):
            chain(f, ((ox + s * 15, oy + y, 0), (ox + s * 28, oy + y + 0.5 * dy, 0), (ox + s * 34, oy + y + 1.3 * dy, 0)), 3.6, 2.8, "one of six legs", 3.2, step=5.2)
    shape(f, ((-15, -5), (-12, 9), (12, 9), (15, -5)), ox, oy + 15, 1.0, "shoulders", 8.0, 3.1)
    orb(f, ox, oy + 31, 0.0, 7.0, "head")
    # spider
    ox, oy = 58.0, 44.0
    n = 12
    shape(f, [(15 * math.cos(TAU * i / n), 19 * math.sin(TAU * i / n)) for i in range(n)], ox, oy - 17, 1.0, "spider's round belly", 9.0, 3.3)
    shape(f, ((-10, -8), (-12, 4), (-6, 13), (6, 13), (12, 4), (10, -8)), ox, oy + 11, 1.0, "front part", 7.0, 2.9)
    for s in (-1.0, 1.0):
        for a, e in ((1.12, 1.35), (0.42, 0.62), (-0.3, -0.5), (-0.95, -1.25)):
            b = at(ox + s * 11, oy + 9 + 6 * a)
            k = b + at(s * math.cos(a) * 24, math.sin(a) * 24)
            t = k + at(s * math.cos(e) * 27, math.sin(e) * 27)
            bar(f, b, k, 3.4, 3.4, "one of eight legs", 5.2)
            bar(f, k, t, 2.8, 2.8, "one of eight legs", 5.2)
    # crab
    ox, oy = -58.0, -62.0
    shape(f, ((-27, 0), (-20, 13), (0, 17), (20, 13), (27, 0), (18, -13), (0, -17), (-18, -13)), ox, oy, 1.0, "crab's broad shell", 9.0, 3.5)
    for s in (-1.0, 1.0):
        for i, y in enumerate((3, -4, -10, -15)):
            x0 = 27 - 3.2 * i
            chain(f, ((ox + s * x0, oy + y, 0), (ox + s * (x0 + 14), oy + y + 7 - 4 * i, 0), (ox + s * (x0 + 23 - i), oy + y - 6 - 5 * i, 0)), 3.4, 2.4, "one of its legs", 3.2, step=5.0)
        chain(f, ((ox + s * 20, oy + 13, 0), (ox + s * 32, oy + 23, 0)), 5.0, 6.0, "claw arm", 4.4, step=5.0)
        shape(f, ((-7, -5), (-9, 8), (-3, 22), (0, 10), (3, 22), (9, 8), (6, -5)), ox + s * 34, oy + 28, 1.0, "claw", 6.0, 2.8)
        bar(f, at(ox + s * 5, oy + 18), at(ox + s * 5, oy + 25), 2.4, 2.4, "eye on a stalk", 4.4)
    # centipede
    pts = [(18 + 96 * t, -60 + 17 * math.sin(TAU * 0.72 * t + 0.75)) for t in [i / 13.0 for i in range(14)]]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        A, B = at(*a), at(*b)
        L = np.linalg.norm(B - A)
        u = (B - A) / L
        v = np.cross(u, NEAR)
        for s in (-1.0, 1.0):
            f.plate((A + B) / 2 + v * s * 3.1, NEAR, u, (6.2 - 0.17 * i, 7.0, min(L * 0.86, 7.4)), "ring of the centipede")
            m = (A + B) / 2 + v * s * 7
            bar(f, m, m + v * s * 13 - u * 5, 2.4, 2.4, "a pair of legs on every ring", 5.0)
    A = at(*pts[0])
    orb(f, pts[0][0] - 4, pts[0][1] - 3, 0.0, 6.4, "head")
    for d in (2.5, 3.6):
        bar(f, A - at(9, 4), A - at(9, 4) + at(math.cos(d), math.sin(d)) * 20, 2.0, 2.2, "long feeler", 5.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "CountThemTwice": (count_them_twice, "Jointed legs, told apart by counting: a beetle has six, a spider eight, a crab ten, and a centipede a pair on every ring.", "Nobody has finished the last one. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
