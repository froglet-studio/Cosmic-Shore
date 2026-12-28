#!/usr/bin/env python3
"""Four rivers from above: straight, winding with a cut-off loop, braided, and fanning out into the sea."""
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




def four_ways_downhill(seed=0):
    """Four rivers seen from above, side by side, all running down the page: one straight and steep; one that swings from
    side to side, with a cut-off loop beside it; one that splits and joins again round its own gravel; and one that
    fans out into the sea."""
    f = Figure()
    hi, lo = 100.0, -96.0
    # straight
    ox = -98.0
    chain(f, ((ox + 6, hi, 0), (ox - 2, 20, 0), (ox + 2, -40, 0), (ox - 4, lo, 0)), 8.0, 11.0, "straight river", 5.0, step=6.0)
    for y, s in ((60, 1), (-10, -1)):
        chain(f, ((ox + s * 7, y, 0), (ox + s * 15, y + 12, 0), (ox + s * 20, y + 26, 0)), 3.4, 2.2, "side stream", 3.4, step=5.0)
    # winding
    ox = -36.0
    n = 80
    P = []
    for i in range(n + 1):
        t = i / n
        w = 2.9 * TAU * t
        P.append((ox + 24 * math.sin(w) , hi - (hi - lo) * t + 11 * math.sin(2 * w), 0))
    chain(f, P, 8.0, 9.0, "winding river", 5.0, step=5.2)
    chain(f, [(ox + 33 + 7 * math.cos(a), 26 + 12 * math.sin(a), 0) for a in [-2.2 + 4.4 * i / 8 for i in range(9)]], 5.0, 5.0, "lake cut off from the river", 4.0, step=4.8)
    # braided
    ox = 36.0
    knots = ((100, (0,)), (78, (-9, 9)), (56, (-16, 1, 15)), (34, (-13, 4, 21)), (12, (-20, -4, 10)), (-10, (-11, 7, 22)), (-32, (-19, -3, 14)), (-54, (-12, 11)), (-76, (-7, 14)), (-96, (3,)))
    links = (((0, 0), (0, 1)), ((0, 0), (0, 1), (1, 2)), ((0, 0), (1, 0), (1, 1), (2, 2)), ((0, 0), (1, 1), (1, 2), (2, 2)), ((0, 0), (1, 0), (1, 1), (2, 2)),
             ((0, 0), (1, 1), (2, 2)), ((0, 0), (1, 0), (2, 1)), ((0, 0), (1, 1)), ((0, 0), (1, 0)))
    for (ya, xa), (yb, xb), ls in zip(knots, knots[1:], links):
        for p, q in ls:
            chain(f, ((ox + xa[p], ya, 0), (ox + 0.8 * xa[p] + 0.2 * xb[q], 0.6 * ya + 0.4 * yb, 0), (ox + xb[q], yb, 0)), 5.4, 4.6, "strand of the river", 3.4, step=5.0)
    # fan
    ox = 98.0
    chain(f, ((ox, hi, 0), (ox - 3, 40, 0), (ox, -22, 0)), 10.0, 11.0, "river", 5.0, step=6.0)
    for k in range(6):
        d = -math.pi / 2 + (k - 2.5) * 0.3
        L = 56.0
        chain(f, [(ox + 0.8 * (k - 2.5) + L * t * math.cos(d) * (0.72 + 0.28 * t), -27 + L * t * math.sin(d), 0) for t in (0.0, 0.3, 0.65, 1.0)], 4.0, 3.4, "arm of the fan", 4.0, step=5.2)
    for r in (0, 1):
        for i in range(7):
            x = ox - 33 + 11 * i
            f.plate(at(x, lo + 6 - 9 * r - 0.012 * (x - ox) ** 2 * -1), NEAR, at(1, 0.3 * (-1) ** i), (2.8, 3.0, 9.4), "sea")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourWaysDownhill": (four_ways_downhill, "Four rivers from above: straight, winding with a cut-off loop, braided, and fanning out into the sea.", "None of them asked for directions. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
