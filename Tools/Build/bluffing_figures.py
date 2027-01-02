#!/usr/bin/env python3
"""A caterpillar like a snake."""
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


def bluffing():
    """A caterpillar that dresses as a snake, and the snake, one over the other: above, a viper along a bough, a broad arrow of a head seen from above with two big round eyes, a thin neck, a body in loose curves that tapers to a whip, a forked tongue; below, under a twig with two leaves, a hawkmoth caterpillar whose front end is swollen into the same arrow with the same two eyes, on a short stout body in rings that ends blunt, with three pairs of stubby feet holding the twig."""
    f = Figure()
    def head(x, y, part):
        """the arrow, pointing left"""
        for m, h in enumerate((10.0, 18.0, 27.0, 34.0, 38.0, 36.0, 28.0, 19.0)):
            f.plate(at(x + 6.4 * m, y), NEAR, UP, (6.0, 14.0, h), part)
        for g in (-1.0, 1.0):
            for b, w in ((0.0, 11.0),):
                f.plate(at(x + 21.0, y + 11.0 * g, 9.0), NEAR, UP, (w, 5.0, w), "eye")
                f.plate(at(x + 21.0, y + 11.0 * g, 13.4), NEAR, UP, (4.0, 3.0, 4.0), "pupil")
    Y = 56.0
    head(-78.0, Y, "snake")
    for g in (-1.0, 1.0):
        chain(f, ((-82.0, Y), (-90.0, Y), (-99.0, Y + 6.0 * g)), 2.8, 2.6, "tongue", 2.6, step=6.0)
    chain(f, ((-28.0, Y), (-12.0, Y + 6.0), (4.0, Y + 28.0), (24.0, Y + 30.0), (36.0, Y + 8.0), (42.0, Y - 16.0), (58.0, Y - 22.0), (70.0, Y - 4.0), (76.0, Y + 22.0), (88.0, Y + 34.0)), 13.0, 4.0, "snake", 12.0, step=6.6)
    Z = -50.0
    head(-78.0, Z, "larva")
    for m, h in enumerate((22.0, 25.0, 27.0, 28.0, 28.0, 28.0, 27.0, 26.0, 24.0, 20.0)):
        f.plate(at(-22.0 + 9.4 * m, Z), NEAR, UP, (8.0, 24.0, h), "larva")
        f.plate(at(-17.3 + 9.4 * m, Z), NEAR, UP, (1.4, 18.0, h - 8.0), "larva")
    for x in (6.0, 25.0, 44.0, 62.0):
        f.plate(at(x, Z - 18.0), NEAR, UP, (8.0, 14.0, 9.0), "foot")
    f.plate(at(68.0, Z + 18.0), NEAR, W.unit(at(0.5, 1.0)), (4.0, 4.0, 13.0), "horn")
    chain(f, ((-24.0, Z - 34.0), (20.0, Z - 27.0), (92.0, Z - 27.0)), 8.0, 7.0, "twig", 8.0, step=10.0)
    u = W.unit(at(-1.0, -0.35))
    for m, w in enumerate((6.0, 15.0, 21.0, 21.0, 14.0, 6.0)):
        f.plate(at(-26.0, Z - 36.0) + u * (5.0 + 8.4 * m), NEAR, u, (w, 3.4, 8.0), "leaf")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "MostlyBluff": (bluffing, "A viper, and under it a caterpillar whose front end looks just like one.", "One of them bites. The other is hoping you will not ask which. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
