#!/usr/bin/env python3
"""A gecko washing its own eye with its tongue."""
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


def no_eyelids():
    """A gecko licking its own eye: the head and neck of a gecko very large, side on, facing right, a long flat snout, a ridge of little beads over a great round eye with an upright slit in it, and a broad flat tongue that comes out of the front of the mouth, curls up over the snout and lies right across the eye; one foot below with five toes, each ending in a round pad."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.86 * p - RIGHT * 4.0, n, a, tuple(0.86 * v for v in s), part)
    eye = (2.0, 26.0, 19.0)
    shape(f, ((-96, -30), (-92, 6), (-76, 24), (-54, 34), (-32, 38), (-16, 46), (2, 50), (20, 45), (32, 34), (52, 26), (72, 18), (84, 8), (86, -2), (80, -8), (60, -10), (36, -12), (12, -16), (-8, -24), (-28, -36), (-52, -46), (-80, -48)), 0.0, 0.0, 1.0, "gecko", 11.0, 4.6, holes=(eye, (77.0, 7.0, 2.8), (-26.0, 0.0, 4.4)))
    for m in range(20):                                                   # the rim of the eye
        a = TAU * m / 20
        d = at(math.cos(a), math.sin(a))
        f.plate(at(eye[0], eye[1], 5.0) + d * 18.5, NEAR, W.unit(np.cross(d, NEAR)), (4.0, 8.0, 5.4), "eye rim")
    for m in range(5):                                                    # the slit
        f.plate(at(eye[0], eye[1] - 9.0 + 4.5 * m, 4.0), NEAR, UP, ((2.6, 4.4, 5.0, 4.4, 2.6)[m], 4.0, 4.3), "slit")
    for m in range(9):                                                    # beads over the eye
        a = 0.5 + 2.1 * m / 8
        f.plate(at(eye[0] + 27.0 * math.cos(a), eye[1] + 27.0 * math.sin(a), 3.0), NEAR, UP, (4.0, 7.0, 4.0), "bead")
    chain(f, ((82.0, -3.0, 8.0), (50.0, -4.0, 9.0), (20.0, -8.0, 9.0), (-4.0, -18.0, 8.0)), 2.4, 2.4, "mouth", 3.0, step=5.0)
    # the tongue
    T = ((84.0, 0.0, 3.0), (96.0, 6.0, 5.0), (99.0, 20.0, 8.0), (90.0, 34.0, 11.0), (72.0, 42.0, 14.0), (50.0, 44.0, 16.0), (28.0, 40.0, 16.0), (8.0, 33.0, 15.0), (-6.0, 27.0, 14.0))
    A, run = np.array(T), []                                              # a smooth curve through those points, one band per step
    for m in range(len(A) - 1):
        p0, p1, p2, p3 = A[max(0, m - 1)], A[m], A[m + 1], A[min(len(A) - 1, m + 2)]
        for q in (0.0, 0.25, 0.5, 0.75):
            run.append(0.5 * (2 * p1 + (p2 - p0) * q + (2 * p0 - 5 * p1 + 4 * p2 - p3) * q * q + (3 * p1 - p0 - 3 * p2 + p3) * q ** 3))
    run.append(A[-1])
    for m in range(len(run) - 1):
        a, b = at(*run[m]), at(*run[m + 1])
        r = m / (len(run) - 1)
        f.plate(0.5 * (a + b), NEAR, W.unit(b - a), (8.0 + 10.0 * r if r < 0.94 else 13.0, 5.0, float(np.linalg.norm(b - a)) - 0.2), "tongue")
    # the foot
    shape(f, ((-62, -46), (-52, -62), (-36, -74), (-18, -80), (-6, -80), (-4, -68), (-14, -64), (-26, -58), (-34, -48), (-36, -42)), 0.0, 0.0, 1.0, "leg", 9.0, 4.4)
    for a in (0.95, 0.4, -0.15, -0.7, -1.3):
        d = at(math.cos(a), math.sin(a))
        o = at(-8.0, -72.0, 8.0)
        for m in range(4):
            f.plate(o + d * (7.0 + 4.6 * m), NEAR, d, (4.6, 5.0, 4.4), "toe")
        for m, w in enumerate((8.0, 11.0, 8.0)):
            f.plate(o + d * (24.6 + 3.4 * m), NEAR, d, (w, 6.0, 3.2), "toe pad")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NoEyelids": (no_eyelids, "A gecko washing its own eye with its tongue.", "It has no eyelids to blink with. It has never needed any. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
