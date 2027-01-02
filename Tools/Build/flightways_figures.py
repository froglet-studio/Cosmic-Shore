#!/usr/bin/env python3
"""Four ways to fly: a hawk circling up, a hummingbird standing still, a small bird bounding and a falcon falling."""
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



def nobody_flies_the_same(seed=0):
    """Four ways to fly, two over two, each bird with the line of its path: a hawk with wide wings circling up a rising
    spiral; a hummingbird standing still in the air before a flower, its wings a blur; a small bird bounding along in
    waves; and a falcon with folded wings falling in a straight steep line."""
    f = Figure()
    # soaring
    ox, oy = -58.0, 0.0
    chain(f, [(ox + (15 + 13 * t) * math.cos(2.0 + 3.0 * TAU * t), 2 + 60 * t + (4 + 3 * t) * math.sin(2.0 + 3.0 * TAU * t), 24 * math.sin(2.0 + 3.0 * TAU * t)) for t in [i / 60.0 for i in range(61)]], 2.6, 3.2, "rising circles", 2.8, step=5.6)
    for s in (-1.0, 1.0):
        for i, (x1, w) in enumerate(((34, 5.4), (33, 5.4), (30, 4.6))):
            chain(f, ((ox + s * 5, 105 - 5.7 * i, 0), (ox + s * 18, 108 - 5.7 * i, 0), (ox + s * x1, 104.5 - 5.0 * i, 0)), w, w, "broad wing", 3.4, step=6.0)
        for i in range(5):
            a = 0.62 - 0.27 * i
            bar(f, at(ox + s * 35, 103.5 - 2.1 * i), at(ox + s * (35 + 17 * math.cos(a)), 103.5 - 2.1 * i + 17 * math.sin(a)), 2.8, 2.6, "finger feather", 5.6)
    shape(f, ((-5, 4), (-6, 14), (-3, 20), (3, 20), (6, 14), (5, 4), (4, -8), (9, -22), (-9, -22), (-4, -8)), ox, 100, 1.0, "body and fanned tail", 5.0, 2.9)
    # hovering, facing right
    ox, oy = 44.0, 62.0
    shape(f, ((13, 21), (8, 26), (0, 25), (-5, 18), (-8, 4), (-14, -12), (-22, -25), (-12, -23), (-3, -14), (7, 2), (11, 13)), ox, oy, 1.0, "small upright body", 5.0, 3.0, holes=((6, 19, 2.6),))
    chain(f, ((ox + 13, oy + 20, 0), (ox + 34, oy + 21, 0)), 2.8, 1.8, "needle beak", 2.6, step=5.0)
    for i in range(5):
        a = 2.75 - 0.36 * i
        bar(f, at(ox - 6 + 6 * math.cos(a), oy + 12 + 6 * math.sin(a), -3 * i), at(ox - 6 + 36 * math.cos(a), oy + 12 + 36 * math.sin(a), -3 * i), 4.6 - 0.5 * i, 2.4, "blur of a wing", 6.0)
    for i in range(5):
        a = math.pi + (i - 2) * 0.42
        chain(f, ((ox + 40, oy + 21, 0), (ox + 40 + 7, oy + 21 + 7 * math.sin(a), 0), (ox + 38 + 2.0 * abs(i - 2), oy + 21 + 27 * math.sin(a), 0)), 6.0, 7.6, "petal", 3.0, step=5.0)
    chain(f, ((ox + 47, oy + 21, 0), (ox + 58, oy + 16, 0), (ox + 62, oy - 6, 0), (ox + 60, oy - 34, 0)), 5.0, 3.6, "flower's stalk", 4.0, step=5.6)
    # bounding
    ox, oy = -58.0, -62.0
    chain(f, [(ox - 52 + 78 * t, oy + 13 * math.cos(2 * TAU * t + 0.4), 0) for t in [i / 30.0 for i in range(31)]], 2.8, 2.8, "wavy path", 2.8, step=5.6)
    shape(f, ((38, 3), (30, 9), (21, 10), (8, 7), (-6, 9), (-18, 6), (-5, 0), (8, -6), (22, -6), (31, -1)), ox + 28, oy + 12, 1.0, "small round body", 5.0, 3.0, holes=((27, 5, 2.4),))
    shape(f, ((4, 5), (16, 7), (10, 24), (-4, 36), (-3, 20)), ox + 28, oy + 13, 1.0, "wing up", 1.0, 3.0)
    # stooping
    ox, oy = 58.0, -92.0
    d = 2.18
    c, s = math.cos(d + math.pi / 2), math.sin(d + math.pi / 2)
    drop = ((0, 28), (6, 22), (9, 13), (14, 6), (13, -10), (7, -30), (3, -26), (3, -40), (-3, -40), (-3, -26), (-7, -30), (-13, -10), (-14, 6), (-9, 13), (-6, 22))
    shape(f, [(0.8 * x * c - 1.12 * y * s, 0.8 * x * s + 1.12 * y * c) for x, y in drop], ox + 12, oy + 14, 1.0, "falcon with folded wings", 6.0, 3.2)
    for k in (-9, 0, 9):
        a0 = at(ox - 14 + k * 0.82, oy + 52 + k * 0.57)
        bar(f, a0, a0 + at(-22 * 1.0, 31.0), 2.6, 2.6, "straight line down", 6.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NobodyFliesTheSame": (nobody_flies_the_same, "Four ways to fly: a hawk circling up, a hummingbird standing still, a small bird bounding and a falcon falling.", "The falcon does not call it falling. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
