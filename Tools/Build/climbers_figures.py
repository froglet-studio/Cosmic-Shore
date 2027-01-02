#!/usr/bin/env python3
"""Four ways to go on a trunk: a bear cub hugs it, a woodpecker leans on its tail, a snake winds round and a squirrel comes down head first."""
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




def all_the_way_up(seed=0):
    """Four ways up a trunk, one beside another, each on a tree of its own: a bear cub hugging it; a woodpecker propped on
    its tail; a snake wound round and round; and a squirrel coming down head first."""
    f = Figure()
    X = (-90.0, -31.0, 29.0, 88.0)
    for k, x in enumerate(X):
        w = 13.0
        for s in (-1.0, 1.0):
            chain(f, ((x + s * w * 0.5, -88, 0), (x + s * w * 0.42, 0, 0), (x + s * w * 0.4, 90, 0)), 5.6, 5.0, "trunk", 9.0, step=7.4)
        chain(f, ((x, -86, -3), (x, 0, -3), (x, 88, -3)), 4.6, 4.0, "trunk", 9.0, step=9.0)
        for dx, dy, r in ((-13, 98, 9.0), (0, 105, 11.0), (13, 98, 9.0)):
            orb(f, x + dx, dy, 0.0, r, "leaves", 6.4)
    for k in range(22):
        f.plate(at(-115 + 11.0 * k, -93), NEAR, RIGHT, (5.0, 14.0, 9.6), "ground")
    # bear cub from behind
    x, y = X[0], 6.0
    shape(f, ((-13, -20), (-17, -4), (-13, 14), (13, 14), (17, -4), (13, -20)), x, y, 1.0, "bear cub", 26.0, 3.4)
    shape(f, ((-11, -7), (-12, 5), (-6, 12), (6, 12), (12, 5), (11, -7)), x, y + 22, 1.0, "head", 26.0, 2.8)
    for s in (-1.0, 1.0):
        orb(f, x + s * 10, y + 35, 10.0, 3.6, "round ear")
        chain(f, ((x + s * 13, y + 11, 12), (x + s * 21, y + 18, 9), (x + s * 14, y + 27, 6)), 7.0, 5.6, "arm round the trunk", 6.4, step=4.8)
        chain(f, ((x + s * 13, y - 14, 12), (x + s * 23, y - 18, 9), (x + s * 14, y - 29, 6)), 7.4, 6.0, "leg round the trunk", 6.4, step=4.8)
    orb(f, x, y - 20, 15.0, 3.2, "stub of a tail")
    # woodpecker
    x, y = X[1] - 13, 12.0
    shape(f, ((3, -24), (-7, -14), (-11, 4), (-6, 18), (3, 20), (6, 4), (6, -14)), x - 3, y, 1.0, "woodpecker", 9.0, 2.9)
    shape(f, ((-6, -4), (-7, 5), (0, 9), (8, 5), (8, -2), (2, -6)), x - 4, y + 24, 1.0, "head", 9.0, 2.6, holes=((2, 2, 2.1),))
    for d in (2.4, 2.8):
        bar(f, at(x - 8, y + 31), at(x - 8 + 12 * math.cos(d), y + 31 + 12 * math.sin(d)), 3.6, 2.8, "crest", 4.6)
    bar(f, at(x + 5, y + 27), at(x + 17, y + 29), 3.0, 3.4, "chisel of a bill", 4.6)
    chain(f, ((x - 1, y - 22, 0), (x + 6, y - 38, 0)), 6.4, 3.4, "tail for a prop", 3.4, step=4.8)
    for dy in (-9, -3):
        bar(f, at(x + 3, y + dy, 4), at(x + 10, y + dy + 3, 5), 2.4, 2.6, "claw", 4.6)
    # snake wound round
    x = X[2]
    pts = []
    for i in range(61):
        a = -0.6 + 0.41 * i
        pts.append((x + 15.0 * math.sin(a), -62 + 1.95 * i, 13.0 * math.cos(a)))
    chain(f, pts, 5.0, 8.4, "snake", 7.0, step=5.0)
    hx, hy, _ = pts[-1]
    shape(f, ((-6, -5), (-5, 5), (4, 7), (14, 2), (13, -3), (4, -6)), hx + 5, hy + 7, 1.0, "head", 10.0, 2.6, holes=((4, 2, 2.0),))
    for d in (0.3, -0.25):
        bar(f, at(hx + 19, hy + 6), at(hx + 19 + 9 * math.cos(d), hy + 6 + 9 * math.sin(d)), 1.6, 1.8, "tongue", 4.4)
    # squirrel head down
    x, y = X[3], 6.0
    shape(f, ((-9, 20), (-14, 6), (-11, -12), (11, -12), (14, 6), (9, 20)), x, y, 1.0, "squirrel", 26.0, 3.0)
    shape(f, ((-9, 6), (9, 6), (9, -4), (3, -13), (-3, -13), (-9, -4)), x, y - 20, 1.0, "head down", 26.0, 2.6)
    for s in (-1.0, 1.0):
        bar(f, at(x + s * 8, y - 13, 13), at(x + s * 14, y - 6, 13), 4.0, 3.0, "ear", 4.4)
        chain(f, ((x + s * 10, y - 9, 12), (x + s * 19, y - 19, 10), (x + s * 15, y - 30, 7)), 4.4, 3.4, "front leg", 4.0, step=4.6)
        chain(f, ((x + s * 11, y + 14, 12), (x + s * 21, y + 16, 10), (x + s * 17, y + 29, 7)), 5.0, 3.6, "back leg", 4.4, step=4.6)
    shape(f, ((-4, 0), (-7, 12), (-5, 26), (3, 40), (14, 48), (24, 44), (24, 34), (15, 32), (10, 20), (6, 8), (4, 0)), x, y + 22, 1.0, "bushy tail", 24.0, 3.2)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AllTheWayUp": (all_the_way_up, "Four ways to go on a trunk: a bear cub hugs it, a woodpecker leans on its tail, a snake winds round and a squirrel comes down head first.", "The leaves are the same at the top. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
