#!/usr/bin/env python3
"""A fishing bat lifting a fish out of the water by its claws."""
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


def rakes_the_pond():
    """A fishing bat lifting a fish out of the water: the bat from in front with its long fingered wings spread wide, big pointed ears and a snub face, and two very long legs reaching straight down with great hooked claws shut on the back of a fish, its tail curled up; under them the rings on the water where it came out."""
    f = Figure()
    k = 1.0
    wing = ((8, 46), (22, 60), (40, 74), (54, 66), (74, 62), (98, 46), (88, 34), (84, 20), (72, 28), (62, 14), (52, 24), (38, 10), (30, 20), (14, 18), (8, 24))
    for g in (-1.0, 1.0):
        shape(f, wing, 0.0, 2.0, k, "wing", 5.0, 4.6, flip=g)
        for q in (((40.0, 74.0), (62.0, 18.0)), ((40.0, 74.0), (84.0, 26.0)), ((40.0, 74.0), (38.0, 16.0))):
            (xa, ya), (xb, yb) = q
            chain(f, ((g * xa, ya, 5.6), (g * xb, yb, 5.6)), 2.8, 2.2, "finger", 3.2, step=5.4)
    shape(f, ((-9, 52), (-13, 40), (-10, 24), (-4, 15), (4, 15), (10, 24), (13, 40), (9, 52)), 0.0, 0.0, 1.0, "bat", 14.0, 4.0)
    shape(f, ((0, 79), (9, 77), (14, 96), (19, 78), (15, 64), (8, 53), (-8, 53), (-15, 64), (-19, 78), (-14, 96), (-9, 77)), 0.0, 0.0, 1.0, "bat", 15.0, 3.8, holes=((-7.0, 70.0, 3.6), (7.0, 70.0, 3.6)))
    for g in (-1.0, 1.0):
        chain(f, ((g * 7.0, 16.0, 4.0), (g * 17.0, 0.0, 6.0), (g * 15.0, -20.0, 6.0)), 6.0, 5.0, "leg", 6.0, step=5.0)
        for z in (12.0, 0.0):                                             # hooks round both sides of the fish
            chain(f, ((g * 15.0, -22.0, 6.0), (g * 15.0 + 5.0, -30.0, z), (g * 15.0 - 1.0, -41.0, z)), 3.6, 2.4, "claw", 3.6, step=4.0)
    shape(f, ((-56, -36), (-48, -27), (-30, -22), (-6, -23), (18, -27), (36, -32), (48, -20), (58, -14), (56, -32), (60, -48), (46, -44), (34, -40), (14, -44), (-10, -50), (-32, -51), (-48, -46)), 0.0, 0.0, 1.0, "fish", 9.0, 4.0, holes=((-43.0, -35.0, 3.4),))
    for m in range(4):
        f.plate(at(-12.0 + 5.0 * m, -53.0 - 1.0 * m), NEAR, W.unit(at(0.6, -1.0)), (4.2, 4.0, 9.0), "fish fin")
    n = 34
    for r in (30.0, 56.0, 84.0):
        for m in range(n):
            a = TAU * m / n
            p = at(r * math.cos(a), -74.0, 0.8 * r * math.sin(a))
            d = W.unit(RIGHT * -math.sin(a) + NEAR * 0.8 * math.cos(a))
            f.plate(p, UP, d, (3.0, 3.0, TAU * r / n * 0.8), "ripple")
    for x, y in ((-30.0, -62.0), (34.0, -60.0), (6.0, -64.0)):
        f.plate(at(x, y), NEAR, UP, (4.0, 4.0, 6.5), "drop")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "RakesThePond": (rakes_the_pond, "A fishing bat lifting a fish out of the water by its claws.", "It cannot see the fish. It hears where the water is not flat. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
