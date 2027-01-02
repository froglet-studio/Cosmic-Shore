#!/usr/bin/env python3
"""The five kinds of animal with a backbone: a bird, a mouse, a fish, a frog and a lizard."""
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




def we_all_have_a_backbone(seed=0):
    """The five kinds of animal with a backbone, two above three: a bird and a mammal, a mouse; and below them a fish, a
    frog and a lizard."""
    f = Figure()
    # bird, facing left
    ox, oy = -52.0, 44.0
    shape(f, ((-38, 16), (-28, 24), (-16, 22), (-8, 12), (14, 6), (42, 4), (44, -4), (18, -10), (0, -18), (-16, -14), (-24, 0), (-28, 10)), ox, oy, 1.0, "bird", 1.0, 3.4, holes=((-22, 16, 3.2),))
    bar(f, at(ox - 36, oy + 16), at(ox - 47, oy + 14), 3.4, 3.4, "beak", 4.6)
    for k in range(4):
        d = 1.05 - 0.22 * k
        bar(f, at(ox - 4 + 5 * k, oy + 10 - 1.5 * k), at(ox - 4 + 5 * k + (40 - 3 * k) * math.cos(d), oy + 10 - 1.5 * k + (40 - 3 * k) * math.sin(d)), 6.4, 2.8, "raised wing", 5.4)
    for x in (-6, 4):
        chain(f, ((ox + x, oy - 18, 0), (ox + x + 2, oy - 31, 0), (ox + x - 7, oy - 33, 0)), 2.4, 2.4, "leg", 2.6, step=4.6)
    # mouse, facing left
    ox, oy = 58.0, 38.0
    shape(f, ((-48, -8), (-32, 5), (-16, 10), (4, 20), (24, 16), (34, 0), (32, -14), (-18, -15), (-34, -13)), ox, oy, 1.0, "mouse", 1.0, 3.5, holes=((-26, -3, 3.6),))
    n = 10
    shape(f, [(11 * math.cos(TAU * i / n), 11 * math.sin(TAU * i / n)) for i in range(n)], ox - 13, oy + 18, 1.0, "round ear", 4.0, 2.9)
    chain(f, ((ox + 34, oy - 10, 0), (ox + 48, oy - 14, 0), (ox + 57, oy - 2, 0), (ox + 52, oy + 14, 0)), 3.0, 2.0, "thin tail", 2.6, step=5.0)
    for d in (2.8, 3.2, 3.6):
        bar(f, at(ox - 45, oy - 9), at(ox - 45 + 13 * math.cos(d), oy - 9 + 13 * math.sin(d)), 1.4, 1.6, "whisker", 4.6)
    for x in (-20, -10, 18, 28):
        bar(f, at(ox + x, oy - 17), at(ox + x - 3, oy - 24), 4.0, 4.0, "foot", 4.4)
    # fish
    ox, oy = -90.0, -46.0
    shape(f, ((-34, 0), (-20, 12), (0, 15), (18, 6), (32, 17), (30, 0), (32, -17), (18, -6), (0, -14), (-20, -11)), ox, oy, 1.0, "fish", 1.0, 3.4, holes=((-17, 3, 3.2),))
    shape(f, ((-12, 15), (-4, 25), (8, 21), (10, 12)), ox, oy, 1.0, "back fin", 2.0, 3.0)
    # frog from above
    ox, oy = -4.0, -60.0
    shape(f, ((-10, -17), (-14, 0), (-14, 12), (-6, 21), (6, 21), (14, 12), (14, 0), (10, -17)), ox, oy, 1.0, "frog", 8.0, 3.0)
    for s in (-1.0, 1.0):
        f.plate(at(ox + s * 13, oy + 20, 3), NEAR, UP, (7.0, 8.0, 7.0), "eye standing out")
        chain(f, ((ox + s * 12, oy + 7, 0), (ox + s * 22, oy + 3, 0), (ox + s * 20, oy + 16, 0)), 3.8, 3.2, "front leg", 3.4, step=4.8)
        chain(f, ((ox + s * 9, oy - 15, 0), (ox + s * 24, oy - 5, 0), (ox + s * 14, oy - 25, 0), (ox + s * 26, oy - 30, 0)), 5.4, 4.2, "folded back leg", 4.0, step=4.8)
    # lizard from above
    ox, oy = 86.0, -56.0
    shape(f, ((-42, 0), (-34, 8), (-24, 6), (-18, 9), (4, 9), (12, 4), (12, -4), (4, -9), (-18, -9), (-24, -6), (-34, -8)), ox, oy, 1.0, "lizard", 6.0, 3.0)
    chain(f, ((ox + 12, oy, 0), (ox + 28, oy - 5, 0), (ox + 40, oy + 6, 0), (ox + 54, oy + 18, 0), (ox + 50, oy + 30, 0)), 7.4, 2.4, "long tail", 4.0, step=5.2)
    for x, dx in ((-15, -7), (6, 7)):
        for s in (-1.0, 1.0):
            chain(f, ((ox + x, oy + s * 9, 0), (ox + x - 0.4 * dx, oy + s * 20, 0), (ox + x + dx, oy + s * 25, 0)), 3.6, 2.8, "leg out to the side", 3.0, step=4.8)
            for q in (-0.5, 0.1, 0.7):
                d = s * (math.pi / 2 - q * math.copysign(1.0, dx) - 0.3 * math.copysign(1.0, dx))
                bar(f, at(ox + x + dx, oy + s * 26), at(ox + x + dx + 7 * math.cos(d), oy + s * 26 + 7 * math.sin(d)), 1.4, 1.6, "toe", 4.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WeAllHaveABackbone": (we_all_have_a_backbone, "The five kinds of animal with a backbone: a bird, a mouse, a fish, a frog and a lizard.", "Though some use it more than others. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
