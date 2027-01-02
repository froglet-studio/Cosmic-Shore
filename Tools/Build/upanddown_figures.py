#!/usr/bin/env python3
"""A hailstone on its way."""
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


def round_and_round_inside():
    """How a hailstone grows, a storm cloud cut open: a great heap of cloud, flat below and billowing above, and inside it a path that goes up, over and down again in two loops, with a stone on it that is bigger each time it passes; under the cloud stones falling to the ground, and beside it one big hailstone cut in half to show ring in ring like an onion."""
    f = Figure()
    edge = [(-84.0, -8.0), (-90.0, 12.0), (-80.0, 30.0), (-84.0, 52.0), (-66.0, 66.0), (-58.0, 86.0), (-34.0, 90.0), (-18.0, 104.0), (6.0, 98.0), (18.0, 82.0), (38.0, 78.0), (44.0, 56.0), (58.0, 42.0), (52.0, 20.0), (56.0, 0.0), (44.0, -10.0)]
    for (x0, y0), (x1, y1) in zip(edge, edge[1:]):                        # billows
        mx, my = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        l = math.hypot(x1 - x0, y1 - y0)
        ox, oy = (y0 - y1) / l, (x1 - x0) / l
        for i in range(4):
            a = math.pi * (i + 0.5) / 4
            c, s = math.cos(a), math.sin(a)
            p = at(mx - (x1 - x0) / l * c * 0.5 * l + ox * s * 8.0, my - (y1 - y0) / l * c * 0.5 * l + oy * s * 8.0)
            n = W.unit(at(-(x1 - x0) / l * c + ox * s, -(y1 - y0) / l * c + oy * s))
            f.plate(p, n, np.cross(NEAR, n), (20.0, 5.0, l * 0.36), "cloud")
    for i in range(15):
        f.plate(at(-80.0 + 8.6 * i, -13.0, 0.0), UP, RIGHT, (20.0, 5.0, 8.2), "base")
    path = [(-66.0, 2.0), (-62.0, 28.0), (-50.0, 50.0), (-34.0, 58.0), (-22.0, 46.0), (-24.0, 24.0), (-14.0, 14.0)]
    path2 = [(-14.0, 14.0), (0.0, 30.0), (6.0, 56.0), (18.0, 64.0), (30.0, 50.0), (32.0, 22.0), (32.0, -4.0)]
    for P in (path, path2):
        for a, b in zip(P, P[1:]):
            q0, q1 = at(*a), at(*b)
            l = float(np.linalg.norm(q1 - q0)); d = (q1 - q0) / l
            k = max(1, int(l / 7.0))
            for i in range(k):
                f.plate(q0 + d * (l * (i + 0.5) / k), NEAR, d, (3.6, 4.0, 5.0), "path")
    for (x, y), (u, v) in (((-60.0, 32.0), (0.35, 1.0)), ((-23.0, 36.0), (-0.1, -1.0)), ((1.0, 36.0), (0.25, 1.0)), ((32.0, 6.0), (0.0, -1.0))):   # which way
        d = W.unit(at(u, v)); s = np.cross(NEAR, d)
        for q in (-1.0, 1.0):
            f.plate(at(x, y) + s * (3.8 * q), NEAR, W.unit(s * q - d * 0.9), (3.4, 4.0, 8.6), "path")
    for (x, y), r in (((-64.0, 14.0), 3.6), ((-22.0, 48.0), 5.6), ((6.0, 56.0), 7.4), ((32.0, 24.0), 9.6)):
        orb(f, x, y, 0.0, r, "stone", 3.0)
    for x, y in ((-60.0, -40.0), (-34.0, -58.0), (-8.0, -38.0), (-52.0, -76.0), (-16.0, -80.0)):
        orb(f, x, y, 0.0, 7.0, "stone", 3.0)
    for i in range(12):
        f.plate(at(-80.0 + 8.6 * i, -98.0, 0.0), UP, RIGHT, (18.0, 4.0, 8.2), "ground")
    cx, cy = 58.0, -62.0                                                 # one of them, cut in half
    for r, n, w in ((5.0, 6, 5.0), (14.0, 14, 4.4), (23.0, 22, 4.4), (32.0, 30, 5.0)):
        for i in range(n):
            a = 2.0 * math.pi * i / n
            o = at(math.cos(a), math.sin(a))
            f.plate(at(cx, cy) + o * r, NEAR, np.cross(NEAR, o), (w, 9.0, 2.0 * math.pi * r / n * 0.93), "ring")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "RoundAndRoundInside": (round_and_round_inside, "How a hailstone grows, going up and down inside a storm, and one cut in half to show its rings.", "It went round again for one more coat. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
