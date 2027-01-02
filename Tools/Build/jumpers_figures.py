#!/usr/bin/env python3
"""Four great jumpers in the air: a kangaroo, a frog, a grasshopper and a salmon going up a waterfall."""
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




def spring_loaded(seed=0):
    """Four great jumpers, two above two, each stretched out in the air over a bow of footprints of light: a kangaroo with
    its tail out behind; a frog at full stretch; a grasshopper with its long legs thrown back; and a salmon curved over a
    waterfall."""
    f = Figure()

    def bow(ox, y0, w, h, n=11):
        for i in range(n):
            t = i / (n - 1)
            if 0.18 < t < 0.82:
                continue
            x = -w + 2 * w * t
            f.plate(at(ox + x, y0 + h * (1 - (x / w) ** 2)), NEAR, at(1, -2 * h * x / w ** 2), (2.4, 3.0, 5.4), "the path of the jump")
    # kangaroo
    ox, oy = -60.0, 56.0
    shape(f, ((-20, -10), (-20, 4), (-6, 12), (12, 20), (22, 18), (18, 8), (2, -8)), ox, oy, 1.0, "kangaroo", 7.0, 3.5)
    shape(f, ((-8, -6), (-8, 5), (-1, 9), (7, 4), (15, -2), (13, -6), (3, -8)), ox + 28, oy + 26, 1.0, "head", 6.0, 2.8, holes=((2, 1, 2.0),))
    for x in (0, 5):
        chain(f, ((ox + 22 + x, oy + 34, 0), (ox + 16 + x, oy + 48, 0)), 4.6, 3.6, "ear", 3.6, step=4.8)
    chain(f, ((ox - 20, oy - 4, 0), (ox - 36, oy - 2, 0), (ox - 54, oy + 8, 0)), 7.6, 4.0, "great tail", 6.0, step=5.2)
    chain(f, ((ox - 12, oy - 6, 6), (ox - 2, oy - 18, 7), (ox - 22, oy - 24, 7), (ox - 40, oy - 34, 7)), 8.0, 4.6, "hind leg", 6.0, step=5.2)
    chain(f, ((ox + 14, oy + 8, 5), (ox + 22, oy + 0, 5), (ox + 29, oy + 5, 5)), 3.8, 3.0, "arm", 3.6, step=4.4)
    bow(ox, oy - 40, 58, 30)
    bar(f, at(ox - 54, oy - 44), at(ox + 54, oy - 44), 3.6, 9.0, "ground", 7.0)
    # frog
    ox, oy = 58.0, 58.0
    shape(f, ((-20, -10), (-18, 2), (-4, 12), (12, 18), (24, 18), (28, 10), (18, 2), (0, -8)), ox, oy, 1.0, "frog", 8.0, 3.5, holes=((18, 12, 2.6),))
    orb(f, ox + 15, oy + 22, 0.0, 4.2, "eye")
    for z in (5.0, -5.0):
        k = 1 if z > 0 else 0
        chain(f, ((ox - 16, oy - 6, z), (ox - 32, oy - 8 - 5 * k, z), (ox - 46, oy - 20 - 5 * k, z), (ox - 56, oy - 30 - 5 * k, z)), 6.4, 3.6, "long hind leg", 5.0, step=5.0)
        for d in (3.5, 3.95, 4.4):
            bar(f, at(ox - 57, oy - 32 - 5 * k, z), at(ox - 57, oy - 32 - 5 * k, z) + at(math.cos(d), math.sin(d)) * 10, 2.4, 2.4, "toe", 4.6)
        chain(f, ((ox + 14, oy + 2, z), (ox + 24, oy - 6 - 4 * k, z), (ox + 36, oy - 6 - 4 * k, z)), 4.4, 3.4, "front leg", 4.0, step=4.6)
    # grasshopper
    ox, oy = -58.0, -66.0
    chain(f, ((ox - 34, oy - 10, 0), (ox - 10, oy, 0), (ox + 14, oy + 10, 0)), 9.0, 11.0, "grasshopper", 8.0, step=5.0)
    shape(f, ((-6, -10), (-8, 4), (0, 9), (8, 5), (8, -10), (2, -13)), ox + 23, oy + 14, 1.0, "head", 7.0, 2.9, holes=((3, 2, 2.4),))
    for z in (4.0, -4.0):
        chain(f, ((ox + 26, oy + 23, z), (ox + 38, oy + 32, z), (ox + 50, oy + 33, z)), 2.0, 1.6, "feeler", 2.0, step=5.0)
        chain(f, ((ox + 4, oy + 2, 2 * z), (ox - 26, oy + 24 + z, 2.6 * z), (ox - 40, oy + 0 + z, 2.6 * z), (ox - 56, oy - 32 + z, 2.6 * z)), 6.4 if z > 0 else 5.0, 2.8, "long hind leg", 5.0, step=5.2)
    for x, d in ((14, -0.9), (4, -1.5)):
        chain(f, ((ox + x, oy + 4, 5), (ox + x + 12 * math.cos(d), oy + 4 + 14 * math.sin(d), 6), (ox + x + 4 + 12 * math.cos(d), oy - 8 + 14 * math.sin(d), 6)), 2.6, 2.0, "leg", 2.8, step=4.6)
    shape(f, ((14, 6), (-8, 6), (-34, 2), (-46, -6), (-30, -10), (-4, -4)), ox - 2, oy - 2, 1.0, "wing", 3.0, 3.6)
    # salmon
    ox, oy = 60.0, -66.0
    shape(f, ((-34, 0), (-26, 12), (-8, 21), (8, 20), (22, 10), (32, -4), (28, -7), (14, 0), (2, 5), (-10, 5), (-24, -4)), ox - 2, oy + 12, 1.0, "salmon", 7.0, 3.5, holes=((20, 3, 2.3),))
    shape(f, ((4, 3), (-8, 4), (-16, -2), (-8, -5), (-10, -16), (2, -6)), ox - 36, oy + 11, 1.0, "tail fin", 4.0, 2.9)
    bar(f, at(ox - 6, oy + 33), at(ox - 14, oy + 40), 6.0, 3.0, "back fin", 4.8)
    bar(f, at(ox - 6, oy + 15), at(ox - 12, oy + 6), 5.0, 3.0, "belly fin", 4.8)
    for k in range(4):
        for j in range(5):
            f.plate(at(ox + 12 + 9.0 * k, oy - 10 - 9.0 * j + 1.4 * (k % 2)), NEAR, UP, (3.0, 5.0, 7.6), "waterfall")
    for k in range(3):
        f.plate(at(ox + 48 + 9.0 * k * 0.9, oy - 6 + (-1) ** k), NEAR, RIGHT, (3.0, 12.0, 8.0), "river above")
    for k in range(8):
        f.plate(at(ox - 54 + 9.0 * k, oy - 44 + 1.4 * (-1) ** k), NEAR, RIGHT, (3.0, 12.0, 8.0), "river below")
    for d in (2.0, 2.5):
        for r in (10, 18):
            f.plate(at(ox - 34 + r * math.cos(d), oy - 42 + r * math.sin(d)), NEAR, at(math.cos(d), math.sin(d)), (2.4, 3.0, 4.8), "splash")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SpringLoaded": (spring_loaded, "Four great jumpers in the air: a kangaroo, a frog, a grasshopper and a salmon going up a waterfall.", "Two of them use their legs, one its tail, and one was not asked. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
