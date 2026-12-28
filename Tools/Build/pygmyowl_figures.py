#!/usr/bin/env python3
"""A pygmy owl from in front and from behind, with a false face on the back of its head."""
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


def eyes_behind():
    """The two faces of a pygmy owl, side by side on one bough: at the left the owl from in front, round-headed and fierce, two big round eyes with a dark middle, a hooked beak and streaks down its breast; at the right the same owl from behind, its back plain and its long barred tail hanging, and on the back of its head two dark almond marks with a bright rim that look like another pair of eyes."""
    f = Figure()
    body = ((-15, 0), (-19, 14), (-20, 32), (-17, 46), (-21, 58), (-20, 72), (-12, 82), (0, 85), (12, 82), (20, 72), (21, 58), (17, 46), (20, 32), (19, 14), (15, 0))
    # from in front
    X = -44.0
    eyes = tuple((g * 9.4, 63.0, 8.2) for g in (-1.0, 1.0))
    streaks = tuple((x, y - d, 2.7) for x, y in ((-6, 38), (6, 38), (0, 24), (-9, 14), (9, 14)) for d in (0, 5))
    shape(f, body, X, -46.0, 1.05, "owl", 18.0, 3.8, holes=eyes + streaks)
    for g in (-1.0, 1.0):                                                # a bright iris in a dark well, dark in the middle
        for m in range(8):
            a = TAU * (m + 0.5) / 8
            o = at(math.cos(a), math.sin(a))
            f.plate(at(X + g * 9.87, 20.2) + o * 4.9 + NEAR * 9.0, NEAR, W.unit(at(-math.sin(a), math.cos(a))), (3.0, 4.0, 3.5), "eye")
        f.plate(at(X + g * 10.0, 32.5, 12.0), NEAR, W.unit(at(1.0, 0.45 * g)), (3.6, 5.0, 17.0), "brow")
    for m, w in enumerate((8.0, 6.0, 3.4)):
        f.plate(at(X, 15.0 - 4.0 * m, 13.0), NEAR, UP, (w, 7.0, 3.6), "beak")
    # from behind
    X = 44.0
    marks = tuple((g * (8.2 + 1.2 * q), 61.0 + 2.6 * q, 4.0) for g in (-1.0, 1.0) for q in range(2))
    shape(f, body, X, -46.0, 1.05, "owl", 18.0, 3.4, holes=marks)
    for g in (-1.0, 1.0):                                                # wings folded down the back, tips crossed
        for m in range(5):
            f.plate(at(X + g * (13.0 - 1.5 * m), -2.0 - 8.4 * m, 17.0), NEAR, W.unit(at(-0.18 * g, -1.0)), (6.0, 4.0, 7.8), "wing")
    for m in range(6):                                                   # the barred tail, below the bough
        f.plate(at(X, -62.0 - 7.4 * m, 4.0), NEAR, UP, (16.0, 5.0, 4.8), "tail")
    # the bough
    chain(f, ((-90.0, -56.0), (-30.0, -52.0), (30.0, -53.0), (90.0, -49.0)), 10.0, 7.0, "bough", 11.0, step=9.0)
    for x in (-44.0,):
        for g in (-1.0, 1.0):
            for d in (-3.4, 0.0, 3.4):
                f.plate(at(x + g * 8.0 + d, -50.0, 8.0), NEAR, UP, (2.6, 4.0, 9.0), "toe")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "EyesBehind": (eyes_behind, "A pygmy owl from in front and from behind, with a false face on the back of its head.", "Come up behind me, by all means. I'll be watching. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
