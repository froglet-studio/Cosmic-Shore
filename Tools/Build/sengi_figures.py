#!/usr/bin/env python3
"""An elephant shrew: a mouse's body, a deer's legs and a long bendy nose, reaching for an ant."""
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



def not_an_elephant_not_a_shrew(seed=0):
    """An elephant shrew, from the side, facing right: a round soft body on long thin hopping hind legs, a big eye, a
    tall round ear, a long bendy nose reaching out over an ant on the ground, and a long bare tail."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + UP * 27.0, *a, **k)
    body = ((34, 47), (26, 55), (14, 56), (0, 53), (-20, 50), (-44, 44), (-60, 28), (-65, 12), (-58, -8), (-42, -19), (-20, -20), (4, -17), (20, -8), (30, 6), (44, 14), (58, 22), (66, 25), (68, 30), (58, 36), (46, 43))
    shape(f, body, -14, 6, 1.0, "soft round body", 1.0, 4.6, holes=((33.5, 33, 8.2),))
    f.plate(at(19.5, 39, 3), NEAR, UP, (5.0, 3.4, 5.0), "big eye")
    shape(f, ((-3, 0), (-13, 10), (-14, 24), (-5, 32), (5, 28), (9, 14), (6, 1)), -8, 58, 1.0, "tall round ear", 3.0, 3.6)
    shape(f, ((-3, 0), (-9, 8), (-8, 20), (0, 25), (7, 18), (7, 4)), 12, 60, 0.9, "far ear", 1.0, 3.4)
    chain(f, ((52, 33, 0), (68, 31, 0), (82, 22, 0), (90, 6, 0), (93, -12, 0)), 6.4, 3.8, "long bendy nose", 5.4, step=5.0)
    f.plate(at(94, -17), NEAR, UP, (5.4, 5.0, 4.6), "nose tip")
    # hind leg: thigh, long shin, long foot
    shape(f, ((-13, 12), (3, 14), (15, 2), (12, -14), (0, -21), (-9, -15), (-15, -2)), -44, 4, 1.0, "thigh", 16.0, 4.0)
    for z, d in ((10, 0), (-10, 14)):
        chain(f, ((-40 + d, -14, z), (-56 + d, -46, z), (-40 + d, -74, z)), 6.4, 4.4, "long shin", 5.0, step=5.2)
        chain(f, ((-42 + d, -77, z), (-14 + d, -78, z)), 5.4, 4.6, "long hopping foot", 4.4, step=5.4)
    for z, d in ((9, 0), (-9, 11)):
        chain(f, ((8 + d, 0, z), (4 + d, -38, z), (12 + d, -72, z)), 5.4, 3.8, "thin front leg", 4.6, step=5.2)
        chain(f, ((11 + d, -77, z), (24 + d, -78, z)), 4.6, 4.0, "front foot", 4.0, step=5.2)
    chain(f, ((-76, 6, 0), (-94, -10, 0), (-104, -34, 0), (-100, -58, 0), (-84, -66, 0)), 5.4, 2.2, "long bare tail", 4.6, step=5.4)
    # an ant
    for x, r in ((74, 5.4), (83, 4.2), (91, 4.8)):
        shape(f, [(r * math.cos(TAU * i / 8), 0.86 * r * math.sin(TAU * i / 8)) for i in range(8)], x, -68, 1.0, "ant", 4.0, 2.7)
    for x, d in ((79, -7), (83, 1), (87, 8)):
        chain(f, ((x, -71, 3), (x + d, -80, 5)), 2.2, 1.8, "ant's leg", 2.2, step=4.6)
    chain(f, ((-100, -86, 0), (0, -84, 0), (104, -86, 0)), 6.0, 6.0, "ground", 10.0, step=8.0)
    lit(f, clear=9.0, far=170.0)
    del f.plate
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NotAnElephantNotAShrew": (not_an_elephant_not_a_shrew, "An elephant shrew: a mouse's body, a deer's legs and a long bendy nose, reaching for an ant.", "It is neither, and has stopped explaining. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
