#!/usr/bin/env python3
"""A thorny devil standing in a puddle while the water climbs its skin to its mouth."""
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


def drinks_with_its_feet():
    """A thorny devil drinking through its skin: the lizard side on, stout and low with a small head held up, a knob on its neck, cone-shaped thorns standing up in rows all over its back and tail; its feet stand in a shallow pool, rings on the water round all four, and thin threads of water climb up each leg and along the side to the corner of its mouth."""
    f = Figure()
    shape(f, ((-48, -20), (-42, -6), (-26, 4), (-6, 8), (14, 6), (28, -2), (38, -4), (50, 4), (62, 6), (74, 0), (80, -7), (76, -12), (60, -14), (44, -16), (28, -26), (6, -31), (-24, -31), (-42, -28)), 0.0, -20.0, 1.0, "devil", 11.0, 3.9, holes=((64.0, -21.0, 2.8),))
    chain(f, ((-48.0, -44.0), (-64.0, -45.0), (-80.0, -36.0), (-92.0, -20.0)), 13.0, 6.0, "tail", 9.0, step=4.8)
    def thorn(x, y, a, h, z=0.0):
        d = at(math.cos(a), math.sin(a))
        for m in range(3):
            f.plate(at(x, y, z) + d * (h * (m + 0.5) / 3.0), NEAR, d, (h * (0.6 - 0.2 * m), h * (0.5 - 0.15 * m), h / 3.0), "thorn")
    ridge = ((-47.0, -36.0, 2.7, 9.0), (-43.0, -26.0, 2.4, 13.0), (-35.0, -19.0, 2.15, 11.0), (-26.0, -15.0, 1.95, 16.0), (-17.0, -13.0, 1.8, 11.0), (17.0, -13.0, 1.4, 14.0), (26.0, -19.0, 1.2, 10.0), (52.0, -14.0, 1.9, 10.0), (62.0, -13.0, 1.5, 13.0), (72.0, -18.0, 1.0, 9.0),
             (-56.0, -39.0, 1.8, 11.0), (-66.0, -39.0, 1.9, 10.0), (-76.0, -33.0, 2.2, 9.0), (-85.0, -23.0, 2.5, 8.0), (-60.0, -50.0, 4.6, 8.0), (-71.0, -46.0, 5.1, 8.0), (-82.0, -40.0, 5.4, 7.0), (-91.0, -29.0, 5.7, 7.0), (-34.0, -52.0, 4.6, 7.0), (0.0, -53.0, 4.7, 7.0), (14.0, -52.0, 4.8, 7.0))
    for x, y, a, h in ridge:
        thorn(x, y, a, h)
    for x, y in ((-36.0, -34.0), (-24.0, -26.0), (-10.0, -26.0), (4.0, -24.0), (18.0, -28.0), (-28.0, -42.0), (-14.0, -40.0), (0.0, -40.0), (14.0, -40.0)):
        for m in range(2):                                                # thorns that point at the viewer
            f.plate(at(x, y, 9.0 + 4.0 * m), RIGHT, NEAR, (6.0 - 2.8 * m, 6.0 - 2.8 * m, 4.0), "thorn")
    for q in range(3):                                                    # the false head on the neck
        f.plate(at(38.0 - 1.0 * q, -20.0 + 4.0 * q), NEAR, UP, (12.0 - 2.0 * q, 10.0, 4.0), "neck knob")
    for z in (9.0, -9.0):                                                 # legs bent out sideways, elbows high
        s = 0.0 if z > 0 else 9.0
        chain(f, ((26.0 + s, -42.0, z), (42.0 + s, -44.0, 2 * z), (42.0 + s, -62.0, 2.4 * z), (52.0 + s, -65.0, 2.4 * z)), 8.0, 5.0, "leg", 6.0, step=4.4)
        chain(f, ((-32.0 + s, -44.0, z), (-48.0 + s, -46.0, 2 * z), (-44.0 + s, -62.0, 2.4 * z), (-34.0 + s, -65.0, 2.4 * z)), 8.0, 5.0, "leg", 6.0, step=4.4)
    # the threads of water
    for pts in (((48.0, -58.0, 26.0), (46.0, -48.0, 24.0), (34.0, -40.0, 16.0), (44.0, -31.0, 12.0), (60.0, -28.0, 10.0), (74.0, -29.0, 9.0)), ((-38.0, -58.0, 26.0), (-44.0, -50.0, 24.0), (-30.0, -48.0, 15.0), (-8.0, -47.0, 13.0), (16.0, -46.0, 13.0), (32.0, -38.0, 13.0))):
        chain(f, pts, 2.6, 2.6, "water thread", 2.6, step=4.4)
    for r in (0.55, 0.78, 1.0):                                           # one shallow pool under all four feet
        n = int(44 * r)
        for m in range(n):
            a = TAU * (m + 0.5) / n
            p = at(2.0 + 84.0 * r * math.cos(a), -69.0, 46.0 * r * math.sin(a))
            d = W.unit(RIGHT * -84.0 * math.sin(a) + NEAR * 46.0 * math.cos(a))
            f.plate(p, UP, d, (3.4, 3.0, 0.82 * r * TAU / n * math.hypot(84.0 * math.sin(a), 46.0 * math.cos(a))), "pool")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "DrinksWithItsFeet": (drinks_with_its_feet, "A thorny devil standing in a puddle while the water climbs its skin to its mouth.", "It steps in a puddle and waits. The drink walks up by itself. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
