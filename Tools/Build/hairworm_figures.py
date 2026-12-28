#!/usr/bin/env python3
"""A cricket and a hairworm."""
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


def leads_it_to_water():
    """A cricket and the hairworm that made it jump: at the left on a bank a long-legged cricket side on, feelers forward, great bent jumping legs, head down over the edge of a pool; out of its tail end comes a worm far longer than the cricket itself, thin as wire, running down over the bank and lying in loose loops in the water, one end free and lifted."""
    f = Figure()
    S = -44.0
    for m in range(8):                                                   # the bank, in steps
        h = 34.0 - 0.0 * m
        f.plate(at(-92.0 + 11.0 * m, S - 16.0 + 0.5 * h - 2.0), NEAR, RIGHT, (h + 20.0, 40.0, 10.4), "bank")
    for m in range(9):                                                   # the pool
        f.plate(at(-1.0 + 11.4 * m, S), NEAR, RIGHT, (3.2, 50.0, 10.8), "water")
        f.plate(at(-1.0 + 11.4 * m, S - 32.0), NEAR, RIGHT, (7.0, 50.0, 10.8), "bed")
    d = W.unit(at(1.0, -0.12))                                           # the cricket, nose to the water
    o = at(-84.0, 13.0)
    for m, w in enumerate((8.0, 13.0, 17.0, 20.0, 21.0, 21.0, 20.0, 19.0, 19.0, 18.0, 13.0)):
        f.plate(o + d * (6.4 * m), NEAR, d, (w, 0.9 * w, 6.1), "cricket")
    f.plate(o + d * 60.0 + UP * 3.0 + NEAR * 9.0, NEAR, UP, (6.0, 5.0, 6.0), "eye")
    P = lambda a, b, z: (float((o + d * a) @ RIGHT), float((o + d * a) @ UP) + b, z)
    for z in (13.0, -13.0):
        chain(f, (P(26.0, -6.0, 0.8 * z), P(4.0, 34.0, z)), 10.0, 5.0, "thigh", 7.0, step=6.0)
        chain(f, (P(4.0, 34.0, z), P(-10.0, 0.0, z), P(-14.0, -25.0, z), P(-4.0, -27.0, z)), 3.6, 3.0, "shin", 3.6, step=6.0)
        for a, b in ((40.0, 34.0), (52.0, 60.0)):
            chain(f, (P(a, -8.0, 0.7 * z), P(b, -4.0, z), P(b + 3.0, -19.0, z)), 3.6, 3.0, "leg", 3.6, step=6.0)
    for b in (30.0, 46.0):
        chain(f, (P(65.0, 6.0, 0.0), P(78.0, b * 0.8, 0.0), P(100.0, b + 6.0, 0.0), P(128.0, b, 0.0)), 2.6, 2.2, "feeler", 2.6, step=6.0)
    pts = [(-90.0, 12.0, 4.0), (-101.0, 6.0, 16.0), (-90.0, -4.0, 26.0), (-60.0, -8.0, 27.0), (-34.0, -10.0, 28.0), (-14.0, -14.0, 28.0), (-6.0, -28.0, 28.0)]
    for m in range(34):                                                  # the worm: loops in the pool
        a = 0.42 * m
        pts.append((6.0 + 2.1 * m + 13.0 * math.sin(a), -24.0 - 13.0 * math.cos(a) + 0.12 * m, 28.0 + 0.0 * m))
    chain(f, pts, 4.4, 3.6, "worm", 4.4, step=5.2)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LeadsItToWater": (leads_it_to_water, "A cricket at a pool with a hairworm leaving it.", "The cricket hates water. The passenger was very persuasive. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
