#!/usr/bin/env python3
"""Four fruits cut open: a cherry with one stone, a pea pod, a tomato full of small seeds and an apple with its core."""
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




def seeds_inside(seed=0):
    """Four fruits cut open to show how each keeps its seeds, two above two: a cherry with one hard stone; a pea pod with
    its peas in a row; a tomato, cut across, with small seeds in wet rooms; and an apple, cut down the middle, its pips
    in a core."""
    f = Figure()
    # cherry
    ox, oy = -58.0, 40.0
    pts = []
    for i in range(20):
        a = math.pi / 2 + TAU * i / 20
        dip = 6.0 * math.exp(-((math.sin((a - math.pi / 2) / 2)) / 0.16) ** 2)
        pts.append((35 * math.cos(a), 33 * math.sin(a) - dip))
    rim(f, [(ox + x, oy + y) for x, y in pts], "cherry", 5.0, 7.0, step=5.4)
    rim(f, [(ox + 0.8 * x, oy + 0.8 * y) for x, y in pts], "its flesh", 5.0, 5.0, step=5.4)
    shape(f, ((-12, -2), (-10, 9), (0, 14), (10, 9), (12, -2), (6, -14), (-6, -14)), ox, oy - 3, 1.0, "one hard stone", 10.0, 3.2)
    chain(f, ((ox, oy + 27, 0), (ox + 5, oy + 46, 0), (ox + 18, oy + 62, 0)), 3.0, 3.6, "stalk", 3.2, step=5.2)
    # pea pod
    ox, oy = 58.0, 46.0
    top = [(-58, 12), (-42, 24), (-16, 27), (14, 24), (40, 20), (56, 22)]
    bot = [(56, 22), (48, 0), (22, -17), (-12, -19), (-42, -8), (-58, 12)]
    rim(f, [(ox + x, oy + y) for x, y in top], "pod", 4.6, 7.0, step=5.6, closed=False)
    rim(f, [(ox + x, oy + y) for x, y in bot], "pod", 4.6, 7.0, step=5.6, closed=False)
    for x, y, r in ((-39, 9, 6.6), (-20, 5, 8.6), (2, 3, 9.6), (24, 5, 8.4), (42, 11, 6.0)):
        m = 8
        shape(f, [(r * math.cos(TAU * i / m + 0.39), r * math.sin(TAU * i / m + 0.39)) for i in range(m)], ox + x, oy + y, 1.0, "pea", 8.0, 2.8)
    bar(f, at(ox + 54, oy + 22), at(ox + 60, oy + 34), 3.4, 3.4, "stalk", 4.6)
    # tomato
    ox, oy = -58.0, -62.0
    n = 24
    rim(f, [(ox + 39 * math.cos(TAU * i / n), oy + 37 * math.sin(TAU * i / n)) for i in range(n)], "tomato", 8.0, 8.0, step=6.0)
    for k in range(5):
        a = math.pi / 2 + TAU * k / 5
        u = at(math.cos(a), math.sin(a))
        bar(f, at(ox, oy) + u * 8, at(ox, oy) + u * 33, 5.0, 7.0, "wall between the rooms", 5.4)
        b = a + math.pi / 5
        v, w = at(math.cos(b), math.sin(b)), at(-math.sin(b), math.cos(b))
        for r, q in ((17, 0), (24, -5), (24, 5), (29, 0)):
            f.plate(at(ox, oy) + v * r + w * q, NEAR, v, (3.0, 4.0, 4.6), "small seed")
    for k in range(5):
        a = math.pi / 2 + TAU * (k + 0.5) / 5
        f.plate(at(ox + 6.4 * math.cos(a), oy + 6.4 * math.sin(a)), NEAR, UP, (6.0, 7.0, 6.0), "wall between the rooms")
    f.plate(at(ox, oy), NEAR, UP, (8.0, 8.0, 8.0), "wall between the rooms")
    # apple
    ox, oy = 56.0, -64.0
    pts = [(0, 25), (10, 33), (26, 33), (38, 20), (38, 0), (28, -24), (12, -35), (0, -30), (-12, -35), (-28, -24), (-38, 0), (-38, 20), (-26, 33), (-10, 33)]
    rim(f, [(ox + x, oy + y) for x, y in pts], "apple", 6.4, 8.0, step=5.6)
    chain(f, ((ox, oy + 26, 0), (ox + 2, oy + 38, 0), (ox + 8, oy + 46, 0)), 3.0, 3.6, "stalk", 3.4, step=4.8)
    shape(f, ((2, 0), (8, 9), (22, 12), (30, 8), (18, 0)), ox + 8, oy + 38, 1.0, "leaf", 2.0, 2.9)
    rim(f, [(ox + 15 * math.cos(TAU * i / 14), oy - 2 + 19 * math.sin(TAU * i / 14)) for i in range(14)], "core", 2.4, 4.0, step=5.0)
    for s in (-1.0, 1.0):
        shape(f, ((0, -8), (-4, -2), (-3, 4), (0, 8), (3, 4), (4, -2)), ox + s * 6.4, oy - 2, 1.0, "pip", 6.0, 2.4)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SeedsInside": (seeds_inside, "Four fruits cut open: a cherry with one stone, a pea pod, a tomato full of small seeds and an apple with its core.", "Three of them get called fruit at dinner. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
