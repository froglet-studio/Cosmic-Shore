#!/usr/bin/env python3
"""Four beetles from above: stag beetle, hercules beetle, ladybird and longhorn."""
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




def six_legs_four_ideas(seed=0):
    """Four beetles from above, two over two: a stag beetle with antlers for jaws, a hercules beetle with one long horn over
    another, a ladybird, round and spotted, and a longhorn whose feelers are far longer than itself."""
    f = Figure()

    def body(cx, cy, k, ab, th, hd, spots=()):
        for s in (-1.0, 1.0):                                             # wing cases, a seam between them
            pts = [(1.2, ab[0]), (ab[1] * 0.75, ab[0] - 1), (ab[1], ab[0] - 0.3 * ab[2]), (ab[1] * 0.92, ab[0] - 0.7 * ab[2]), (ab[1] * 0.4, ab[0] - 0.97 * ab[2]), (1.2, ab[0] - ab[2])]
            shape(f, pts, cx, cy, k, "wing case", 5.0, 3.4, flip=s, holes=[(x, y, 4.0) for x, y in spots])
        shape(f, [(-th[0], ab[0] + 3), (-th[0] * 0.8, ab[0] + 3 + th[1]), (th[0] * 0.8, ab[0] + 3 + th[1]), (th[0], ab[0] + 3)], cx, cy, k, "thorax", 4.0, 3.4)
        y = ab[0] + 6 + th[1]
        shape(f, [(-hd[0], y), (-hd[0] * 0.8, y + hd[1]), (hd[0] * 0.8, y + hd[1]), (hd[0], y)], cx, cy, k, "head", 3.0, 3.2)
        return y + hd[1]

    def legs(cx, cy, k, x0, ys, long):
        for s in (-1.0, 1.0):
            for (y, up) in zip(ys, (0.7, -0.1, -0.8)):
                a = (cx + s * k * x0, cy + k * y)
                b = (a[0] + s * k * long * 0.45, a[1] + k * long * 0.5 * up)
                c = (b[0] + s * k * long * 0.35, b[1] + k * long * (0.8 * up - 0.12))
                chain(f, ((*a, -4), (*b, -2), (*c, -6)), 4.0, 2.4, "leg", 3.4, step=4.8)

    # stag beetle, upper left
    cx, cy, k = -44.0, 40.0, 0.92
    y = body(cx, cy, k, (6, 15, 44), (14, 10), (12, 8))
    legs(cx, cy, k, 15, (12, 0, -16), 26)
    for s in (-1.0, 1.0):
        P = lambda *p: [(cx + s * k * a, cy + k * b, 3) for a, b in p]
        chain(f, P((7, y + 2), (18, y + 12), (18, y + 26), (8, y + 36)), 6.0, 3.6, "antler jaw", 5.0, step=4.8)
        chain(f, P((14, y + 17), (6, y + 20)), 4.0, 2.4, "antler jaw", 4.0, step=4.4)
        chain(f, P((15, y + 31), (17, y + 38)), 3.4, 2.4, "antler jaw", 4.0, step=4.4)
    # hercules beetle, upper right
    cx, cy, k = 48.0, 36.0, 0.92
    y = body(cx, cy, k, (4, 18, 46), (16, 14), (7, 6))
    legs(cx, cy, k, 18, (10, -4, -20), 26)
    chain(f, ((cx, cy + k * 18, 9), (cx + 2, cy + k * (y + 14), 15), (cx, cy + k * (y + 44), 9)), 9.0, 3.4, "upper horn", 7.0, step=5.0)
    chain(f, ((cx + 9, cy + k * (y + 2), -2), (cx + 13, cy + k * (y + 18), 0), (cx + 9, cy + k * (y + 32), 4)), 5.4, 2.8, "lower horn", 5.0, step=4.8)
    # ladybird, lower left
    cx, cy, k = -44.0, -58.0, 0.92
    y = body(cx, cy, k, (14, 27, 50), (15, 7), (8, 5), ((9, 4), (18, -8), (9, -21)))
    legs(cx, cy, k, 25, (12, -8, -26), 15)
    for s in (-1.0, 1.0):
        chain(f, ((cx + 5 * s, cy + k * (y + 2), 2), (cx + 12 * s, cy + k * (y + 9), 2)), 2.8, 3.8, "feeler", 3.0, step=4.4)
    # longhorn, lower right
    cx, cy, k = 48.0, -60.0, 0.92
    y = body(cx, cy, k, (8, 11, 50), (9, 9), (8, 7))
    legs(cx, cy, k, 11, (14, 2, -14), 27)
    for s in (-1.0, 1.0):
        chain(f, [(cx + s * k * a, cy + k * b, 5) for a, b in ((6, y + 1), (15, y + 13), (30, y + 14), (42, y - 2), (45, y - 28), (39, y - 56), (30, y - 74))], 4.4, 2.2, "long feeler", 3.6, step=5.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SixLegsFourIdeas": (six_legs_four_ideas, "Four beetles from above: stag beetle, hercules beetle, ladybird and longhorn.", "Same parts in the box, four ways to put them together. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
