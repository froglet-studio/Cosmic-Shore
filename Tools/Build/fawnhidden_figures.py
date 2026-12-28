#!/usr/bin/env python3
"""A spotted fawn lying hidden in the grass, and the doe looking back at it."""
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




def stay_there(seed=0):
    """A fawn lying hidden while its mother feeds: at the left, low in tall grass, the fawn curled up small, head down on
    its folded legs, big ears flat, rows of round spots along its back; at the right the doe standing side on, twice as
    tall, thin-legged, her long neck up and her head turned back toward it, big ears out."""
    f = Figure()
    fawn = ((-46, 13), (-44, 19), (-34, 25), (-24, 29), (-15, 26), (-10, 16), (-4, 9), (10, 14), (26, 15), (38, 9), (45, -3), (45, -14), (38, -22), (10, -24), (-14, -23), (-26, -16), (-26, -2), (-28, 9), (-38, 10))
    X, Y = -48.0, -46.0
    spots = tuple((4 + 11.0 * i, 7 - 1.0 * i, 4.4) for i in range(4)) + tuple((-3 + 11.0 * i, -4 - 0.6 * i, 4.4) for i in range(4)) + ((-31, 19, 4.2),)
    shape(f, fawn, X, Y, 1.0, "fawn", 2.5, 3.4, holes=spots)
    f.plate(at(X - 31.0, Y + 19.4, 6.0), NEAR, UP, (3.2, 4.0, 3.2), "fawn's eye")
    for s in (0.0, 1.0):
        shape(f, ((-22, 26), (-18, 37), (-6, 43 - 8 * s), (-7, 32), (-14, 24)), X + 3 * s, Y - 2 * s, 1.0, "fawn's ear", 2.0, 3.6)
    chain(f, ((X + 34, Y - 20, 10), (X + 4, Y - 23, 12), (X - 18, Y - 22, 12)), 5.0, 3.6, "folded leg", 4.0, step=4.8)
    # the doe, looking back over her shoulder toward it
    D, E = 34.0, 14.0
    doe = ((-18, 20), (-24, 40), (-26, 54), (-42, 45), (-49, 48), (-49, 57), (-35, 66), (-24, 68), (-16, 64), (-10, 50), (-2, 32), (14, 27), (32, 28), (46, 24), (52, 14), (52, 0), (44, -8), (22, -6), (4, -10), (-10, -8), (-18, 4))
    shape(f, doe, D, E, 1.0, "doe", 9.0, 4.2, holes=((-30, 58, 3.8),))
    f.plate(at(D - 30.0, E + 58.0, 6.0), NEAR, UP, (3.2, 4.0, 3.2), "doe's eye")
    for a, z in ((0.75, 5.0), (0.05, -4.0)):
        e = at(math.cos(a), math.sin(a))
        g = at(-math.sin(a), math.cos(a))
        for i in range(5):
            f.plate(at(D - 17.0, E + 66.0, z) + e * (2.0 + 4.4 * i), NEAR, e, ((5.0, 10.0, 11.0, 8.0, 3.6)[i], 2.6, 4.2), "doe's ear")
    for x, z, k in ((-10, 7.0, 0.0), (0, -7.0, 0.0), (42, 7.0, 1.0), (50, -7.0, 1.0)):
        chain(f, ((D + x, E - 4, z), (D + x + 5 * k, E - 26, z), (D + x + 9 * k, E - 42, z), (D + x + 2 * k, E - 84, z)), 7.4 if k else 6.0, 3.0, "leg", 4.0, step=5.4)
        f.plate(at(D + x + 2 * k - 1.0, E - 86.0, z), NEAR, UP, (5.4, 5.0, 4.0), "hoof")
    chain(f, ((D + 52, E + 14, 0), (D + 60, E + 6, 0), (D + 60, E - 4, 0)), 6.4, 4.0, "tail", 4.0, step=4.4)
    for i in range(24):
        f.plate(at(-98.0 + 8.2 * i, -73.0, 4.0), UP, RIGHT, (30.0, 2.6, 7.6), "ground")
    for i in (0, 3, 4, 6, 7, 8, 9, 10, 11, 12):                          # the grass that hides it, behind and at both ends
        x = -100.0 + 8.6 * i
        z = -16.0 if 0 < i < 12 else 8.0
        h = 46.0 + 14.0 * ((i * 5) % 7) / 7.0
        b = 9.0 * math.sin(2.3 * i)
        chain(f, ((x, -71, z), (x + 0.3 * b, -73 + 0.6 * h, z), (x + b, -71 + h, z)), 4.2, 1.8, "grass", 2.4, step=6.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "StayThere": (stay_there, "A spotted fawn lying hidden in the grass, and the doe looking back at it.", "No smell, no sound, and somebody always watching. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
