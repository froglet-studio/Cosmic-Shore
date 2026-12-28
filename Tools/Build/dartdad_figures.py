#!/usr/bin/env python3
"""A poison frog carrying three tadpoles on its back to the pool in a bromeliad."""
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


def lift_home(seed=0):
    """A poison frog carrying its tadpoles: a small frog side on, climbing a leaf to the right, smooth round body, big
    eye, toe pads, dark spots cut in its skin, and on its back three tadpoles lying flat, round heads and wavy
    tails; ahead of it a bromeliad, a rosette of broad pointed leaves with a pool of water in the middle."""
    f = Figure()
    frog = ((-44, -14), (-40, 2), (-26, 16), (-8, 27), (6, 38), (18, 47), (30, 48), (42, 40), (47, 32), (42, 25), (28, 20), (20, 10), (12, -2), (-4, -12), (-24, -18))
    spots = ((-26, 2, 4.4), (-12, 12, 4.4), (-12, -4, 4.2), (4, 22, 4.2), (4, 6, 4.4))
    X, Y = -34.0, 22.0
    shape(f, frog, X, Y, 0.95, "frog", 11.0, 3.8, holes=spots + ((29, 37, 5.0),))
    f.plate(at(X + 27.6, Y + 35.0, 5.0), NEAR, UP, (4.0, 4.0, 4.0), "eye")
    def limb(pts, w):
        chain(f, pts, w, 0.7 * w, "frog leg", 6.0, step=5.0)
        x, y, z = pts[-1]
        for h in (-0.5, 0.2, 0.9):
            d = W.unit(at(1.0, h - 0.2))
            bar(f, at(x, y, z), at(x, y, z) + 8.0 * d, 2.4, 2.2, "toe", 4.6)
            f.plate(at(x, y, z) + 10.0 * d, NEAR, d, (4.8, 4.0, 4.4), "toe pad")
    limb(((X + 16, Y + 6, 8), (X + 26, Y - 6, 11), (X + 16, Y - 24, 11), (X + 24, Y - 34, 11)), 6.4)
    limb(((X - 34, Y - 6, 8), (X - 14, Y - 18, 12), (X - 42, Y - 34, 12), (X - 32, Y - 44, 12)), 8.0)
    for k, (x, y, a) in enumerate(((-34.0, 17.0, 0.62), (-15.0, 31.0, 0.72), (2.0, 45.0, 0.72))):   # the tadpoles, along the back
        d, o = at(math.cos(a), math.sin(a)), at(-math.sin(a), math.cos(a))
        p = at(X + x, Y + y, 0.0) - o * 4.0
        for i, w in enumerate((4.0, 7.4, 8.6, 7.4, 4.6)):
            f.plate(p + d * (5.4 - 2.7 * i) + o * 3.0, NEAR, o, (2.5, 8.0, w), "tadpole")
        for i in range(4):
            f.plate(p - d * (10.0 + 3.8 * i) + o * (3.0 + 1.4 * (-1) ** i + 1.7 * i), NEAR, W.unit(-d + 0.4 * o), (3.6 - 0.5 * i, 3.0, 4.0), "tadpole tail")
    A, B = at(-96.0, -44.0), at(20.0, 0.0)
    d = W.unit(B - A)
    o = W.unit(np.cross(NEAR, d))
    for i in range(16):                                                   # the leaf it climbs
        q = (i + 0.5) / 16
        for j in range(5):
            f.plate(A + (B - A) * q + d * 0.0 - o * (4.0 + 0.0 * j) + NEAR * (9.0 * (j - 2)) * math.sin(math.pi * (0.12 + 0.76 * q)) - UP * 12.0, o, d, (8.4, 2.6, 7.2), "leaf")
    c = at(56.0, -52.0)                                                   # the bromeliad
    for i in range(9):
        a = TAU * i / 9 + 0.2
        h = at(math.cos(a), 0.0, math.sin(a))
        for s in range(9):
            q = (s + 0.5) / 9
            p = c + h * (10.0 + 34.0 * q ** 1.6) + UP * (62.0 * math.sin(1.9 * q) * 0.95)
            q2 = q + 0.02
            p2 = c + h * (10.0 + 34.0 * q2 ** 1.6) + UP * (62.0 * math.sin(1.9 * q2) * 0.95)
            t = W.unit(p2 - p)
            sd = W.unit(np.cross(h, UP))
            f.plate(p, W.unit(np.cross(t, sd)), t, (14.0 * (1.0 - 0.8 * q ** 2), 2.4, 7.4), "bromeliad")
    for r, n in ((4.0, 4), (11.0, 10)):
        for i in range(n):
            a = TAU * i / n
            f.plate(c + UP * 34.0 + at(math.cos(a), 0.0, math.sin(a)) * r, UP, at(-math.sin(a), 0.0, math.cos(a)), (5.6, 2.0, 6.0), "pool")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LiftHome": (lift_home, "A poison frog carrying three tadpoles on its back to the pool in a bromeliad.", "One pool each, or they eat each other. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
