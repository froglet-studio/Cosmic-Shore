#!/usr/bin/env python3
"""Four long necks side by side: a giraffe's, a swan's, a flamingo's and an ostrich's."""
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




def a_long_way_down(seed=0):
    """Four long necks side by side, heads up and no bodies: a giraffe's, thick, straight and patched, with two horns; a
    swan's, one smooth bend like a letter S; a flamingo's, thin as a hose and looped, its bent bill hanging; and an
    ostrich's, a bare stalk with a small flat head, a wide bill and a great eye."""
    f = Figure()
    # giraffe
    x = -84.0
    rim(f, ((x - 14, -108), (x - 9, -50), (x - 6, 10), (x - 5, 62), (x - 4, 88), (x + 4, 96), (x + 14, 92), (x + 30, 76), (x + 32, 68), (x + 25, 65), (x + 12, 70), (x + 9, 50), (x + 14, 0), (x + 18, -50), (x + 26, -108)), "giraffe", 4.0, 8.0, closed=False)
    for a, b, r in ((0, 48, 3.6), (4, 34, 4.2), (0, 18, 4.6), (7, 4, 4.8), (0, -12, 5.6), (10, -26, 5.0), (1, -42, 6.4), (13, -56, 5.4), (0, -74, 7.0), (15, -86, 6.6), (3, -102, 6.0)):
        f.plate(at(x + a, b, 1), NEAR, W.unit(UP + RIGHT * 0.2 * math.sin(b)), (r * 1.7, 5.0, r * 1.7), "patch")
    for d in (0.0, 9.0):
        bar(f, at(x - 1 + d, 97), at(x - 3 + d, 108), 3.0, 4.0, "horn", 5.0)
        f.plate(at(x - 3.4 + d, 110.5), NEAR, UP, (5.4, 5.4, 4.4), "horn")
    bar(f, at(x - 5, 90), at(x - 17, 95), 5.0, 3.0, "ear", 5.0)
    f.plate(at(x + 8, 84, 3), NEAR, UP, (4.2, 4.0, 4.2), "eye")
    # swan
    x = -32.0
    chain(f, ((x + 10, -108, 0), (x + 15, -90, 0), (x + 15, -72, 0), (x + 9, -54, 0), (x - 1, -36, 0), (x - 9, -18, 0), (x - 13, 2, 0), (x - 12, 22, 0), (x - 5, 38, 0), (x + 3, 46, 0)), 12.5, 7.6, "swan", 8.0, step=4.6)
    shape(f, ((-9, -6), (-7, 5), (0, 10), (9, 9), (13, 3), (11, -5), (2, -8)), x + 7, 54, 1.15, "swan", 5.0, 3.6)
    chain(f, ((x + 21, 54, 0), (x + 34, 47, 0), (x + 43, 40, 0)), 10.0, 5.4, "swan's bill", 5.0, step=4.4)
    orb(f, x + 24, 61, 0.0, 3.4, "knob")
    # flamingo
    x = 35.0
    chain(f, ((x + 16, -108, 0), (x + 19, -76, 0), (x + 10, -48, 0), (x - 6, -26, 0), (x - 11, 2, 0), (x - 7, 34, 0), (x + 1, 62, 0), (x + 10, 74, 0)), 8.0, 5.6, "flamingo", 7.0, step=5.2)
    orb(f, x + 14, 75, 0.0, 7.4, "flamingo")
    chain(f, ((x + 17, 74, 0), (x + 25, 69, 0), (x + 29, 58, 0), (x + 26, 48, 0), (x + 22, 44, 0)), 8.4, 4.0, "flamingo's bill", 6.0, step=4.4)
    # ostrich
    x = 82.0
    chain(f, ((x, -108, 0), (x - 2, -60, 0), (x + 1, 0, 0), (x - 1, 72, 0)), 10.0, 6.4, "ostrich", 8.0, step=5.6)
    rim(f, ((x - 9, 76), (x - 8, 86), (x, 92), (x + 9, 90), (x + 14, 85), (x + 10, 76), (x, 73)), "ostrich", 3.6, 8.0)
    orb(f, x + 1, 83, 0.0, 4.4, "eye")
    for a, b in ((0.10, 3.4), (-0.22, 3.0)):
        bar(f, at(x + 13, 81), at(x + 13, 81) + at(math.cos(a), math.sin(a)) * 19.0, b, 7.0, "ostrich's bill", 5.0)
    for i in range(3):
        bar(f, at(x - 4 + 4 * i, 95), at(x - 7 + 6 * i, 102), 1.6, 2.0, "hair", 4.0)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SevenBonesOrTwentyFive": (a_long_way_down, "Four long necks side by side: a giraffe's, a swan's, a flamingo's and an ostrich's.", "The tallest one has the fewest bones in it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
