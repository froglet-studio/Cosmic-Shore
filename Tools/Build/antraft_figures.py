#!/usr/bin/env python3
"""A raft of ants."""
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


def no_boat_needed():
    """Fire ants in a flood, side on: a raft made of nothing but ants, a row of four big ones lying on the waves and two more on their backs, every foot holding on to the next one; on top, high and dry, the queen, twice their size with a great striped belly; under them two lines of waves, and at both sides the tips of drowned grass bending out of the water."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.86 * p, n, a, tuple(0.86 * v for v in s), part)
    def ant(cx, cy, k, g, part="ant", belly=1.0, z=0.0):
        c = at(cx, cy, z)
        def ball(x, y, a, b, n, name, deep):                             # upright strips
            for m in range(n):
                q = (m + 0.5) / n * 2 - 1
                h = 2 * b * math.sqrt(max(0.10, 1 - q * q))
                f.plate(c + RIGHT * (g * k * (x + a * q)) + UP * (k * y), NEAR, UP, (k * 2 * a / n * 0.93, k * deep, k * h), name)
        ball(-13.0 - 7.0 * (belly - 1.0), 2.0 * belly, 8.5 * belly, 6.2 * belly, 6 if belly < 1.3 else 9, part + " belly", 10.0)
        ball(-1.0, 0.0, 4.6, 3.8, 3, part, 7.0)
        ball(10.5, 1.5, 5.4, 5.2, 4, part, 8.0)
        for x0, x1, x2 in ((-3.5, -8.0, -12.0), (-0.5, 0.0, 0.5), (2.5, 8.0, 13.0)):
            for zz in (-5.0, 5.0):
                pts = ((cx + g * k * x0, cy - k * 3.0, z + 0.6 * k * zz), (cx + g * k * x1, cy - k * 6.0, z + k * zz), (cx + g * k * x2, cy - k * 13.0, z + k * zz))
                chain(f, pts, k * 1.9, k * 1.6, part + " leg", k * 1.9, step=k * 4.0)
        for zz in (-2.5, 2.5):
            pts = ((cx + g * k * 14.5, cy + k * 5.0, z + k * zz), (cx + g * k * 17.0, cy + k * 11.0, z + k * zz), (cx + g * k * 23.0, cy + k * 9.0, z + k * zz))
            chain(f, pts, k * 1.6, k * 1.4, part + " feeler", k * 1.6, step=k * 4.0)
    for x, g in ((-60.0, 1), (-20.0, 1), (20.0, -1), (60.0, -1)):
        ant(x, -36.0, 1.04, g)
    for x, g in ((-44.0, 1), (44.0, -1)):
        ant(x, -7.0, 1.04, g)
    ant(4.0, 40.0, 2.0, -1, "queen", belly=1.45)
    for j in range(2):                                                   # waves
        for m in range(30):
            x = -92.0 + 184.0 * (m + 0.5) / 30
            y = lambda q: -57.0 - 16.0 * j + 4.0 * math.sin(q * TAU / 42.0 + 1.6 * j)
            a, b = at(x - 3.0, y(x - 3.0)), at(x + 3.0, y(x + 3.0))
            f.plate(0.5 * (a + b), NEAR, W.unit(b - a), (5.0, 16.0 - 5.0 * j, 5.7), "wave")
    for x, h, b in ((-88.0, 62.0, 0.22), (-82.0, 34.0, -0.3), (88.0, 56.0, -0.22), (82.0, 32.0, 0.3)):
        for m in range(7):
            t = (m + 0.5) / 7
            f.plate(at(x + b * h * t * t, -54.0 + h * t), NEAR, W.unit(at(2 * b * t, 1.0)), (7.5 - 5.0 * t, 4.0, h / 7 * 0.94), "grass")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NoBoatNeeded": (no_boat_needed, "A raft made of fire ants, with the queen dry on top.", "The flood came. Everybody held on to somebody and became the boat. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
