#!/usr/bin/env python3
"""A trout with two lampreys fastened to its side."""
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


def will_not_let_go(seed=0):
    """Two lampreys on a trout: the trout big and side on, deep body, square tail, a small fatty fin before the tail,
    round spots cut in its side; two eel-like lampreys hang from its flank by their round sucker mouths, bodies
    trailing back in waves, each with a row of seven round gill holes behind the eye."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.84 * p + RIGHT * 7.0 + UP * 4.0, n, a, tuple(0.84 * v for v in s), part)
    trout = ((86, 0), (80, 9), (66, 18), (46, 25), (24, 28), (16, 42), (-2, 42), (-6, 27), (-30, 21), (-42, 27), (-48, 24), (-46, 16), (-62, 12), (-84, 24), (-88, 0), (-84, -22), (-62, -9), (-44, -13), (-50, -28), (-32, -28), (-22, -18), (0, -24), (-4, -36), (14, -36), (22, -25), (46, -21), (66, -14), (80, -8), (66, -2))
    spots = tuple((x, y, 3.8) for x, y in ((40, 17), (24, 20), (24, 6), (8, 18), (6, 4), (-8, 14), (-12, 0), (-26, 10), (-30, -4), (-46, 4), (-60, 2)))
    X, Y = 0.0, 52.0
    shape(f, trout, X, Y, 1.0, "trout", 11.0, 3.8, holes=spots + ((68, 7, 5.0),))
    f.plate(at(X + 68.0, Y + 7.0, 5.0), NEAR, UP, (4.0, 4.0, 4.0), "eye")
    for g in (-0.4, 0.0, 0.4):
        f.plate(at(X + 42.0 + 5.0 * g, Y - 8.0, 10.0), NEAR, W.unit(at(-1.0, -0.8 + g)), (4.0, 2.2, 15.0), "fin")
    def lamprey(x0, y0, amp, l, sx, sy):
        n = round(l / 5.0)
        P = [np.array((x0 - 4.0 - sx * l * max(0.0, q - 0.08), y0 - 20.0 * math.sin(0.5 * math.pi * min(1.0, 5.0 * q)) - sy * l * q + amp * math.sin(TAU * 1.5 * q) * min(1, 3 * q))) for q in np.linspace(0, 1, n + 1)]
        for i, (a, b) in enumerate(zip(P, P[1:])):
            q = i / n
            w = 11.0 if q < 0.6 else 11.0 * (1.0 - 1.5 * (q - 0.6))
            d = W.unit(at(*(b - a)))
            o = W.unit(np.cross(d, NEAR))
            c = at(*(0.5 * (a + b)), 9.0)
            for h in (-1.0, 1.0):
                gap = 1.8 if 2 <= i <= 8 else 0.0                         # the gill holes run between the two rows
                f.plate(c + o * h * (0.25 * w + gap), NEAR, d, (0.46 * w, 8.0, float(np.linalg.norm(b - a)) * (0.92 if not gap or i % 2 else 0.92)), "lamprey")
            if 2 <= i <= 8 and i % 2:
                f.plate(c, NEAR, d, (3.2, 6.0, 4.0), "lamprey")
        for i in range(12):                                               # the sucker
            a = TAU * i / 12
            f.plate(at(P[0][0] + 9.0 * math.cos(a), P[0][1] + 3.0, 9.0 + 7.0 * math.sin(a)), UP, W.unit(at(-math.sin(a), 0.0, math.cos(a))), (4.0, 6.0, 4.4), "sucker")
    lamprey(62.0, 30.0, 9.0, 124.0, 0.96, 0.42)
    lamprey(-2.0, 24.0, 8.0, 96.0, 0.98, -0.02)
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WillNotLetGo": (will_not_let_go, "A trout with two lampreys fastened to its side.", "No jaws, and it never needed them. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
