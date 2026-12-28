#!/usr/bin/env python3
"""Four birds' eggs to one scale: an ostrich's, an emperor penguin's, a hen's and a hummingbird's in its nest."""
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




def different_size_of_crate(seed=0):
    """Four birds' eggs drawn to one scale on one line, from the biggest to the smallest: an ostrich's, a great pitted
    ball; an emperor penguin's, drawn out to a point at the top; a hen's; and a hummingbird's, as small as a bean, two
    of them in their cup of a nest."""
    f = Figure()

    def egg(ox, base, w, h, point, part, holes=(), tile=3.6):
        n = 26
        pts = []
        for i in range(n):
            a = TAU * i / n
            y = math.sin(a)
            pts.append((w * math.cos(a) * (1 - point * y), h * y))
        shape(f, pts, ox, base + h, 1.0, part, 1.0, tile, holes=holes)
    lo = -48.0
    pits = tuple((x, y, 2.3) for x, y in ((-26, 30), (-6, 44), (16, 34), (32, 14), (4, 18), (-18, 8), (-36, -8), (14, -8), (-6, -24), (30, -22), (-24, -34), (8, -44)))
    egg(-66, lo, 50, 58, 0.06, "ostrich's egg", pits, 4.0)
    egg(38, lo, 27, 38, 0.24, "emperor penguin's egg")
    egg(86, lo, 15, 20, 0.13, "hen's egg", tile=3.0)
    ox = 117.0
    for x in (-5.4, 5.4):
        shape(f, [(4.4 * math.cos(TAU * i / 8), 6.4 * math.sin(TAU * i / 8)) for i in range(8)], ox + x, lo + 15, 1.0, "hummingbird's egg", 4.0, 2.4)
    chain(f, ((ox - 13, lo + 13, 5), (ox - 10, lo + 4, 5), (ox, lo + 1, 5), (ox + 10, lo + 4, 5), (ox + 13, lo + 13, 5)), 3.4, 3.4, "tiny nest", 4.0, step=4.4)
    bar(f, at(-124, lo - 5), at(130, lo - 5), 4.0, 14.0, "one line", 6.6)
    for i in range(18):
        x = -124 + 15 * i
        bar(f, at(x, lo - 9, 6), at(x, lo - (22 if i % 5 == 0 else 15), 6), 1.8, 2.2, "mark of a ruler", 5.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "DifferentSizeOfCrate": (different_size_of_crate, "Four birds' eggs to one scale: an ostrich's, an emperor penguin's, a hen's and a hummingbird's in its nest.", "The omelettes vary. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
