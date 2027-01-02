#!/usr/bin/env python3
"""A mussel dangling a minnow made of its own skin in front of a bass."""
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


def not_a_minnow(seed=0):
    """A pocketbook mussel fishing with its own skin: at the bottom a mussel lying on gravel, its two
    shells gaping; from the gap a flap of skin shaped just like a small fish, with an eye spot and a tail; and
    coming at it from the right a big bass, its mouth wide open."""
    f = Figure()
    hx, hy = -92.0, -52.0                                                  # the hinge, at the left
    for lean, up in ((0.50, 1.0), (-0.10, -1.0)):                          # two shells gaping like a book
        ct, st = math.cos(lean), math.sin(lean)
        for j in range(11):
            u = -1.0 + 2.0 * (j + 0.5) / 11
            r = math.sqrt(1.0 - u * u) ** 0.8
            for i in range(9):
                a = math.pi * (i + 0.5) / 9
                x, y, z = 38.0 + 38.0 * u, up * 21.0 * r * math.sin(a), 21.0 * r * math.cos(a)
                nx, ny = u * 0.55, up * math.sin(a)
                p = at(hx + ct * x - st * y, hy + st * x + ct * y, z)
                f.plate(p, W.unit(at(ct * nx - st * ny, st * nx + ct * ny, math.cos(a))), W.unit(at(ct, st)), (math.pi * 21.0 * r / 9 * 0.9, 3.4 + 1.8 * (j % 2), 6.4), "shell")
    c, s = math.cos(0.16), math.sin(0.16)
    lure = ((34, 0), (28, 8), (14, 11), (0, 10), (-12, 5), (-20, 4), (-34, 11), (-30, 0), (-34, -11), (-20, -4), (-12, -5), (0, -9), (14, -10), (28, -7))
    lx, ly = 0.0, -36.0
    shape(f, [(c * x - s * y, s * x + c * y) for x, y in lure], lx, ly, 0.92, "lure", 2.4, 3.2, holes=((c * 21 - s * 2, s * 21 + c * 2, 4.4),))
    f.plate(at(lx + 18.6, ly + 5.0), NEAR, UP, (3.0, 5.0, 3.0), "eye spot")
    for y in (-7.0, 0.0, 7.0):                                             # it is all one skin with what is inside
        chain(f, ((lx - 30.0, ly - 4.0 + y, 0.0), (-52.0, -43.0 + 0.8 * y, 0.0), (-74.0, -49.0 + 0.3 * y, 0.0)), 6.4, 5.0, "flap", 5.0, step=5.0)
    bass = ((-50, 25), (-38, 31), (-20, 33), (4, 31), (28, 20), (44, 8), (62, 21), (57, 1), (62, -20), (44, -8), (28, -17), (4, -26), (-18, -29), (-36, -27), (-52, -19), (-49, -13), (-34, -8), (-26, 2), (-36, 12), (-51, 19))
    c, s, k, bx, by = math.cos(0.42), math.sin(0.42), 0.86, 50.0, 30.0
    def b(x, y, z=0.0):
        return (bx + k * (c * x - s * y), by + k * (s * x + c * y), z)
    shape(f, [(c * x - s * y, s * x + c * y) for x, y in bass], bx, by, k, "bass", 7.0, 4.2, holes=((c * -24 - s * 18, s * -24 + c * 18, 7.6),))
    for z in (8.0, -8.0):
        f.plate(at(*b(-24.0, 18.0, z)), NEAR, UP, (5.0, 4.0, 5.0), "eye")
    for i in range(7):                                                     # spines on its back
        f.plate(at(*b(-12.0 + 6.6 * i, 42.0 - 0.36 * i * i)), NEAR, W.unit(at(c * 0.3 - s, s * 0.3 + c)), (2.6, 2.4, 13.0 - 0.9 * i), "spine")
    chain(f, (b(-8, -6, 10.0), b(5, -13, 14.0), b(16, -13, 15.0)), 9.0, 5.6, "side fin", 3.0, step=5.0)
    rnd = np.random.RandomState(2)
    for i in range(27):                                                    # gravel
        for j in range(3):
            x = -92.0 + 7.0 * i + 3.0 * (j % 2)
            f.plate(at(x, -78.0 - 6.0 * j, 10.0 - 10.0 * j + 3.0 * rnd.rand()), NEAR, W.unit(at(rnd.rand() - 0.5, 1.0)), (5.6, 7.0, 5.0), "gravel")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NotAMinnow": (not_a_minnow, "A mussel dangling a minnow made of its own skin in front of a bass.", "It has no eyes, so it has never seen a fish, or how good the likeness is. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
