#!/usr/bin/env python3
"""A butterfly with a false head."""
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


def wrong_end():
    """A hairstreak butterfly and a small bird that has bitten at the wrong end: the butterfly side on on a twig, wings shut, its real head small at the left with two banded feelers; at the back corner of its wings a false head, a round eye spot with a light in it and two thin tails held up like feelers; the bird comes in from the right, open beak about the false feelers."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.74 * p + UP * 36.0 - RIGHT * 22.0, n, a, tuple(0.74 * v for v in s), part)
    wing = ((-52.0, -12.0), (-58.0, 14.0), (-50.0, 52.0), (-30.0, 92.0), (-8.0, 80.0), (4.0, 52.0), (10.0, 26.0), (22.0, 14.0), (25.0, -4.0), (18.0, -20.0), (0.0, -27.0), (-26.0, -25.0))
    shape(f, wing, 0.0, 0.0, 1.0, "wing", 1.0, 7.4, holes=((0.0, 0.0, 15.0),))
    f.plate(at(0.0, 0.0), NEAR, UP, (15.0, 11.0, 15.0), "spot")
    for a, b in (((25.0, 3.0), ((36.0, 12.0), (50.0, 15.0))), ((23.0, -8.0), ((36.0, -8.0), (50.0, -3.0)))):   # the false feelers
        chain(f, (a,) + b, 3.6, 3.0, "tail", 3.4, step=6.0)
        f.plate(at(b[-1][0] + 4.0, b[-1][1] + 1.0), NEAR, RIGHT, (6.0, 5.0, 6.0), "tail")
    chain(f, ((-76.0, -16.0), (-58.0, -20.0), (-30.0, -32.0), (-4.0, -35.0)), 11.0, 7.0, "body", 11.0, step=6.0)
    f.plate(at(-83.0, -17.0), NEAR, RIGHT, (11.0, 12.0, 8.0), "head")
    for b, c in (((-92.0, 4.0), (-96.0, 24.0)), ((-82.0, 6.0), (-78.0, 28.0))):
        chain(f, ((-85.0, -9.0), b, c), 3.4, 3.0, "feeler", 3.0, step=6.0)
        f.plate(at(c[0], c[1] + 3.0), NEAR, UP, (5.4, 5.0, 7.0), "feeler")
    for x, u in ((-66.0, -74.0), (-54.0, -50.0), (-42.0, -38.0)):
        chain(f, ((x, -31.0), (u - 5.0, -46.0), (u, -60.0)), 3.2, 2.8, "leg", 3.0, step=6.0, z=5.0)
    chain(f, ((-88.0, -63.0), (-40.0, -66.0), (30.0, -72.0), (74.0, -80.0)), 9.0, 6.0, "twig", 9.0, step=9.0)
    for x, y, d in ((-66.0, -72.0, 0.5), (26.0, -78.0, 0.7)):            # two leaves under it
        u = W.unit(at(d, -1.0))
        for m, w in enumerate((5.0, 13.0, 22.0, 27.0, 27.0, 22.0, 14.0, 6.0)):
            f.plate(at(x, y) + u * (5.0 + 7.4 * m), NEAR, u, (w, 5.0, 7.0), "leaf")
    d = W.unit(at(1.0, 0.16))
    for m, w in enumerate((20.0, 27.0, 30.0, 29.0, 27.0, 33.0, 38.0, 40.0, 38.0, 32.0, 23.0, 13.0, 13.0, 15.0, 17.0, 19.0)):   # the bird
        f.plate(at(77.0, 6.0) + d * (6.4 * m) - UP * (3.0 if m > 4 else 0.0), NEAR, d, (w, min(0.8 * w, 26.0) if m < 11 else 7.0, 6.0), "bird")
    for m, w in enumerate((30.0, 32.0, 31.0, 28.0, 23.0, 17.0, 10.0)):   # its wing, up and back
        f.plate(at(120.0 + 1.6 * m, 36.0 + 7.4 * m, 0.0), NEAR, W.unit(at(0.2, 1.0)), (w, 4.0, 7.4), "feather")
    f.plate(at(88.0, 14.0, 19.0), NEAR, UP, (10.0, 8.0, 10.0), "eye")
    for g in (-1.0, 1.0):
        for m, w in enumerate((10.0, 7.6, 5.0)):
            f.plate(at(69.0 - 7.4 * m, 5.0 + g * (5.0 + 4.0 * m)), NEAR, W.unit(at(-1.0, 0.5 * g)), (w, w, 8.0), "beak")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WrongEnd": (wrong_end, "A hairstreak butterfly whose tail end looks like a head, and a bird falling for it.", "The bird went for the face. The butterfly keeps its face at the other end. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
