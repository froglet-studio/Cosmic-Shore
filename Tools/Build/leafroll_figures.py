#!/usr/bin/env python3
"""A long-necked weevil rolling one leaf into a cradle for one egg."""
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


def one_leaf_cradle():
    """A giraffe weevil and the cradle it rolls, in three pictures along a twig over its back: a whole leaf; the same leaf cut across and rolled up from the tip halfway; and the leaf rolled right up into a neat little barrel hanging by a thread, one side open, an egg inside. Below, large, the weevil itself: a small round beetle on six bent legs, with a neck longer than its body lifted toward the barrel."""
    f = Figure()
    chain(f, ((-88.0, 92.0), (-40.0, 97.0), (0.0, 93.0), (40.0, 97.0), (86.0, 92.0)), 7.0, 5.0, "twig", 7.0, step=5.6)
    x = -58.0                                                             # a whole leaf
    chain(f, ((x, 93.0), (x, 84.0)), 4.0, 4.0, "stalk", 4.0, step=4.4)
    shape(f, ((0, 82), (12, 74), (20, 58), (20, 42), (12, 26), (0, 14), (-12, 26), (-20, 42), (-20, 58), (-12, 74)), x, 0.0, 1.0, "leaf", 4.0, 4.2)
    chain(f, ((x, 80.0, 4.6), (x, 19.0, 4.6)), 3.0, 2.4, "midrib", 3.0, step=5.0)
    for y in (66.0, 52.0, 38.0):
        for g in (-1.0, 1.0):
            chain(f, ((x + g * 2.5, y - 4.0, 4.6), (x + g * 15.0, y + 5.0, 4.6)), 2.2, 2.0, "vein", 2.6, step=4.6)
    x = 0.0                                                               # cut and half rolled
    chain(f, ((x, 92.0), (x, 66.0)), 3.6, 3.6, "midrib", 4.0, step=4.4)
    for g in (-1.0, 1.0):
        shape(f, ((3, 82), (12, 76), (17, 70), (3, 70)), x, 0.0, 1.0, "leaf stub", 4.0, 3.6, flip=g)
    shape(f, ((-20, 64), (20, 64), (21, 40), (-21, 40)), x, 0.0, 1.0, "leaf", 4.0, 4.2)
    for m in range(7):
        for q in range(9):
            a = TAU * q / 9.0
            f.plate(at(x - 19.8 + 6.6 * m, 31.0 + 8.0 * math.sin(a), 8.0 * math.cos(a)), W.unit(UP * math.sin(a) + NEAR * math.cos(a)), RIGHT, (5.4, 3.0, 6.2), "roll")
    x = 58.0                                                              # the finished cradle
    chain(f, ((x, 92.0), (x, 66.0)), 3.4, 3.0, "stalk", 3.6, step=4.6)
    for m in range(8):
        w = 13.0 if 0 < m < 7 else 10.0
        for q in range(12):
            a = TAU * q / 12.0
            if math.cos(a) > 0.5 and 2 <= m <= 5:
                continue
            f.plate(at(x + w * math.sin(a), 61.0 - 6.0 * m, w * math.cos(a)), W.unit(RIGHT * math.sin(a) + NEAR * math.cos(a)), UP, (0.5 * w, 3.0, 5.7), "cradle")
    f.plate(at(x, 40.0, 2.0), NEAR, UP, (8.0, 8.0, 14.0), "egg")
    # the weevil
    shape(f, ((-76, -40), (-72, -26), (-58, -17), (-38, -17), (-24, -25), (-19, -36), (-24, -48), (-40, -55), (-58, -55), (-71, -50)), 0.0, 0.0, 1.0, "weevil", 15.0, 4.0)
    for m in range(5):                                                    # the line where the wing cases meet the belly
        f.plate(at(-68.0 + 10.0 * m, -40.0, 16.0), NEAR, RIGHT, (2.6, 3.0, 8.0), "wing case")
    chain(f, ((-20.0, -34.0), (-4.0, -26.0), (18.0, -14.0), (40.0, -6.0), (58.0, -6.0)), 10.0, 6.0, "neck", 9.0, step=4.6)
    shape(f, ((56, -1), (66, 2), (76, -2), (86, -10), (82, -14), (72, -13), (58, -13)), 0.0, 0.0, 1.0, "weevil head", 9.0, 3.4, holes=((67.0, -5.0, 2.6),))
    for a in (1.2, 0.55):
        d = at(math.cos(a), math.sin(a))
        for m in range(5):
            f.plate(at(72.0, 2.0) + d * (3.0 + 4.0 * m), NEAR, d, (2.4 if m < 3 else 4.0, 3.0, 3.8), "antenna")
    for a, b, c, e in (((-66, -50), (-86, -46), (-92, -72), (-100, -74)), ((-48, -54), (-54, -64), (-46, -78), (-38, -80)), ((-26, -46), (-8, -44), (2, -72), (10, -76))):
        for z in (8.0, -8.0):
            s = 7.0 if z < 0 else 0.0
            chain(f, ((a[0] + s, a[1], z), (b[0] + s, b[1], z), (c[0] + s, c[1], z), (e[0] + s, e[1], z)), 6.0, 3.6, "weevil leg", 5.0, step=4.6)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneLeafCradle": (one_leaf_cradle, "A long-necked weevil rolling one leaf into a cradle for one egg.", "One leaf, one egg, no glue. The wall is also the supper. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
