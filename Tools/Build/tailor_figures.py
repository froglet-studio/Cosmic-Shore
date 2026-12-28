#!/usr/bin/env python3
"""A tailorbird at its nest."""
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


def small_alterations():
    """A tailorbird sewing its nest: from a twig across the top hangs one big pointed leaf curled into a deep pouch, its two edges drawn together down the front by big cross stitches of thread, with three open beaks looking out of the top; at the right a small round bird with a long needle of a bill and a tail stuck straight up clings to a thin stem and pulls one long thread from the seam."""
    f = Figure()
    chain(f, ((-86.0, 88.0), (-40.0, 96.0), (20.0, 94.0), (74.0, 102.0)), 8.0, 6.0, "twig", 8.0, step=10.0, z=-6.0)
    chain(f, ((-44.0, 92.0), (-48.0, 78.0), (-49.0, 66.0)), 5.0, 5.0, "stem", 5.0, step=7.0, z=-10.0)
    X = -47.0
    rows = ((54.0, 0.0), (44.0, 32.0), (34.0, 35.0), (24.0, 36.0), (14.0, 36.0), (4.0, 35.0), (-6.0, 33.0), (-16.0, 30.0), (-26.0, 26.0), (-36.0, 21.0), (-46.0, 15.0), (-56.0, 9.0), (-65.0, 4.0))
    for y, r in rows[1:]:
        for g in (-1.0, 1.0):                                            # the two edges of the leaf, a dark seam between
            if r > 6.0:
                f.plate(at(X + g * (3.0 + 0.5 * r), y, 14.0), W.unit(NEAR + RIGHT * 0.5 * g), UP, (r - 1.0, 4.0, 9.4), "leaf")
        if r <= 6.0:
            f.plate(at(X, y, 10.0), NEAR, UP, (8.0, 4.0, 9.4), "leaf")
    for m in range(6):                                                   # the back of the leaf, standing up behind
        w = (60.0, 58.0, 50.0, 38.0, 24.0, 10.0)[m]
        f.plate(at(X, 44.0 + 6.4 * m, -16.0), NEAR, UP, (w, 4.0, 6.0), "leaf")
    for m, y in enumerate((30.0, 15.0, 0.0, -15.0, -30.0)):              # the stitches
        for g in (-1.0, 1.0):
            f.plate(at(X, y, 22.0 + 1.6 * g), NEAR, W.unit(at(1.0, 0.8 * g)), (3.4, 2.6, 19.0), "stitch")
    for x in (-19.0, 0.0, 19.0):                                         # three beaks
        for g in (-1.0, 1.0):
            f.plate(at(X + x + 4.0 * g, 57.0, 4.0), NEAR, W.unit(at(0.45 * g, 1.0)), (5.0, 7.0, 13.0), "beak")
        f.plate(at(X + x, 48.0, 2.0), NEAR, UP, (12.0, 12.0, 8.0), "chick")
    B = at(58.0, 2.0)                                                    # the bird, facing left
    q = lambda a, b, c=0.0: B + RIGHT * a + UP * b + NEAR * c
    for a, lo, hi in ((-14.0, -8.0, 14.0), (-7.0, -13.0, 16.0), (0.0, -15.0, 15.0), (7.0, -14.0, 12.0), (14.0, -10.0, 9.0), (21.0, -4.0, 8.0)):
        f.plate(q(a, (lo + hi) / 2), NEAR, UP, (6.6, 18.0, hi - lo), "bird")
    for m, w in enumerate((16.0, 21.0, 20.0, 13.0)):
        f.plate(q(-15.0, 17.6 + 5.2 * m), NEAR, UP, (w, 16.0, 5.0), "head")
    f.plate(q(-19.0, 25.0, 9.0), NEAR, UP, (4.6, 3.0, 4.6), "eye")
    for m in range(4):
        f.plate(q(-29.0 - 6.0 * m, 23.0 - 1.0 * m), NEAR, RIGHT, (4.6 - 0.7 * m, 4.0, 5.8), "bill")
    for m in range(5):
        f.plate(q(24.0 + 1.4 * m, 12.0 + 8.0 * m), NEAR, W.unit(at(0.17, 1.0)), (7.0, 4.0, 7.6), "tail")
    for m, w in enumerate((9.0, 12.0, 9.0)):
        f.plate(q(2.0 + 6.0 * m, 0.0 - 1.5 * m, 11.0), NEAR, RIGHT, (w, 3.4, 5.8), "wing")
    for x in (-4.0, 6.0):
        chain(f, ((58.0 + x, -12.0), (56.0 + x, -24.0), (60.0, -32.0)), 3.0, 3.0, "leg", 3.0, step=6.0, z=2.0)
    chain(f, ((20.0, -84.0), (40.0, -52.0), (62.0, -34.0), (88.0, -22.0)), 6.0, 4.0, "twig", 6.0, step=9.0, z=-2.0)
    chain(f, ((8.0, 20.0), (-8.0, 19.0), (-33.0, 15.0)), 2.6, 2.6, "thread", 2.6, step=7.0, z=22.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SmallAlterations": (small_alterations, "A tailorbird sewing a leaf into a nest, with its chicks inside.", "It uses its own needle and somebody else's cloth. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
