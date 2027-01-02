#!/usr/bin/env python3
"""A twig caterpillar."""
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


def one_twig_too_many():
    """A twig caterpillar on its branch: a straight upright bough with three bare side twigs standing out at the same slant, two at the right and one at the left; and a fourth on the left that is as thick and as straight as they are but is a caterpillar, held only by two pairs of feet at its hind end, with rings round it, three pairs of tiny legs folded at its top end and a small round head; above, a small round bird sits on the end of the top twig and looks the wrong way."""
    f = Figure()
    chain(f, ((20.0, -116.0), (18.0, -50.0), (22.0, 20.0), (18.0, 112.0)), 17.0, 11.0, "bough", 16.0, step=9.6)
    def slant(x, y, g):
        return at(x, y), W.unit(at(g * 0.86, 0.6))
    for x, y, g, L in ((28.0, -70.0, 1.0, 8), (27.0, 26.0, 1.0, 8), (12.0, 52.0, -1.0, 9)):
        o, u = slant(x, y, g)
        for m in range(L):
            w = 10.0 - 0.7 * m
            f.plate(o + u * (5.0 + 8.0 * m), NEAR, u, (w, w, 7.7), "twig")
        s = W.unit(np.cross(u, NEAR))
        for a, b in ((22.0, 1.0), (44.0, -1.0)):                         # buds
            f.plate(o + u * a + s * b * 7.4, NEAR, W.unit(u + s * 0.8 * b), (4.6, 4.6, 6.6), "bud")
        f.plate(o + u * (8.0 * L + 5.0), NEAR, u, (3.0, 3.0, 7.0), "bud")
    o, u = slant(9.0, -44.0, -1.0)                                       # the one that is not a twig
    s = W.unit(np.cross(u, NEAR))
    if float(s @ UP) > 0.0:
        s = -s
    for m in range(11):
        w = (11.0, 12.0, 11.0, 10.4, 10.4, 10.4, 10.4, 10.4, 10.4, 10.4, 10.0)[m]
        f.plate(o + u * (6.0 + 7.4 * m), NEAR, u, (w, w, 5.4), "larva")
        if m < 10:
            f.plate(o + u * (9.7 + 7.4 * m), NEAR, u, (w - 4.4, w - 4.4, 1.6), "ring")
    for a in (4.0, 13.0):
        f.plate(o + u * a + s * 9.0, NEAR, s, (6.0, 9.0, 7.0), "foot")
    for m in range(3):
        f.plate(o + u * (66.0 + 6.0 * m) + s * 8.6, NEAR, W.unit(s + u * 0.5), (2.6, 7.0, 7.0), "leg")
    for m, w in enumerate((13.0, 14.0, 9.0)):
        f.plate(o + u * (88.0 + 4.8 * m), NEAR, u, (w, 13.0, 4.5), "head")
    f.plate(o + u * 93.0 + NEAR * 8.0 + s * 3.0, NEAR, u, (4.0, 3.0, 4.0), "eye")
    B = at(82.0, 82.0)                                                   # the bird, facing right
    for a, lo, hi in ((-14.0, -4.0, 6.0), (-7.4, -8.0, 9.0), (-0.8, -10.0, 11.0), (5.8, -9.0, 12.0)):
        f.plate(B + RIGHT * a + UP * (lo + hi) / 2, NEAR, UP, (6.2, 15.0, hi - lo), "bird")
    for m, w in enumerate((13.0, 14.0, 9.0)):
        f.plate(B + RIGHT * 7.0 + UP * (14.6 + 4.8 * m), NEAR, UP, (w, 12.0, 4.6), "birdhead")
    f.plate(B + RIGHT * 9.0 + UP * 19.4 + NEAR * 7.4, NEAR, UP, (3.4, 3.0, 3.4), "eye")
    f.plate(B + RIGHT * 17.6 + UP * 18.0, NEAR, RIGHT, (3.4, 3.4, 6.4), "bill")
    for m in range(3):
        f.plate(B - RIGHT * (20.0 + 6.0 * m) - UP * 1.6 * m, NEAR, RIGHT, (6.0, 4.0, 5.6), "tail")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneTwigTooMany": (one_twig_too_many, "A twig caterpillar standing out from a bough among real twigs, with a bird close by.", "Count them again tomorrow. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
