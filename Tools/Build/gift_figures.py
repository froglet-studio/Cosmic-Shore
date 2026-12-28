#!/usr/bin/env python3
"""A nursery web spider giving his bride a wrapped fly."""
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


def something_wrapped():
    """A nursery web spider bringing his bride a present, seen from above: two spiders face to face, each with a round front half, a long pointed belly with a pale stripe down it and eight long bent legs spread like a star; between their jaws a round parcel bound with crossing threads, and out of it stick the two wings of a fly."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(p + UP * 6.0, n, a, s, part)
    def spider(cx, cy, g, k, belly):
        for m, h in enumerate((8.0, 14.0, 17.0, 17.0, 15.0, 12.0, 8.0, 4.0)):
            x = cx - g * k * (11.0 + 4.7 * belly * m)
            for s in (-1.0, 1.0):                                        # two halves, a dark stripe between
                f.plate(at(x, cy + s * k * (0.25 * belly * h + 0.9)), NEAR, UP, (k * belly * 4.3, k * 12.0, k * belly * 0.5 * h), "belly")
        for m, h in enumerate((10.0, 14.0, 15.0, 11.0)):
            f.plate(at(cx + g * k * (-5.4 + 4.7 * m), cy), NEAR, UP, (k * 4.3, k * 10.0, k * h), "chest")
        for s in (-1.0, 1.0):
            f.plate(at(cx + g * k * 13.6, cy + s * 2.8 * k), NEAR, RIGHT, (k * 4.0, k * 8.0, k * 4.6), "jaw")
            for x0, a1, r1, a2, r2 in ((5.0, 56.0, 24.0, 48.0, 50.0), (1.5, 82.0, 25.0, 78.0, 50.0), (-2.0, 108.0, 25.0, 118.0, 50.0), (-5.0, 134.0, 26.0, 150.0, 54.0)):
                a1, a2 = math.radians(a1), math.radians(a2)
                chain(f, ((cx + g * k * x0, cy + s * k * 7.0), (cx + g * k * r1 * math.cos(a1), cy + s * k * r1 * math.sin(a1)), (cx + g * k * r2 * math.cos(a2), cy + s * k * r2 * math.sin(a2) * 0.94)), k * 4.4, k * 2.8, "leg", 4.4, step=5.6)
    Y = -34.0
    px = 0.0
    for m in range(7):
        q = (m - 3) / 3.7
        h = 30.0 * math.sqrt(1 - q * q)
        f.plate(at(px + 4.4 * (m - 3), Y), NEAR, W.unit(at(0.16, 1.0)), (3.8, 14.0, h), "parcel")
    for g in (-1.0, 1.0):
        for m in range(5):
            f.plate(at(px + 5.4 * (m - 2), Y + g * 3.6 * (m - 2), 10.0), NEAR, W.unit(at(1.0, 0.66 * g)), (2.4, 2.4, 6.0), "thread")
        for m, w in enumerate((5.0, 8.0, 9.0, 6.0)):                     # a wing on each side
            u = W.unit(at(0.45 * g, -1.0))
            f.plate(at(px + 5.0 * g, Y - 16.0) + u * (3.0 + 4.6 * m), NEAR, u, (w, 2.0, 4.3), "fly wing")
    spider(-47.0, Y, 1.0, 0.92, 0.85)
    spider(52.0, Y, -1.0, 1.05, 1.15)
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SomethingWrapped": (something_wrapped, "A nursery web spider giving his bride a wrapped fly.", "It is polite to bring something. It is wise to let her unwrap it slowly. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
