#!/usr/bin/env python3
"""Four birds from below and four kinds of wing: an albatross, an eagle, a swift and a pheasant."""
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




def built_for_it(seed=0):
    """Four birds gliding, seen from below, heads up, one over another down the page, each with a wing for its own way of
    flying: an albatross with two long narrow blades, an eagle with broad wings and spread fingers at the tips, a swift with
    a thin crescent, and a pheasant with short round wings and a long tail."""
    f = Figure()

    def bird(y0, k, body, wing, tail, name, fingers=()):
        shape(f, list(body) + [(-x, y) for x, y in body[::-1] if x > 0.1], 0.0, y0, k, name, 4.0, 3.2)
        for s in (-1.0, 1.0):
            shape(f, wing, 0.0, y0, k, name + "'s wing", 0.0, 3.4, flip=s)
            for a, b in fingers:
                chain(f, ((s * k * a[0], y0 + k * a[1], 0), (s * k * b[0], y0 + k * b[1], 0)), 4.4, 2.8, "finger feather", 3.0, step=5.0)
            for a, b in tail:
                chain(f, ((s * k * a[0], y0 + k * a[1], 0), (s * k * b[0], y0 + k * b[1], 0)), 5.0, 3.6, name + "'s tail", 3.0, step=5.0)
        return

    bird(96.0, 0.92, ((0, 22), (4, 18), (6, 8), (6, -8), (0, -16)), ((8, 8), (40, 13), (66, 8), (94, -6), (66, 0), (40, 3), (8, -4)), (((1, -18), (2, -21)),), "albatross")
    bird(40.0, 0.92, ((0, 24), (5, 20), (7, 10), (7, -12), (0, -20)), ((9, 9), (28, 17), (50, 16), (52, -4), (36, -14), (9, -11)), (((2, -18), (4, -31)), ((5, -17), (13, -29))), "eagle",
         [((53, 12 - 5.2 * i), (74 - 2.4 * i, 21 - 9.0 * i)) for i in range(5)])
    bird(-20.0, 0.92, ((0, 12), (4, 9), (5, 0), (4, -8), (0, -14)), ((6, 7), (20, 12), (36, 9), (56, -9), (62, -20), (42, -3), (24, 1), (6, -4)), (((1, -14), (6, -22)),), "swift")
    bird(-78.0, 0.92, ((0, 24), (5, 20), (8, 8), (8, -8), (0, -14)), ((10, 12), (24, 18), (37, 13), (42, 1), (34, -10), (22, -12), (10, -8)), (((1.6, -15), (1.6, -48)), ((5, -14), (8, -32))), "pheasant")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "BuiltForIt": (built_for_it, "Four birds from below and four kinds of wing: an albatross, an eagle, a swift and a pheasant.", "One crosses oceans, one climbs warm air, one never lands, one leaves in a hurry. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
