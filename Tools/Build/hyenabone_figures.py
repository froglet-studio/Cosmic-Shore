#!/usr/bin/env python3
"""A spotted hyena with a leg bone crosswise in its jaws."""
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


def eats_the_bones_too(seed=0):
    """A spotted hyena cracking a leg bone: side on, high shoulders and a back that slopes down to low hips, thick
    neck with a short mane, big round ears, heavy blunt muzzle, a long bone crosswise in its jaws, dark spots cut
    into its coat, a short tufted tail; more bones on the ground."""
    f = Figure()
    body = ((-60, 6), (-52, 18), (-34, 24), (-10, 31), (10, 40), (24, 48), (34, 54), (36, 66), (43, 69), (49, 62), (50, 55), (60, 50), (74, 42), (80, 36), (79, 29), (70, 26), (58, 24), (47, 22), (38, 12), (34, 0), (35, -22), (38, -46), (43, -52), (28, -52), (26, -30), (20, -8), (6, -6), (-14, -6), (-32, -6), (-38, -20), (-46, -28), (-40, -46), (-36, -52), (-51, -52), (-55, -30), (-54, -16), (-60, -6))
    spots = ((-46, 6, 4.4), (-32, 13, 4.6), (-32, 1, 4.4), (-18, 18, 4.4), (-17, 5, 4.8), (-3, 24, 4.4), (-2, 10, 4.6), (12, 26, 4.6), (13, 11, 4.4), (26, 34, 4.2), (27, 16, 4.4))
    f0 = f.plate
    shape(f, body, -8.0, 0.0, 1.0, "hyena", 6.0, 3.7, holes=spots + ((55, 43, 4.4),))
    f.plate(at(47.0, 43.0, 4.0), NEAR, UP, (3.0, 3.0, 3.0), "eye")
    for pts in (((12, 4, -12), (4, -20, -13), (2, -48, -13)), ((-40, 0, -12), (-34, -20, -13), (-28, -34, -13), (-28, -48, -13))):
        chain(f, pts, 11.0, 7.0, "far leg", 7.0, step=5.0)
    chain(f, ((-68, 6, 0), (-76, -4, 0), (-78, -18, 0)), 5.0, 8.0, "tail", 5.0, step=4.6)
    for i in range(6):
        x, y = -4.0 + 6.4 * i, 37.0 + 4.6 * i
        f.plate(at(x, y + 3.0), NEAR, W.unit(at(-0.35, 1.0)), (4.6, 4.0, 11.0), "mane")
    def bone(x, y, a, l, z=0.0):
        d, o = at(math.cos(a), math.sin(a)), at(-math.sin(a), math.cos(a))
        for i in range(round(l / 6)):
            f.plate(at(x, y, z) + d * (6.0 * (i + 0.5) - l / 2), NEAR, d, (6.4, 6.0, 5.6), "bone")
        for e in (-1.0, 1.0):
            for h in (-1.0, 1.0):
                f.plate(at(x, y, z) + d * e * (l / 2 + 3.0) + o * h * 4.6, NEAR, d, (8.0, 7.0, 8.0), "bone")
    bone(63.0, 31.0, 1.25, 44.0, 10.0)
    bone(66.0, -46.0, 0.1, 30.0, 6.0)
    for m in range(26):
        f.plate(at(-94.0 + 7.6 * m, -56.0 + 1.4 * math.sin(1.7 * m)), UP, RIGHT, (60.0, 5.0, 7.0), "ground")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "EatsTheBonesToo": (eats_the_bones_too, "A spotted hyena with a leg bone crosswise in its jaws.", "Nothing is left over, and that is the job. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
