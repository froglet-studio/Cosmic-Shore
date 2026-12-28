#!/usr/bin/env python3
"""A prairie dog giving the alarm, one diving in and one already safe below."""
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


def the_whole_town_knows():
    """A prairie dog town with the ground cut open: on a mound in the middle the sentry thrown bolt upright on its hind legs, its blunt head turned to the hawk, forepaws flung out; a hawk with spread wings coming down at the upper left; at the right another prairie dog diving head first down a burrow with only its rump and short tail showing, and a third already safe in a round room under the ground at the left, joined to the mound by a tunnel."""
    f = Figure()
    def tube(pts, wide):                                                  # a tunnel drawn by its two edges
        for g in (-1.0, 1.0):
            side = []
            for m in range(len(pts)):
                a, b = np.array(pts[max(0, m - 1)]), np.array(pts[min(len(pts) - 1, m + 1)])
                d = (b - a) / np.hypot(*(b - a))
                side.append((pts[m][0] - g * wide * d[1], pts[m][1] + g * wide * d[0]))
            chain(f, side, 6.0, 6.0, "tunnel", 14.0, step=5.0)
    # the sentry
    shape(f, ((-13, -14), (-18, 0), (-17, 14), (-12, 28), (-10, 40), (-14, 46), (-26, 53), (-30, 58), (-26, 63), (-17, 66), (-5, 71), (7, 69), (14, 60), (14, 46), (15, 32), (19, 14), (18, -2), (12, -14)), 2.0, 18.0, 0.92, "sentry", 12.0, 3.8, holes=((-7.0, 74.0, 3.0),))
    f.plate(at(8.0, 84.0), NEAR, W.unit(at(0.5, 1.0)), (6.0, 6.0, 6.0), "ear")
    for g, y in ((1.0, 0.0), (-1.0, 0.0)):
        chain(f, ((g * 12.0 + 2.0, 46.0, 5.0), (g * 24.0 + 2.0, 52.0, 7.0), (g * 31.0 + 2.0, 62.0, 7.0)), 7.0, 4.0, "forepaw", 6.0, step=4.4)
        chain(f, ((g * 9.0 + 2.0, 4.0, 7.0), (g * 17.0 + 2.0, 0.0, 9.0)), 8.0, 6.0, "foot", 6.0, step=4.4)
    # the hawk
    for g in (-1.0, 1.0):
        shape(f, ((2, 4), (12, 14), (26, 17), (40, 10), (38, 5), (34, 7), (31, 0), (27, 3), (22, -3), (18, 0), (4, -6)), -62.0, 74.0, 0.8, "hawk", 5.0, 3.8, flip=g)
    shape(f, ((-5, 6), (-6, -6), (-10, -20), (0, -24), (10, -20), (6, -6), (5, 6), (4, 14), (0, 19), (-4, 14)), -62.0, 74.0, 0.8, "hawk", 8.0, 3.6)
    # the one diving in
    shape(f, ((54, -14), (55, 4), (61, 17), (70, 23), (78, 20), (82, 8), (81, -14)), 0.0, -4.0, 1.0, "diver", 14.0, 3.9)
    chain(f, ((71.0, 20.0), (77.0, 30.0), (84.0, 40.0)), 9.0, 7.0, "diver tail", 5.0, step=4.4)
    for z in (5.0, -5.0):
        chain(f, ((58.0, 4.0, z), (48.0, 14.0, z), (44.0, 22.0, z)), 6.0, 4.0, "diver leg", 5.0, step=4.4)
    # the ground: a skin of turf with a mound, and the town under it
    for m in range(34):
        x = -98.0 + 196.0 * (m + 0.5) / 34
        y = -14.0 + 14.0 * math.exp(-((x - 2.0) / 20.0) ** 2) + 5.0 * math.exp(-((abs(x - 67.0) - 20.0) / 7.0) ** 2)
        if abs(x - 67.0) > 13.0:
            f.plate(at(x, y - 3.0), NEAR, UP, (5.4, 22.0, 9.0), "turf")
    tube(((68.0, -20.0), (66.0, -40.0), (48.0, -58.0), (16.0, -66.0), (-14.0, -64.0)), 12.0)
    for m in range(24):
        a = TAU * (m + 0.5) / 24
        if math.cos(a) > 0.86:
            continue
        p = at(-46.0 + 33.0 * math.cos(a), -62.0 + 25.0 * math.sin(a))
        d = W.unit(at(-33.0 * math.sin(a), 25.0 * math.cos(a)))
        f.plate(p, NEAR, d, (6.0, 14.0, 7.2), "room")
    shape(f, ((-66, -80), (-70, -70), (-64, -60), (-52, -56), (-42, -52), (-32, -52), (-24, -58), (-26, -63), (-36, -65), (-34, -74), (-30, -80)), 0.0, 0.0, 1.0, "sleeper", 9.0, 3.7, holes=((-33.0, -57.0, 2.4),))
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TheWholeTownKnows": (the_whole_town_knows, "A prairie dog giving the alarm, one diving in and one already safe below.", "One shout, and the street is empty. It even says what colour coat the stranger wore. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
