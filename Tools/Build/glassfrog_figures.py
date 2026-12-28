#!/usr/bin/env python3
"""A glass frog seen from below on a leaf, its heart, liver and gut showing through its skin."""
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


def nothing_to_hide(seed=0):
    """A glass frog seen from below through the leaf it sits on, head up: the outline of a frog, wide head with two
    eyes, round toe pads, folded back legs, and its skin clear, so that inside it show its heart, which is the crystal, a liver, a
    coil of gut and the thin bones of its arms and legs; round it the edge and the ribs of one broad leaf, and beside
    it a clutch of eggs, each with a tadpole curled in it."""
    f = Figure()                                                          # the crystal is its heart
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(p - UP * 41.0, n, a, s, part)
    def ring(pts, part, w=4.4, z=0.0):
        n = len(pts)
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            l = math.hypot(b[0] - a[0], b[1] - a[1])
            k = max(1, round(l / 7.0))
            for j in range(k):
                q = (j + 0.5) / k
                f.plate(at(a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, z), NEAR, W.unit(at(b[0] - a[0], b[1] - a[1])), (w, 6.0, l / k * 0.93), part)
    dy = 14.0
    half = ((0, 66), (12, 64), (22, 56), (27, 45), (24, 36), (21, 28), (25, 12), (26, -4), (22, -18), (12, -27), (0, -29))
    ring([(x, y + dy) for x, y in half] + [(-x, y + dy) for x, y in half[-2:0:-1]], "skin", 4.6)
    for g in (-1.0, 1.0):
        for r, n in ((7.0, 10),):
            for i in range(n):
                a = TAU * i / n
                f.plate(at(19.0 * g + r * math.cos(a), 56.0 + dy + r * math.sin(a), 6.0), NEAR, W.unit(at(-math.sin(a), math.cos(a))), (3.4, 5.0, 4.0), "eye")
        f.plate(at(19.0 * g, 56.0 + dy, 6.0), NEAR, UP, (4.6, 4.6, 4.6), "eye")
        arm = ((22, 32), (42, 26), (50, 44), (46, 60))
        leg = ((18, -20), (52, -2), (30, -34), (58, -50))
        for pts, w in ((arm, 5.0), (leg, 6.0)):
            chain(f, tuple((x * g, y + dy, 0.0) for x, y in pts), w, 0.8 * w, "limb", 5.0, step=5.6)
            x, y = pts[-1]
            u = 1.0 if pts is arm else -0.7
            for h in (-0.8, -0.27, 0.27, 0.8):
                d = W.unit(at(g * (h + (0.2 if pts is leg else 0.0)) * 1.2, u))
                p = at(x * g, y + dy)
                bar(f, p + 3.0 * d, p + 13.0 * d, 2.6, 2.4, "toe", 5.0)
                f.plate(p + 16.0 * d, NEAR, d, (6.4, 4.0, 5.4), "toe pad")
    for x, y, r in ((-9.0, 23.0, 7.0), (9.0, 23.0, 7.0)):
        for i in range(-1, 2):
            for j in range(-1, 2):
                f.plate(at(x + 4.4 * i, y + 4.0 * j, 2.0), NEAR, UP, (4.0, 4.0, 3.7), "liver")
    gut = [(0, 16), (-14, 8), (-15, -8), (-2, -12)]
    chain(f, tuple((x, y, 2.0) for x, y in ((-15, 9), (-8, 13), (6, 12), (14, 7), (13, -3), (5, -9), (-6, -9), (-9, -2), (-3, 3), (4, 2))), 4.6, 4.6, "gut", 4.0, step=4.6)
    # the leaf round it
    n = 40
    L = []
    for i in range(n):
        a = TAU * i / n
        r = 1.0 + (0.12 if abs(a - 0.5 * math.pi) < 0.12 else 0.0)
        L.append((88.0 * math.cos(a) * (1.0 - 0.14 * math.sin(a)), 12.0 + 104.0 * math.sin(a) * r))
    ring(L, "leaf edge", 5.4, -8.0)
    for g in (-1.0, 1.0):
        for x0, y0, x1, y1 in ((5, -62, 44, -48), (5, 88, 34, 100), (58, 18, 82, 28), (62, -16, 80, -8), (34, 86, 54, 92)):
            chain(f, ((x0 * g, y0, -8), (x1 * g, y1, -8)), 2.8, 2.2, "rib", 2.6, step=6.4)
    chain(f, ((0, -92, -8), (0, -72, -8), (0, -50, -8), (0, -34, -8)), 4.4, 3.6, "rib", 3.0, step=6.4)
    chain(f, ((0, 84, -8), (0, 96, -8), (0, 114, -8)), 3.6, 4.4, "rib", 3.0, step=6.4)
    for i, (x, y) in enumerate(((14.0, -56.0), (28.0, -60.0), (18.0, -70.0), (32.0, -74.0), (13.0, -83.0), (42.0, -64.0))):
        ring([(x + 7.0 * math.cos(TAU * k / 9), y + 7.0 * math.sin(TAU * k / 9)) for k in range(9)], "egg", 2.6, 3.0)
        f.plate(at(x - 1.0, y + 1.0, 3.0), NEAR, UP, (4.0, 3.0, 3.6), "tadpole")
        f.plate(at(x + 2.4, y - 1.6, 3.0), NEAR, W.unit(at(1.0, -0.7)), (1.8, 2.6, 4.6), "tadpole")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NothingToHide": (nothing_to_hide, "A glass frog seen from below on a leaf, its heart, liver and gut showing through its skin.", "You can watch its heart beat, and it cannot stop you. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
