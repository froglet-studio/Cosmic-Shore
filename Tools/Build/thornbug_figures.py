#!/usr/bin/env python3
"""Two thorn bugs."""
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


def thorns_with_legs():
    """Thorn bugs on a thorny stem: a stout stem running across with a row of four big thorns on top, all bent the same way; the outer two are thorns, and the two between have an eye, a feeler, a body under them and legs, and are sitting on the stem; two more thorns point down."""
    f = Figure()
    G = -40.0
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.85 * p + UP * 67.0, n, a, tuple(0.85 * v for v in s), part)
    def horn(x, y, part):                                                # a thorn: solid courses, bent over at the tip
        X, Y = x, y
        for m, w in enumerate((36.0, 31.0, 27.0, 23.0, 19.0, 15.0, 11.0, 7.0, 4.0)):
            u = W.unit(at(math.sin(0.02 * m * m), math.cos(0.02 * m * m)))
            f.plate(at(X, Y), NEAR, u, (w, 0.66 * w + 3.0, 6.8), part)
            X, Y = X + 7.2 * math.sin(0.02 * m * m), Y + 7.2 * math.cos(0.02 * m * m)
    for m in range(21):
        f.plate(at(-103.0 + 10.0 * m, G - 12.0), NEAR, RIGHT, (17.0, 17.0, 9.4), "stem")
    for x in (-88.0, 86.0):
        horn(x, G, "thorn")
    for x in (-56.0, 34.0):                                              # and two below
        for m, w in enumerate((22.0, 18.0, 13.0, 9.0, 5.0)):
            f.plate(at(x + 0.7 * m * m, G - 24.0 - 7.0 * m), NEAR, W.unit(at(0.2 * m, -1.0)), (w, 0.8 * w, 6.8), "thorn")
    for x in (-33.0, 31.0):                                              # two bugs, each under its thorn
        y = G + 13.0
        horn(x + 3.0, y + 12.0, "bug")
        for m, w in enumerate((12.0, 15.0, 15.0, 13.0, 10.0, 6.0)):
            f.plate(at(x - 14.0 + 7.0 * m, y), NEAR, RIGHT, (w, 19.0, 6.6), "body")
        f.plate(at(x - 20.0, y + 2.0, 12.0), NEAR, UP, (13.0, 10.0, 12.0), "eye")
        chain(f, ((x - 22.0, y + 9.0), (x - 27.0, y + 20.0)), 3.0, 2.6, "feeler", 3.0, step=5.6, z=6.0)
        for a, b in ((-9.0, -17.0), (3.0, 2.0), (14.0, 21.0)):
            chain(f, ((x + a, y - 8.0, 13.0), (x + b, y - 13.0, 16.0), (x + b * 1.1, y - 26.0, 15.0)), 4.0, 3.4, "leg", 4.0, step=5.6)
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ThornsWithLegs": (thorns_with_legs, "Two thorn bugs sitting among real thorns.", "Count the thorns. Come back later and count again. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
