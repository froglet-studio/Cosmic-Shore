#!/usr/bin/env python3
"""An elephant drawn as an outline, with her unborn calf curled up inside her."""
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




def nearly_two_years(seed=0):
    """An elephant waiting for her calf: the mother side on, facing right, drawn only as an edge with her ear, eye and tusk,
    and inside her, solid and bright, the calf curled up with its trunk tucked in."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.94 * p + UP * 26.0, n, a, tuple(0.94 * v for v in s), part)
    edge = ((-84, 34), (-66, 52), (-36, 57), (-4, 52), (16, 56), (32, 66), (52, 66), (68, 54), (76, 36), (80, 12), (82, -18), (88, -44), (84, -54), (75, -46), (70, -22), (66, 2), (56, 8), (44, 4),
            (38, -10), (36, -40), (36, -86), (12, -86), (10, -44), (-4, -40), (-30, -42), (-44, -40), (-46, -86), (-70, -86), (-72, -44), (-86, -10))
    rim(f, edge, "mother", 5.4, 8.0)
    rim(f, ((30, 58), (46, 50), (50, 30), (42, 8), (28, 2), (16, 14), (14, 40)), "ear", 4.0, 4.0, 10.0, closed=True)
    f.plate(at(62, 44, 4), NEAR, UP, (5.4, 5.0, 5.4), "eye")
    chain(f, ((64, 8, 8), (78, -6, 14), (94, -4, 18)), 6.0, 2.6, "tusk", 5.0, step=5.0)
    chain(f, ((-86, 28, 0), (-94, 4, 0), (-92, -24, 0)), 3.6, 2.4, "tail", 3.6, step=5.2)
    # the calf, its back along hers, head to the right and trunk curled under
    calf = ((-70, 4), (-66, 22), (-50, 34), (-30, 34), (-16, 28), (-8, 38), (6, 40), (16, 32), (18, 18), (12, 8), (0, 4), (-10, 2), (-16, -4), (-18, -18), (-28, -18), (-30, -6), (-44, -6), (-50, -20), (-60, -18), (-62, -6))
    shape(f, calf, 0.0, 0.0, 1.0, "calf", 5.0, 3.6, holes=((8, 26, 4.2),))
    f.plate(at(8, 26, 2), NEAR, UP, (2.6, 2.6, 2.6), "calf's eye")
    rim(f, ((-10, 32), (0, 28), (0, 14), (-8, 8), (-16, 16), (-16, 28)), "calf's ear", 3.6, 3.4, 13.0)
    chain(f, ((17, 14, 2), (18, 2, 2), (12, -8, 2), (2, -10, 2), (-3, -4, 2)), 7.0, 4.0, "calf's trunk", 6.0, step=4.4)
    del f.plate
    lit(f, clear=10.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NearlyTwoYears": (nearly_two_years, "An elephant drawn as an outline, with her unborn calf curled up inside her.", "Twenty-two months. She has not mentioned it much. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
