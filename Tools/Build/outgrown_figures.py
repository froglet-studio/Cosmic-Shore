#!/usr/bin/env python3
"""Four animals and what they left off: a snake and its skin, a stag and an antler, a crab and its shell, a dragonfly and its husk."""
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




def outgrew_it(seed=0):
    """Four animals and what they have just left off, two above two: a snake crawling out of its own hollow skin; a stag
    with one antler on and one on the ground; a crab backing out of its empty shell; and a dragonfly drying on a reed over
    the husk it climbed out of."""
    f = Figure()
    # snake
    ox, oy = -58.0, 52.0
    chain(f, ((ox - 6, oy - 4, 0), (ox + 8, oy + 10, 0), (ox + 24, oy + 6, 0), (ox + 32, oy - 8, 0), (ox + 46, oy - 6, 0)), 9.0, 8.0, "snake", 9.0, step=5.0)
    shape(f, ((-8, -6), (-7, 6), (3, 8), (13, 3), (13, -4), (3, -8)), ox + 50, oy - 4, 1.0, "head", 11.0, 2.8, holes=((3, 3, 2.0),))
    for d in (0.3, -0.3):
        bar(f, at(ox + 65, oy - 4, 4), at(ox + 65, oy - 4, 4) + at(math.cos(d), math.sin(d)) * 9, 1.6, 2.0, "tongue", 4.6)
    mid = [(-52, 14), (-42, 20), (-32, 14), (-24, 0), (-14, -8), (-6, -5)]
    for i in range(len(mid) - 1):                                         # the old skin: two thin walls and open hoops
        a, b = mid[i], mid[i + 1]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        for s in (-1.0, 1.0):
            bar(f, at(ox + a[0] + s * 8 * nx, oy + a[1] + s * 8 * ny), at(ox + b[0] + s * 8 * nx, oy + b[1] + s * 8 * ny), 1.8, 2.4, "old skin", 5.4)
        bar(f, at(ox + a[0] - 6 * nx, oy + a[1] - 6 * ny), at(ox + a[0] + 6 * nx, oy + a[1] + 6 * ny), 1.5, 2.0, "old skin", 5.4)
    bar(f, at(ox - 60, oy - 20), at(ox + 60, oy - 20), 3.6, 9.0, "ground", 7.0)
    # stag
    ox, oy = 58.0, 50.0
    shape(f, ((-34, -8), (-36, 6), (-26, 13), (-4, 12), (6, 18), (14, 32), (22, 28), (18, 10), (10, -6), (-10, -8)), ox, oy, 1.0, "stag", 7.0, 3.6)
    shape(f, ((-8, -4), (-8, 6), (0, 9), (8, 4), (17, -3), (14, -7), (3, -8)), ox + 22, oy + 34, 1.0, "head", 6.0, 2.9, holes=((2, 2, 2.1),))
    chain(f, ((ox + 17, oy + 43, 4), (ox + 10, oy + 54, 5), (ox - 4, oy + 60, 5), (ox - 16, oy + 72, 5)), 4.0, 3.0, "antler", 4.0, step=5.0)
    for x, y in ((12, 52), (2, 58), (-8, 64)):
        bar(f, at(ox + x, oy + y + 2, 5), at(ox + x + 7, oy + y + 16, 5), 2.8, 3.0, "point", 5.0)
    for x, d in ((-31, -2), (-23, 1), (3, 0), (10, 1)):
        chain(f, ((ox + x, oy - 10, 0), (ox + x + d, oy - 34, 0)), 4.0, 3.4, "leg", 4.4, step=5.0)
    chain(f, ((ox + 22, oy - 34, 4), (ox + 34, oy - 30, 4), (ox + 48, oy - 32, 4), (ox + 60, oy - 26, 4)), 4.0, 3.0, "antler on the ground", 4.0, step=5.0)
    for x, y in ((30, -29), (40, -29), (50, -29)):
        bar(f, at(ox + x, oy + y, 4), at(ox + x + 5, oy + y + 15, 4), 2.8, 3.0, "point", 5.0)
    bar(f, at(ox - 42, oy - 39), at(ox + 62, oy - 39), 3.6, 9.0, "ground", 7.0)
    # crab
    ox, oy = -58.0, -72.0
    n = 16
    shape(f, [(20 * math.cos(TAU * i / n), 13 * math.sin(TAU * i / n)) for i in range(n)], ox + 27, oy + 10, 1.0, "crab", 8.0, 3.5, holes=((-7, 6, 2.1), (7, 6, 2.1)))
    rim(f, [(ox - 30 + 23 * math.cos(TAU * i / n), oy - 6 + 15 * math.sin(TAU * i / n)) for i in range(n)], "empty shell", 3.0, 7.0, step=5.2)
    for cx, cy, k, w, part in ((27, 10, 1.0, 4.0, "leg"), (-30, -6, 1.1, 2.0, "empty leg")):
        for s in (-1.0, 1.0):
            chain(f, ((ox + cx + s * 17 * k, oy + cy + 8 * k, 3), (ox + cx + s * 28 * k, oy + cy + 18 * k, 4), (ox + cx + s * 20 * k, oy + cy + 28 * k, 4)), w, w * 1.4, "claw" if w > 3 else "empty claw", 4.0, step=4.8)
            for d in (0.1, -0.4, -0.9):
                bar(f, at(ox + cx + s * 19 * k * math.cos(d), oy + cy + 12 * k * math.sin(d)), at(ox + cx + s * 33 * k * math.cos(d), oy + cy + 28 * k * math.sin(d)), 0.7 * w, 2.6, part, 4.8)
    # dragonfly
    ox, oy = 60.0, -72.0
    chain(f, ((ox - 2, oy - 46, 0), (ox, oy, 0), (ox + 3, oy + 52, 0)), 4.0, 3.0, "reed", 4.6, step=6.0)
    chain(f, ((ox + 5, oy - 40, 0), (ox + 24, oy - 14, 0), (ox + 38, oy + 6, 0)), 3.0, 2.0, "reed", 3.6, step=6.0)
    chain(f, ((ox + 2, oy + 34, 7), (ox - 1, oy + 22, 7), (ox - 3, oy - 12, 7)), 6.0, 2.8, "dragonfly", 6.0, step=4.8)
    for s in (-1.0, 1.0):
        orb(f, ox + 2 + s * 4.6, oy + 40, 7.0, 4.0, "great eye")
        for y, d, L in ((30, 0.16, 42), (24, -0.2, 38)):
            o = at(ox + s * 4, oy + y, 8)
            u = at(s * math.cos(d), math.sin(d))
            bar(f, o, o + u * L, 2.2, 2.2, "wing", 5.4)
            bar(f, o + u * 9 - UP * 6, o + u * L - UP * 6, 2.2, 2.2, "wing", 5.4)
            bar(f, o + u * (L + 1) - UP * 1, o + u * (L + 1) - UP * 6, 2.2, 2.2, "wing", 4.4)
    rim(f, [(ox - 2 + x, oy - 32 + y) for x, y in ((-6, 12), (-9, 0), (-7, -12), (0, -17), (7, -12), (9, 0), (6, 12), (3, 5), (0, 2), (-3, 5))], "split husk", 2.6, 6.0, z=8.0, step=4.4)
    for s in (-1.0, 1.0):
        for y in (-24, -32, -40):
            bar(f, at(ox - 2 + s * 9, oy + y, 8), at(ox - 2 + s * 20, oy + y - 6, 6), 1.7, 2.0, "empty leg", 5.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OutgrewIt": (outgrew_it, "Four animals and what they left off: a snake and its skin, a stag and an antler, a crab and its shell, a dragonfly and its husk.", "Nothing here was taken back. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
